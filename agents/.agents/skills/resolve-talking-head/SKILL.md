---
name: resolve-talking-head
description: >
  Edit DaveOps talking-head YouTube videos in DaVinci Resolve: YouTube loudness,
  Dialogue Leveler, cut long silences, drop the recording slate, intro Dynamic
  Zoom, and static phrase punch-ins. Use when the user wants Resolve polish,
  audio loud/clear, silence cuts, intro zoom, zoom-in on phrases, or a
  talking-head edit on timeline main.
  Triggers: DaVinci Resolve, talking-head, YouTube edit, normalize audio,
  cut silences, dynamic zoom intro, punch-in, /edit. Lip-sync first via
  outofsync (orchestrator /edit). Do not use for color grading.
---

# resolve-talking-head

Polish a **talking-head** timeline in DaVinci Resolve Studio via the
`davinci-resolve` MCP. Reference style: project **experto**, timeline **main**.

Work on **`main`** **in place**. Do not duplicate timelines or create
`main-edit` / `*-backup` unless the user asks.

When the parent is `/edit` (or passes `synced` + `year` + `month` + `project`),
**create or load** that project in Resolve Project Manager folder `year/month`
(invocation date, Spanish month). Import the **synced** media only.

## When to use

- Make speech loud and even (YouTube-style)
- Cut long pauses
- Intro Dynamic Zoom + punch-ins on important phrases
- User says "edit this like the other videos" / talking-head pass

## When not to use

- Lip-sync / webcam drift → `outofsync`
- Color, titles, vertical crop, render queue (unless asked after this pass)
- Multi-cam or music videos

## Defaults (do not re-ask unless the user overrides)

| Step | Default |
| --- | --- |
| Timeline | `main`, in place |
| Project | `/edit`: `YYYY/mes/stem` (today, Spanish month). Else current project. |
| Media | `*-synced.mkv` from the recording folder. Never the unsynced original. |
| Silence | `silencedetect=noise=-35dB:d=1.2`; leave **0.3s** (0.15s each side) |
| Slate | Cut the false start: title + `intento número N` + `vamos` + applause. See below. |
| Tiny keeps | Drop segments **&lt; 10 frames** |
| Loudness | `NormalizeAudioLevel` mode **YouTube**, **relative**, all audio clips together |
| Leveler | Dialogue Leveler on: moderate, reduce loud, lift soft, background reduction |
| Voice Isolation | Off unless asked |
| Fades | Audio **3 frames** in and out on every clip |
| Intro | First **~2s** of the **kept** timeline (after the slate is gone): **Dynamic Zoom only**, `ZoomX=1.0` |
| Punch-ins | **Static** `ZoomX/Y` **1.25–1.55** (typical ~1.35), gang on, **no Dynamic Zoom** |
| Framing | Dave is **low-right**. Zoom **and** `Pan`/`Tilt` so he stays in frame. Do **not** zoom center-only. |
| Phrase count | **8–12**, duration **1.5–4s**, **≥8s** apart, not overlapping intro |
| Language | Spanish (`es`) unless transcription says otherwise |

**Hard zoom rule:** intro = Dynamic Zoom and Zoom 1.0. Phrase clips = static zoom only. Never enable both on the same clip.

**Framing:** default punch-in keeps Dave visible (low-right). Center zoom crops him out. Scale position with zoom, from his face punches (~1.3× → Pan ≈ −270, Tilt ≈ +155):

`Pan ≈ -900 * (ZoomX - 1)`, `Tilt ≈ 520 * (ZoomX - 1)`

Exception: if he is pointing at / selecting something on screen (code, UI, a diagram), punch **that** instead — do not drag him into frame. If he already set Pan/Tilt on a clip, leave it.

## Workflow

Do these in order. After silence rebuild, audio and zooms are applied to the **new** clips.

1. Confirm Resolve is running. If `/edit` handoff is present, bootstrap the project (see below). Then confirm `main` is loaded. Note fps, source file, in/out (source start/end frames).
2. Detect silences with ffmpeg on the media path (audio-only). Build keep ranges inside the current source in/out. See `references/api.md`.
3. `TranscribeAudio` on the media pool item (poll if the 60s MCP timeout hits). Skip `(...)` segments. Cut the recording slate (below) before picking hooks. Pick 8–12 hooks (questions, definitions, emphasis, CTAs).
4. Split keep ranges into clips: intro 2s of what remains, phrase windows, the rest. Rebuild `main`: delete existing clips (ripple) or recreate `main` and append. `AppendToTimeline` with **exclusive** `endFrame` (`inclusive_end + 1`).
5. Set intro properties (Dynamic Zoom). Set phrase properties (static zoom **plus** low-right Pan/Tilt, unless the phrase is him selecting on-screen content).
6. `NormalizeAudioLevel` YouTube + relative on **all** audio items together. Enable Dialogue Leveler + 3-frame fades on each audio clip.
7. Verify: no timeline gaps, slate gone, intro dyn-zoom only on the real open, phrase clips `ZoomX>1` and `DynamicZoomEnabled=false`, face punches have non-zero Pan/Tilt (low-right), volume up, leveler on. Report duration before/after, whether the slate was cut, and punch-in count.

## Project bootstrap (`/edit`)

Invocation date, not recording date. Example: `/edit` on 19 Sep 2026 → folder `2026/septiembre`.

1. `pm.GotoRootFolder()`
2. Open or create `year`. Open or create Spanish `month`. If a folder exists with different case (`Julio` vs `julio`), open it — do not duplicate.
3. `LoadProject(name)` if it exists in that folder, else `CreateProject(name)`.
4. Import synced media if missing (`ImportMedia([{ "FilePath": synced }])`).
5. If there is no `main`, `CreateEmptyTimeline("main")` and append the clip. If `main` exists, edit it in place.

Project `name` = media stem with `-synced` stripped.

## Recording slate (false start)

Most recordings open with Dave starting the take, not the video. It is not content.

Typical shape, first ~15s: a disposable working title, then `intento número` / `intento numero` plus the take (`uno`, `dos`, …), then `vamos`, then he applauds. Wording of the title changes every time. The clap often has no words.

Read the first ~20s of the transcription (word timecodes, not the long segment blob). If that opening has `intento` + `número`/`numero` + `vamos`, drop it:

- Cut from source start through the end of `vamos`, the applause, and the pause after the clap.
- The first kept frame is the first real line (the sentence after that pause). Do not keep the title, the take count, `vamos`, or the clap.
- Silence detection will not remove this. The slate is speech plus a clap, not a 1.2s silence.
- Apply the cut before intro and punch-ins. Intro Dynamic Zoom is the first ~2s **after** this cut.
- Do not punch-in on the working title or on `intento número` / `vamos`.
- If that pattern is not in the first ~20s, do not invent a slate cut.

## Phrase picking

From transcription text (source timecode → source frames):

- Prefer questions, “especialista / generalista / senior / importante”, definitions, CTAs
- Skip `(...)`, skip the slate, skip the intro window, skip keeps that were deleted as silence
- Cap 8–12; if many candidates, take the strongest and keep ≥8s source-gap

## Agent rules

1. Load this skill before editing talking-head timelines in Resolve.
2. Edit `main` in place. Do not invent backup timelines. `/edit` projects live in Project Manager `YYYY/mes` for **today**.
3. Never combine static zoom and Dynamic Zoom on one clip. Never punch in on zoom alone — set Pan/Tilt so Dave (low-right) stays visible, unless the shot is meant to show on-screen content he is selecting.
4. Do not use Voice Isolation or independent per-clip normalize unless asked.
5. Quote media paths; run ffmpeg in the real environment (readonly analysis).
6. Resolve scripts: use MCP `run_script` first; `run_script_unsafe` only for OS/ffmpeg inside Resolve.
7. After the pass, one short summary: new duration, audio treatment, slate cut (or not), intro, N punch-ins.
