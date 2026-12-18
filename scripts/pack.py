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


def clean(value, name):
    check(isinstance(value, str) and value.strip(), "Missing field / 请补充 " + name)
    check(
        not re.search(r"\d\s*帧|帧\s*\d|\bframe\s*\d|\d\s*frames?\b", value, re.I),
        name + " Move frame times into beats / 请改为动作描述，时点用 beats 单独标注",
    )
    return value.strip()


def render_segment(g, shots, cast, fps, durations, language="zh"):
    en = language == "en"
    a, b = g["input"]
    gid = g["id"]
    seconds = (b - a) / fps
    target = min(durations, key=lambda x: abs(x - seconds))
    g.update(
        input_seconds=round(seconds, 6),
        target_seconds=target,
        estimated_speed_change_pct=round((target / seconds - 1) * 100, 2),
    )
    active = [s for s in shots if s["start"] < b and a < s["end"]]
    g["shots"] = [s["id"] for s in active]
    roles = {r for s in active for r in s["main"] + s["candidate"]}
    g["roles"] = [k for k in cast if k in roles]
    if not roles:
        g["passthrough"] = True
        return (
            "Keep the original keep range without rendering."
            if en
            else "原段直通，按 keep 裁取，不生成。"
        )
    lines = [
        (
            f"Follow the source performance. Times start at zero in this {seconds:.3f} s clip. Preserve camera motion, actions, lip movements, scenery and bystanders. Keep occluded faces hidden. Add no subtitles."
            if en
            else f"按所附原片表演，时点从本段开头算起，全段约 {seconds:.3f} 秒。保留原运镜、动作、口型、场景和其他人。遮挡处不补脸，不新增字幕。"
        )
    ]
    for k in g["roles"]:
        c = cast[k]
        identity = c.get("brief") or (c["from"] + " → " + c["to"])
        lines.append(f"{k} ({k}.jpg) " + clean(identity, k + " role / 角色绑定"))
    lines.append(
        ("Opening — " if en else "开场：")
        + clean(
            g.get("opening"),
            gid
            + " opening（add opening, closing and beats / 旧计划请补首尾状态与 beats）",
        )
    )
    events = g.get("beats")
    check(isinstance(events, list) and events, gid + " missing beats / 缺少 beats")
    last = a - 1
    for event in events:
        frame = event["at"]
        check(
            type(frame) == int and a <= frame < b and frame >= last,
            gid + " beat outside input or out of order / 动作越界或未排序",
        )
        last = frame
        if "tolerance_ms" in event:
            check(
                type(event["tolerance_ms"]) == int and event["tolerance_ms"] >= 0,
                gid + " invalid tolerance / 时间容差错误",
            )
    for s in active:
        x, y = max(a, s["start"]), min(b, s["end"])
        if x > a:
            lines.append(
                f"Hard cut at {(x-a)/fps:.3f} s." if en else f"{(x-a)/fps:.3f} 秒硬切。"
            )
        selected = [e for e in events if x <= e["at"] < y]
        if not s["main"] and not s["candidate"]:
            lines.append("Keep this shot unchanged." if en else "此镜保持原样。")
            continue
        check(selected, gid + " missing beat / 缺少动作 " + s["id"])
        for e in selected:
            sec = (e["at"] - a) / fps
            e["relative_seconds"] = round(sec, 4)
            lines.append(
                (f"At {sec:.3f} s, " if en else f"约 {sec:.3f} 秒，")
                + clean(e["text"], gid + " beat / 动作")
            )
    lines.append(
        ("Closing — " if en else "收尾：") + clean(g.get("closing"), gid + " closing")
    )
    prompt = "\n".join(lines)
    g["prompt_chars"] = len(prompt)
    check(
        len(prompt.encode("utf-16-le")) // 2 <= 4000,
        gid
        + " over 4000 characters, shorten brief or beats / 超过 4000 字符，请精简 brief 或 beats 后重建，不能截断",
    )
    if len(prompt) > 1000:
        print(
            gid,
            "aim for 1000 characters, current length / 建议精简到约 1000 字符，目前",
            len(prompt),
        )
    if abs(g["estimated_speed_change_pct"]) > 3:
        print(
            gid,
            "review cuts, estimated speed change % / 核对分段与切点，预计变速 %",
            g["estimated_speed_change_pct"],
        )
    return prompt


def add_views(cast, media):
    for k, c in cast.items():
        boxes = c.pop("crops", {})
        if not boxes:
            continue
        check(
            set(boxes) == {"face", "body"},
            k + " provide both face and body / 需同时提供 face、body",
        )
        c["views"] = {}
        for name, (x, y, w, h) in boxes.items():
            check(
                0 <= x < x + w <= 1.000001 and 0 <= y < y + h <= 1.000001,
                k + " crop out of range / 裁切框越界",
            )
            dst = media / (k + "_" + name + ".jpg")
            vf = f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y}:exact=1,scale=-2:min(ih\\,1024)"
            ff("-i", media / (k + ".jpg"), "-vf", vf, "-frames:v", 1, "-q:v", 3, dst)
            c["views"][name] = "media/" + dst.name


def build(plan, out):
    check(not out.exists(), "choose an unused output path / 请选未占用的输出文件名")
    j = json.loads(plan.read_text())
    language = j.setdefault("language", "zh")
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
        durations = j.setdefault("native_seconds", [6, 7])
        check(
            isinstance(durations, list)
            and durations
            and all(type(x) in (int, float) and 0 < x < 3600 for x in durations),
            "invalid native durations / 原生时长",
        )
        repairs = j.setdefault("repair_budget", 2)
        check(type(repairs) == int and repairs >= 0, "invalid repair budget / 返修次数")
        j.setdefault("qc_limits", dict(prop_ms=200, missing_ms=120, lip_ms=120))
        for field in ("prop_ms", "missing_ms", "lip_ms"):
            check(
                type(j["qc_limits"].get(field)) == int and j["qc_limits"][field] >= 0,
                "invalid QC threshold / 验收阈值 " + field,
            )
        for i, g in enumerate(seg, 1):
            a, b = g["input"]
            span(a, b)
            u, v = g["keep"]
            check(a <= u < v <= b and g["join"], g)
            g["id"] = "G%02d" % i
            g["prompt"] = "segments/" + g["id"] + ".txt"
            g.pop("passthrough", None)
            prompt = render_segment(g, shots, cast, fps, durations, language)
            (d / g["prompt"]).write_text(prompt, encoding="utf8")
            if i > 1:
                overlap = seg[i - 2]["input"][1] - a
                same_shot = u not in [s["start"] for s in shots]
                ok = (
                    (
                        round(0.3 * fps) <= overlap <= round(0.5 * fps)
                        or 8 <= overlap <= 12
                    )
                    if same_shot
                    else overlap == 0
                )
                check(ok, "invalid overlap / 重叠 " + g["id"])
        generated = [g["id"] for g in seg if not g.get("passthrough")]
        check(
            j["test"] in generated and j["reason"],
            "test must contain a target / 试片必须含替换人物",
        )
        j["budget"] = dict(
            initial=len(generated), repairs=repairs, total=len(generated) + repairs
        )
        add_views(cast, media)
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
        (d / "00_START.txt").write_text(
            (
                f"Read AGENTS.md and timeline.json. Start with {j['test']} only. {j['reason']} "
                f"Wait for explicit approval, then reuse the approved clip. Submit only the matching segment text. "
                f"Budget: {len(generated)} initial renders including the test, plus {repairs} shared repairs. "
                "Stay within the user's authorization and stop at the limit."
            )
            if en
            else "先读 AGENTS.md 和 timeline.json。仅制作 "
            + j["test"]
            + " 试片。"
            + j["reason"]
            + f" 用户明确通过后完成其余段，复用通过的试片。只提交对应 segments 正文。首次生成共 {len(generated)} 次（含试片），全片共享 {repairs} 次返修，按实际授权执行，超限停止。"
        )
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
            if any(c.get("views") for c in cast.values()):
                for c in cast.values():
                    for path in c.pop("views", {}).values():
                        (d / path).unlink()
                print(
                    "omitting optional crops to preserve the original video / 为保留原片画质，撤下可选裁图，仅保留原参考图"
                )
                z.unlink()
                return archive()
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
