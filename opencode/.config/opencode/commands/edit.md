---
description: Lip-sync then talking-head edit a recording in DaVinci Resolve
---

Run the DaveOps talking-head pipeline on this recording:

$ARGUMENTS

You are the orchestrator. Do **not** sync or edit yourself. Invoke the two subagents **in order** via the Task tool. Stop if sync fails.

## 1. Resolve the input

- `$ARGUMENTS` is a media path (often `file.mkv`). Make it absolute (cwd + path if relative).
- If the user passed `*-synced.mkv`, treat that as already synced.

## 2. Sync — Task `outofsync`

Call the **outofsync** subagent with the absolute input path.

It must write `INPUT-synced.mkv` **in the same directory as the recording** (never move it). Skip writing if that file already exists unless the user asked to re-sync.

Require this JSON back (or abort):

```json
{
  "ok": true,
  "input": "/abs/recording.mkv",
  "output": "/abs/recording-synced.mkv",
  "skipped": false,
  "classification": "fixed|drift|already-synced",
  "offset_ms": 0,
  "crop": "640:520:1280:560"
}
```

If `ok` is not true, tell the user and **do not** start Resolve.

## 3. Edit — Task `resolve-talking-head`

Today's date (invocation, not recording date) decides the Resolve Project Manager folder: `YYYY` / Spanish month (`enero`…`septiembre`…, match existing folder case if present).

Project name = file stem with `-synced` stripped (e.g. `k8s-platform-synced.mkv` → `k8s-platform`).

Call the **resolve-talking-head** subagent with the sync JSON plus:

- `project`: stem
- `year`: e.g. `2026`
- `month`: e.g. `septiembre`
- `synced`: the `output` path from step 2

It must create or load that project in that folder, use timeline `main`, import the **synced** file (never the unsynced original), and run the talking-head pass.

## 4. Report

One short summary from the Resolve agent: synced path, project `YYYY/mes/name`, duration before/after, audio, intro, punch-in count.
