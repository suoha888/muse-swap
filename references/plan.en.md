# Planning a Muse handoff

The assistant watches the video, listens to the full soundtrack and writes the plan. The script checks timing and creates the archive. Set `language` to `en` for English output. Write descriptive fields in English and keep original dialogue verbatim. The packer does not translate user text.

Read the 4 × 5 contact sheets row by row, two samples per second. Compare `pts_time` in `cuts.txt` against `pts.json`. The candidate index is not a source frame number. Check neighboring frames for missed cuts, flashes, camera swings and occlusions. Listen again where the speaker is unclear. Distinguish subtitle timing from speech. If there is no speech, use an empty dialogue array and explain why in notes.

## Sample plan

This example describes one 150-frame shot at 25 fps. Rewrite the values for each project. Media paths may be absolute or relative to the plan. Keep local paths, credentials, private files and conversations out of descriptions.

```json
{
  "language": "en",
  "video": "clip.mp4",
  "cast": {"A": {"from": "Passenger in glasses by the window", "to": "Recast as a curly-haired man with dark square glasses, navy suit and white shirt. Use the last two views for the face.", "image": "actor.png"}},
  "notes": "Preserve the two subtitle lines and pedestrians outside.",
  "shots": [{"start":0,"end":150,"main":["A"],"candidate":[],"anchors":[0,45,76,149],"action":"Medium shot. A turns right, raises his brows and speaks. Preserve the push-in.","risk":"A hand covers the glasses.","qc":"Only one pair of glasses remains after the hand moves."}],
  "edges": [{"start":0,"end":32,"role":"A","visible":"Blurred back of head at left","instruction":"Show curls and suit collar only."}],
  "dialogue": [{"start":45,"end":76,"speaker":"A","line":"Did you call me?","listeners":"The other passenger looks at A silently.","tolerance_ms":120}],
  "segments": [{
    "input":[0,150],"keep":[0,150],"join":"Keep the entire turn and pause.",
    "opening":"A faces away. The other passenger sits at right.",
    "beats":[{"at":0,"text":"A faces away."},{"at":45,"text":"A turns right, raises his brows and asks 'Did you call me?' The listener looks at A."},{"at":76,"text":"A closes his mouth and holds his gaze.","tolerance_ms":120}],
    "closing":"A looks right with glasses intact and mouth closed."
  }],
  "test":"G01","reason":"Check the turn, glasses and speech onset."
}
```

## Decide what to generate

1. Assign stable role IDs. Describe source cues, target appearance, scope and prop priority. List confirmed roles in `main` and uncertain or partial appearances in `candidate`. Record edges for reflections, hands, occlusions, re-entry and partial views. Use KEEP for bystanders. Preserve unidentified people. Group entirely unchanged footage into separate pass-through segments.
2. List each shot's framing, camera movement, eyelines, contact order, expressions, end state, risks and observable checks. Include first and last frames plus contact and expression peaks as anchors. Keep shot and delivery ranges contiguous from zero to the final exclusive frame.
3. Record each line separately with its speaker, listeners and timing. Mark off-screen voices OFF and bystanders KEEP with identifiers. Separate overlapping lines. Start with 120 ms for close-ups and 200 ms for wide shots. Wrong speakers always fail.
4. Group shots to approach supported native durations. Preserve hard cuts. Split a continuous shot at a steady pose with about 0.3–0.5 seconds of shared input. For example at 25 fps, use [0,155) and [145,300) with keep ranges [0,150) and [150,300). Do not overlap hard cuts. Explain exceptions in join. Avoid splitting fast actions, syllables and contact peaks.
5. Choose one continuous test segment with challenging visible interactions. Explain what to check and where. Do not concatenate unrelated moments.
6. Check aspect ratio, sound, timing, frame coverage and the archive contents. Reference frames locate actions. Send actual video as input. Preserve the original soundtrack. Report any recompression.

## Keep prompts concise

- Opening and closing describe the first and last input frames, including position, wardrobe, prop ownership and occlusion. Mention actions that must wait. Include anchors for both ends. Check adjacent segments for continuity.
- Place a beat in each intersection of the input and a shot containing targets. Use sorted absolute frame indices in `at`. Write visible actions, dialogue, exceptions and reactions in `text` without frame numbers. Relative seconds are calculated from the input start, including overlap. Set event-specific `tolerance_ms` where useful. Update older plans from the footage.
- Optional `cast.A.brief` replaces both from and to in the prompt. Include the source cues, target and scope. Keep full QC records in jobs. Never concatenate JSON or jobs into the prompt.
- For verified multi-view layouts, optional `crops` such as `{"face":[0.6,0.12,0.2,0.65],"body":[0,0,0.2,1]}` specify normalized left, top, width and height. Check all four edges for the crown, chin, shoes and neighboring views. Omit if unsuitable. The packer removes optional crops before recompressing video.
- Set `native_seconds` to available durations. The fallback [6,7] is a planning estimate. Estimated speed change is (target duration / input duration − 1) × 100 percent. For deviations above 3 percent, revisit boundaries or explain why the action needs the full interval. Measure actual output separately.
- Each generated segment has one initial attempt including the test. The shared `repair_budget` defaults to 2. Respect lower user limits. Counts represent calls, not money. Optional `qc_limits` defaults to `{"prop_ms":200,"missing_ms":120,"lip_ms":120}`. Event settings take precedence.
