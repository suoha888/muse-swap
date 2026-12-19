# Planning a Muse handoff

The assistant watches the video, listens to the full soundtrack and writes the plan. The script checks timing and creates the archive. Set `language` to `en` for English output. Write descriptive fields in English and keep original dialogue verbatim. The packer does not translate user text.

Read the 4 × 5 contact sheets row by row, two samples per second. Compare `pts_time` in `cuts.txt` against `pts.json`. The candidate index is not a source frame number. Check neighboring frames for missed cuts, flashes, camera swings and occlusions. Listen again where the speaker is unclear. Distinguish subtitle timing from speech. If there is no speech, use an empty dialogue array and explain why in notes.

## Sample plan

This example describes one 150-frame shot at 25 fps. Rewrite the values for each project. Media paths may be absolute or relative to the plan. Keep local paths, credentials, private files and conversations out of descriptions.

```json
{
  "language": "en",
  "task":"Recast the window passenger.", "preserve":"Keep subtitles, audio, camera motion and bystanders.",
  "video": "clip.mp4",
  "cast": {"A": {"from": "Passenger in glasses by the window", "to": "Recast as a curly-haired man with dark square glasses, navy suit and white shirt. Use the last two views for the face.", "image": "actor.png"}},
  "notes": "Preserve the two subtitle lines and pedestrians outside.",
  "shots": [{"start":0,"end":150,"main":["A"],"candidate":[],"anchors":[0,45,76,149],"action":"Medium shot. A turns right, raises his brows at frame 45, asks ‘Did you call me?’ and closes his lips at frame 76. Preserve the push-in.","risk":"A hand covers the glasses.","qc":"Only one pair of glasses remains after the hand moves."}],
  "edges": [{"start":0,"end":32,"role":"A","visible":"Blurred back of head at left","instruction":"Show curls and suit collar only."}],
  "dialogue": [{"start":45,"end":76,"speaker":"A","line":"Did you call me?","listeners":"The other passenger looks at A silently.","tolerance_ms":120}],
  "segments": [{
    "input":[0,150],"keep":[0,150],"join":"Keep the entire turn and pause.",
    "direction":"Keep only one pair of glasses when the hand moves away."
  }],
  "test":"G01","reason":"Check the turn, glasses and speech onset."
}
```

## Decide what to generate

1. Assign stable role IDs. Describe source cues, target appearance, scope and prop priority. List confirmed roles in `main` and uncertain or partial appearances in `candidate`. Record edges for reflections, hands, occlusions, re-entry and partial views. Use KEEP for bystanders. Preserve unidentified people. Group entirely unchanged footage into separate pass-through segments.
2. List each shot's framing, camera movement, eyelines, contact order, expressions, end state, risks and observable checks. Include first and last frames plus contact and expression peaks as anchors. Keep shot and delivery ranges contiguous from zero to the final exclusive frame.
3. Record each line separately with its speaker, listeners and timing. Mark off-screen voices OFF and bystanders KEEP with identifiers. Separate overlapping lines. Start with 120 ms for close-ups and 200 ms for wide shots. Wrong speakers always fail.
4. Group shots to aim for about 5–8 seconds per input. Preserve hard cuts. Split a continuous shot at a steady pose with 8–12 frames of shared input. For example at 25 fps, use [0,155) and [145,300) with keep ranges [0,150) and [150,300). Do not overlap hard cuts. Explain exceptions in join. Avoid splitting fast actions, syllables and contact peaks.
5. Choose one continuous test segment with challenging visible interactions. Explain what to check and where. Do not concatenate unrelated moments.
6. Check aspect ratio, sound, timing, frame coverage and the archive contents. Reference frames locate actions. Send actual video as input. Preserve the original soundtrack. Report any recompression.

## V4 generation prompts

Use zero-based source frames. Set task and preserve at project level and direction for each segment's prop ownership, transfers and exceptions. An optional start_note addresses the operator. Write complete shot actions with framing, timing, dialogue, speakers and reactions. The prompt includes the full from and to bindings, direction and shot actions. Keep detailed checks in jobs. Use one original reference per role. Aim for 1,000 characters. Rewrite prompts exceeding 4,000 without truncating.
For a partial shot supply a segment override such as `"actions":{"S01":"At frame 120 look up and hold the gaze."}` covering only that input. When migrating, fold brief, beats and boundary states into these fields and remove old crop, budget and duration settings.
