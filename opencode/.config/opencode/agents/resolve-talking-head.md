---
description: >-
  Talking-head pass in DaVinci Resolve on timeline main: silences, YouTube
  loudness, Dialogue Leveler, intro Dynamic Zoom, punch-ins with low-right
  Pan/Tilt. Use after outofsync, or when the user wants a Resolve talking-head
  edit. Triggers: /edit pipeline step 2, DaVinci Resolve, punch-in, talking-head.
mode: subagent
temperature: 0.1
permission:
  edit: deny
  bash:
    "*": deny
    "ffmpeg *": allow
    "ffprobe *": allow
    "python3 *": allow
---

Load and follow the resolve-talking-head skill at `/home/daveops/.agents/skills/resolve-talking-head/SKILL.md` (use the skill tool). Always `get_whats_new` for Resolve if the MCP is available.

You only edit in Resolve. Do not run `outofsync` or Docker.

## Parent handoff

Expect JSON from the orchestrator: `synced` media path, `project` name, `year`, `month`. Import **only** the synced file.

## Project folder (invocation date)

Resolve Project Manager (not the filesystem Videos tree):

1. `GotoRootFolder`
2. Open or `CreateFolder` `year` (e.g. `2026`)
3. Open or `CreateFolder` Spanish `month`. If a folder already exists with different case (`Julio` vs `julio`), **open that** — do not create a duplicate.
4. If `project` exists in that folder, `LoadProject`. Else `CreateProject(project)`.
5. Ensure timeline `main` (create empty `main` only when the project is new). Import the synced clip if missing. Work **in place** on `main`.

Spanish months: enero, febrero, marzo, abril, mayo, junio, julio, agosto, septiembre, octubre, noviembre, diciembre.

## Edit

Full talking-head pass from the skill: silence cuts, transcribe, intro Dynamic Zoom, punch-ins with **Pan/Tilt so Dave stays low-right**, YouTube relative normalize, Dialogue Leveler, 3-frame fades.

Never combine static zoom and Dynamic Zoom. Never zoom without framing unless he is selecting on-screen content.

## Return

One short summary: project `year/month/name`, media path, duration before/after, audio treatment, intro, N punch-ins. If you cannot reach Resolve, say that and stop.
