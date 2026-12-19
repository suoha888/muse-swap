import sys, json, subprocess, tempfile, shutil, zipfile, hashlib, re
from pathlib import Path
from fractions import Fraction


def run(*args):
    return subprocess.check_output(list(map(str, args)))


def ff(*args):
    return run("ffmpeg", "-nostdin", "-loglevel", "error", "-y", *args)


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def save(p, obj):
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf8")


def probe(src):
    streams = json.loads(
        run("ffprobe", "-v", "error", "-show_streams", "-of", "json", src)
    )["streams"]
    v = next(x for x in streams if x["codec_type"] == "video")
    times = [
        float(x.split(",")[0])
        for x in run(
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "frame=best_effort_timestamp_time",
            "-of",
            "csv=p=0",
            src,
        )
        .decode()
        .splitlines()
        if x and x[0] in "-0123456789"
    ]
    rate = Fraction(v["avg_frame_rate"])
    return (
        dict(
            width=v["width"],
            height=v["height"],
            fps=str(rate),
            frames=len(times),
            duration=float(v.get("duration", len(times) / rate)),
            audio=[x["codec_name"] for x in streams if x["codec_type"] == "audio"],
            video=v["codec_name"],
            cfr=all(
                abs(t - times[0] - i / float(rate)) < 0.002 for i, t in enumerate(times)
            ),
            rotation=[
                x["rotation"] for x in v.get("side_data_list", []) if x.get("rotation")
            ],
            subtitles=sum(x["codec_type"] == "subtitle" for x in streams),
        ),
        times,
    )


def inspect(src, d):
    d.mkdir(parents=True, exist_ok=True)
    m, t = probe(src)
    save(d / "meta.json", m)
    save(d / "pts.json", t)
    ff("-i", src, "-vf", "fps=2,scale=320:-2,tile=4x5", "-q:v", 3, d / "sheet%04d.jpg")
    (d / "cuts.txt").write_bytes(
        ff(
            "-i",
            src,
            "-vf",
            "scale=320:-2,select=gt(scene\\,0.22),metadata=print:file=-",
            "-an",
            "-f",
            "null",
            "-",
        )
    )
    print(m)


def render_segment(g, shots, cast, rate, en, task, preserve, direction):
    """One standalone prompt per input. Keep the detailed job JSON out."""
    a, b = g["input"]
    active = [s for s in shots if s["start"] < b and a < s["end"]]
    g["shots"] = [s["id"] for s in active]
    roles = {k for s in active for k in s["main"] + s["candidate"]}
    if not roles:
        g["passthrough"] = True
        return (
            "Keep this segment unchanged." if en else "原段直通，按 keep 裁取，不生成。"
        )
    timing = (
        f" Source [{a},{b}), {b-a} frames at {rate} fps. Use zero-based source frames. "
        if en
        else f"片段对应原片 [{a},{b})，共 {b-a} 帧，{rate} fps。下文采用原片零基帧。"
    )
    lines = [task + timing + preserve]
    for k, c in cast.items():
        if k in roles:
            label = f"{k} ({k}.jpg) " if en else f"{k}（{k}.jpg）"
            lines.append(label + c["from"] + (" → " if en else "") + c["to"])
    if direction:
        lines.append(direction)
    for shot in active:
        x, y = max(a, shot["start"]), min(b, shot["end"])
        action = shot["action"]
        if (x, y) != (shot["start"], shot["end"]):
            action = g.get("actions", {}).get(shot["id"])
            check(
                action,
                g["id"] + " needs partial shot action / 请补充段内动作 " + shot["id"],
            )
        lines.append(f"{shot['id']} [{x},{y}) " + action)
    prompt = "\n".join(lines)
    check(
        len(prompt.encode("utf-16-le")) // 2 <= 4000,
        g["id"] + " exceeds 4000 characters / 生成词超长，请精简后重建",
    )
    return prompt


def build(plan, out):
    check(not out.exists(), "choose an unused output path / 请选未占用的输出文件名")
    j = json.loads(plan.read_text())
    language = j.get("language", "zh")
    check(language in ("en", "zh"), "language must be zh or en / 语言仅支持 zh 或 en")
    en = language == "en"
    src = (plan.parent / j.pop("video")).resolve()
    m, t = probe(src)
    n = m["frames"]
    fps = float(Fraction(m["fps"]))
    check(
        m["cfr"] and not m["rotation"],
        "normalize timestamps or rotation first / 先按原始 PTS 或旋转信息适配",
    )
    cast = j["cast"]
    shots = j["shots"]
    seg = j["segments"]
    check(
        cast and all(re.fullmatch("[A-Z][0-9]*", k) for k in cast),
        "invalid cast IDs / 角色编号",
    )

    def span(a, b):
        check(isinstance(a, int) and isinstance(b, int) and 0 <= a < b <= n, (a, b))

    def cover(ranges):
        last = 0
        for a, b in ranges:
            span(a, b)
            check(a == last, "gap or overlap / 漏帧或重复 " + str(last))
            last = b
        check(last == n, "missing final frames / 尾帧缺失")

    cover((s["start"], s["end"]) for s in shots)
    cover(s["keep"] for s in seg)
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        media = d / "media"
        media.mkdir()
        (d / "jobs").mkdir()
        for k, c in cast.items():
            img = plan.parent / c["image"]
            check(c["from"] and c["to"], k)
            target = media / (k + ".jpg")
            if img.suffix.lower() in (".jpg", ".jpeg"):
                shutil.copyfile(img, target)
            else:
                ff("-i", img, "-frames:v", 1, "-q:v", 2, "-pix_fmt", "yuvj444p", target)
            ff("-xerror", "-i", target, "-f", "null", "-")
            c["image"] = "media/" + target.name
        for key in ("dialogue", "edges"):
            rows = j.pop(key)
            for r in rows:
                span(r["start"], r["end"])
                for field in (
                    ["speaker", "line", "listeners", "tolerance_ms"]
                    if key == "dialogue"
                    else ["role", "visible", "instruction"]
                ):
                    check(str(r[field]).strip(), field)
                if key == "edges":
                    check(r["role"] in cast or r["role"] == "KEEP", r)
                r["seconds"] = [round(i / fps, 4) for i in (r["start"], r["end"])]
            save(d / (key + ".json"), rows)
            for s in shots:
                s[key] = [
                    r for r in rows if r["start"] < s["end"] and s["start"] < r["end"]
                ]
        anchors = set()
        for i, s in enumerate(shots, 1):
            s["id"] = "S%02d" % i
            check(
                s["anchors"] and all(s["start"] <= x < s["end"] for x in s["anchors"]),
                s["id"],
            )
            anchors.update(s["anchors"])
            roles = s["main"] + s["candidate"]
            check(
                set(roles) <= cast.keys()
                and all(s[k] for k in ["action", "qc", "risk"]),
                s["id"],
            )
            check(
                all(any(r["role"] == k for r in s["edges"]) for k in s["candidate"]),
                "candidate needs edge record / 候选角色需写边缘绑定 " + s["id"],
            )
            s["job"] = "jobs/" + s["id"] + ".txt"
            (d / s["job"]).write_text(
                (
                    "Follow AGENTS.md. Verify candidates and edit only visible parts of selected roles.\n"
                    if en
                    else "沿用 AGENTS.md。只换可见的指定角色。候选须核实。\n"
                )
                + "\n".join(
                    k
                    + " "
                    + cast[k]["from"]
                    + " → "
                    + cast[k]["to"]
                    + " "
                    + cast[k]["image"]
                    for k in roles
                )
                + "\n"
                + json.dumps(s, ensure_ascii=False, indent=2)
            )
        (d / "segments").mkdir()
        task = j.pop(
            "task", "Edit the selected roles." if en else "按角色对应关系修改指定人物。"
        )
        preserve = j.pop(
            "preserve",
            (
                "Preserve acting, lip sync, audio, camera, cuts, props and bystanders."
                if en
                else "保留表演、口型、原声、运镜、遮挡、切点、场景、道具和未指定人物。"
            ),
        )
        for i, g in enumerate(seg, 1):
            a, b = g["input"]
            span(a, b)
            u, v = g["keep"]
            check(a <= u < v <= b and g["join"], g)
            g["id"] = "G%02d" % i
            g.pop("passthrough", None)
            prompt = render_segment(
                g, shots, cast, m["fps"], en, task, preserve, g.pop("direction", "")
            )
            g["prompt"] = "segments/" + g["id"] + ".txt"
            (d / g["prompt"]).write_text(prompt, encoding="utf8")
            if i > 1:
                overlap = seg[i - 2]["input"][1] - a
                same_shot = u not in [s["start"] for s in shots]
                ok = 8 <= overlap <= 12 if same_shot else overlap == 0
                check(ok, "invalid overlap / 重叠 " + g["id"])
        generated = [g["id"] for g in seg if not g.get("passthrough")]
        check(
            j["test"] in generated and j["reason"],
            "test must contain a target / 试片必须含替换人物",
        )
        intro = j.pop("start_note", "")
        j["source"] = dict(m, path="media/source.mp4")
        j["delivery"] = dict(
            m, video="H.264 MP4", audio="copy original", watermark="none added"
        )
        shutil.copyfile(
            Path(__file__).resolve().parents[1]
            / "assets"
            / ("AGENTS.en.md" if en else "AGENTS.md"),
            d / "AGENTS.md",
        )
        submit = (
            "Submit only the corresponding segment text with the source clip and role images. Keep jobs separate."
            if en
            else "每段仅提交相应 segments 文件正文，图片和源视频段作为媒体输入。详细执行和质检信息留在 jobs 中，不拼进提示词。"
        )
        test = next(g for g in seg if g["id"] == j["test"])
        count = test["keep"][1] - test["keep"][0]
        start = (
            f"Match the original audio over {count} frames.\nRead AGENTS.md and timeline.json. Render only {j['test']} first. {j['reason']} Complete the rest after approval."
            if en
            else f"试片交付须保持 {count} 帧和原音轨对齐。\n先读 AGENTS.md 和 timeline.json。仅制作 {j['test']} 试片。{j['reason']} 用户通过后自动完成全片。"
        )
        (d / "00_START.txt").write_text(intro + submit + start, encoding="utf8")
        (d / "frames").mkdir()
        for x in sorted(anchors):
            ff(
                "-ss",
                "%.8f" % (x / fps),
                "-i",
                src,
                "-frames:v",
                1,
                "-vf",
                "scale=448:-2",
                "-q:v",
                5,
                d / ("frames/%d.jpg" % x),
            )
            check((d / ("frames/%d.jpg" % x)).exists(), x)

        def archive():
            save(d / "timeline.json", j)
            files = sorted(
                f
                for f in d.rglob("*")
                if f.is_file() and f.name not in ("SHA256SUMS", "stage.zip")
            )
            (d / "SHA256SUMS").write_text(
                "".join(
                    hashlib.sha256(f.read_bytes()).hexdigest()
                    + "  "
                    + f.relative_to(d).as_posix()
                    + "\n"
                    for f in files
                )
            )
            z = Path(tmp) / "stage.zip"
            with zipfile.ZipFile(z, "w", 8) as h:
                for f in files + [d / "SHA256SUMS"]:
                    h.write(f, f.relative_to(d))
            size = z.stat().st_size
            if size < 25000000:
                with zipfile.ZipFile(z) as h:
                    check(h.testzip() is None, "ZIP CRC")
                out.parent.mkdir(parents=True, exist_ok=True)
                with out.open("xb") as dest, z.open("rb") as data:
                    shutil.copyfileobj(data, dest)
                print(out, size)
                return True
            z.unlink()
            return False

        dest = media / "source.mp4"
        if src.suffix.lower() == ".mp4":
            shutil.copyfile(src, dest)
            j["compressed"] = False
            if archive():
                return
        check(
            not m["subtitles"],
            "preserve subtitle streams separately / 另行保留独立字幕轨",
        )
        j["compressed"] = True
        opts = [
            "-i",
            src,
            "-map",
            "0:v:0",
            "-map",
            "0:a?",
            "-c:a",
            "copy",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
        ]
        for q in (18, 21, 24, 27):
            ff(*opts, "-crf", q, dest)
            mm, _ = probe(dest)
            check(
                all(
                    mm[k] == m[k] for k in ("width", "height", "frames", "fps", "audio")
                ),
                "stream mismatch after compression / 压缩后规格变化",
            )
            j["source"].update(mm)
            if archive():
                return
        raise ValueError(
            "over size limit, optimize images or use two-pass encoding / 超过体积预算，请优化图像或两遍编码后再试"
        )


if __name__ == "__main__":
    {"inspect": inspect, "build": build}[sys.argv[1]](*map(Path, sys.argv[2:]))
