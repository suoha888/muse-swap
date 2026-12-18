# Muse execution guide

Read `timeline.json` for the cast, source, shots, segments, test and delivery settings. Consult the matching files in `jobs/`, `dialogue.json` and `edges.json`. All frame ranges are zero-based, start inclusive and end exclusive.

## Generate the test first

1. Render only the named test segment. Use the video covering its full `input` range. Attach the relevant role images separately. Optional `views.face` and `views.body` belong to the same person as the main image.
2. Submit only the text of the corresponding `segments/Gxx.txt`. Its times are relative to the start of the input clip. Keep the detailed job records and QC notes out of the generation prompt. Copy segments marked `passthrough` directly.
3. Check the result with sound. Show the user the test with original audio and key frames. Wait for explicit approval. If changes are requested, repair only that segment within budget and request approval again. Reuse the approved take for final assembly.
4. Count the test once in `budget.initial`. Share `budget.repairs` across the project. Reserve one initial attempt for each remaining render. Stop at the authorized limit, on a block, on no usable result or after two repairs without improvement. Report the affected shots, attempts, errors and available task IDs. Never purchase credits automatically.

## Keep the performances consistent

Follow each role's scope and the project notes. Makeup changes preserve identity and facial structure. Face-only changes preserve hair, clothes, build and accessories. Full recasting follows the target's appearance and the original performance, framing, light, focus and props. Preserve bystanders. Track identity through cuts, reflections and occlusions. Never invent a hidden face.

Keep each speaker's lip movements on the correct person, including overlapping speech. Preserve listeners' reactions. Leave off-screen voices off screen. Keep subtitle text, position and timing. Add no titles, watermarks or music.

## Assemble and verify

- Match the nearest supported duration while preserving all actions. Record actual dimensions, frame rate, duration, padding, retiming and alignment error. Preserve aspect ratio, remove padding and report any upscaling. Preserve the original duration even for very short clips.
- Align cuts and actions on the original timeline before trimming to the absolute `keep` ranges. Remove overlap once. Match opening and closing states on continuous shots and respect deliberate changes at hard cuts. Reuse the original audio once for the final timeline without dubbing or voice changes.
- Compare events in milliseconds at source frame rate. Event-specific `tolerance_ms` overrides defaults. Apply `qc_limits.prop_ms` to prop transfers and `lip_ms` to marked lip closures. A closure must occur within its window. Count missing accessories only where visible, against `missing_ms`. Swapped identities, duplicate props and missing required actions fail.
- Review at normal speed with audio. Record target and measured frames, offsets and unresolved checks in `QC.md`. For each shot check identity and clothes, speech, occlusion, background and subtitles, and expressions and contact. Inspect both joins after repairs. Keep the best take and disclose deviations.
- Deliver the highest-quality master, downloadable MP4 and QC report. Verify runtime, pixel dimensions, frame count and audio sync. The 25 MB limit applies only to the input handoff ZIP.
