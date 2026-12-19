# Muse execution guide

Read `timeline.json` for the cast, source, shots, segments, test and delivery settings. Consult the matching files in `jobs/`, `dialogue.json` and `edges.json`. All frame ranges are zero-based, start inclusive and end exclusive.

## Generate the test first

1. Render only the named test segment. Use the video covering its full `input` range. Attach the relevant role images separately.
2. Submit only the text of the corresponding `segments/Gxx.txt`. Subtract the input start from absolute source frames to get local indices. Keep the detailed job records and QC notes out of the generation prompt. Copy segments marked `passthrough` directly.
3. Check the result with sound. Show the user the test with original audio and key frames. Wait for explicit approval. If changes are requested, repair only that segment within budget and request approval again. Reuse the approved take for final assembly.
4. Reserve credits for repairs. Stop on a block or insufficient credits and report actual errors. Never purchase credits automatically.

## Keep the performances consistent

Follow each role's scope and the project notes. Makeup changes preserve identity and facial structure. Face-only changes preserve hair, clothes, build and accessories. Full recasting follows the target's appearance and the original performance, framing, light, focus and props. Preserve bystanders. Track identity through cuts, reflections and occlusions. Never invent a hidden face.

Keep each speaker's lip movements on the correct person, including overlapping speech. Preserve listeners' reactions. Leave off-screen voices off screen. Keep subtitle text, position and timing. Add no titles, watermarks or music.

## Assemble and verify

- Respect hard cuts and remove shared context by keeping each keep range once. Preserve aspect ratio, duration and frame rate. Restore original audio once. Report native dimensions and any scaling or deviations. Check lip timing against dialogue and inspect each prop transfer. After two unsuccessful repairs change strategy, then report remaining failures.
- Review at normal speed with audio. Record target and measured frames, offsets and unresolved checks in `QC.md`. For each shot check identity and clothes, speech, occlusion, background and subtitles, and expressions and contact. Inspect both joins after repairs. Keep the best take and disclose deviations.
- Deliver the highest-quality master, downloadable MP4 and QC report. Verify runtime, pixel dimensions, frame count and audio sync. The 25 MB limit applies only to the input handoff ZIP.
