# Resolve talking-head API

Use DaVinci Resolve MCP (`davinci-resolve`). Call `get_whats_new` when needed.
Prefer `search_scripting_api` / `get_scripting_api` over guessing names.

## Project Manager (`/edit`)

```python
pm = resolve.GetProjectManager()
pm.GotoRootFolder()

def open_or_create(name):
    existing = pm.GetFolderListInCurrentFolder() or []
    match = next((f for f in existing if f.lower() == name.lower()), None)
    if match:
        return pm.OpenFolder(match)
    pm.CreateFolder(name)
    return pm.OpenFolder(name)

open_or_create(year)    # "2026"
open_or_create(month)   # "septiembre" (reuse Julio/Junio/Mayo if present)
projects = pm.GetProjectListInCurrentFolder() or []
if name in projects:
    project = pm.LoadProject(name)
else:
    project = pm.CreateProject(name)

mp = project.GetMediaPool()
imported = mp.ImportMedia([{"FilePath": synced_path}])
tls = [project.GetTimelineByIndex(i) for i in range(1, project.GetTimelineCount() + 1)]
main = next((t for t in tls if t and t.GetName() == "main"), None)
if not main:
    main = mp.CreateEmptyTimeline("main")
    mpi = imported[0] if imported else mp.GetRootFolder().GetClipList()[0]
    mp.AppendToTimeline([mpi])
project.SetCurrentTimeline(main)
```

Spanish months: enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre.

## Inspect

```python
tl = project.GetCurrentTimeline()  # expect name "main"
fps = float(tl.GetSetting("timelineFrameRate") or 30)
v = tl.GetItemListInTrack("video", 1) or []
a = tl.GetItemListInTrack("audio", 1) or []
item = v[0]
mpi = item.GetMediaPoolItem()
path = mpi.GetClipProperty("File Path")
src_start = item.GetSourceStartFrame()
src_end = item.GetSourceEndFrame()  # treat as exclusive on appended clips
```

Clip `GetProperties()` for video: `ZoomX`, `ZoomY`, `ZoomGang`, `Pan`, `Tilt`, `DynamicZoomEnabled`, `DynamicZoomEase`.
For audio: `AudioVolume`, `AudioDialogueLevelerEnabled`, …

## Silence → keep ranges

ffmpeg (audio only):

```bash
ffmpeg -hide_banner -vn -i "$MEDIA" -af silencedetect=noise=-35dB:d=1.2 -f null -
```

Parse `silence_start` / `silence_end`. For each silence longer than 1.2s, cut the **middle**, leaving **0.15s** on each side (0.3s gap remains).

- Clip cuts to the used source window `[src_start, src_end)`.
- Merge overlapping cuts.
- Invert to keep ranges as **inclusive** `[startFrame, endFrame]`.
- Drop keeps with `(end-start+1) < 10`.
- Then apply the recording-slate cut from `SKILL.md` (false start: title + `intento número N` + `vamos` + applause). Raise the first keep so it starts at the first real line. Do not leave the slate in the timeline, and do not treat it as the Dynamic Zoom intro.

Frame conversion: `frame = int(round(t * fps))`.

## Rebuild `main`

There is **no blade/split API**. Rebuild by appending source extents.

`AppendToTimeline` `endFrame` is **exclusive**: duration = `endFrame - startFrame`. If keeps are inclusive, pass `endFrame: inclusive_end + 1`.

```python
mp = project.GetMediaPool()
tl = project.GetCurrentTimeline()
mpi = tl.GetItemListInTrack("video", 1)[0].GetMediaPoolItem()

# remove current clips
items = (tl.GetItemListInTrack("video", 1) or []) + (tl.GetItemListInTrack("audio", 1) or [])
if items:
    tl.DeleteClips(items, True)

infos = [{"mediaPoolItem": mpi, "startFrame": s, "endFrame": e + 1} for s, e, tag in clips]
mp.AppendToTimeline(infos)
```

If delete+append misbehaves, `CreateEmptyTimeline("main")` is **not** preferred (user wants a single `main`). Fix the existing `main` clips.

Appending a video+audio MPI with no `mediaType` keeps A/V linked.

After append, clips must abut (`item[i].GetEnd() == item[i+1].GetStart()`).

## Intro vs punch-in properties

Intro (first ~60 frames at 30 fps):

```python
item.SetProperties({
    "TransformEnabled": True,
    "ZoomGang": True,
    "ZoomX": 1.0,
    "ZoomY": 1.0,
    "DynamicZoomEnabled": True,
    "DynamicZoomEase": resolve.DYNAMIC_ZOOM_EASE_IN_AND_OUT,
})
```

Phrase punch-in (static only). Dave sits **low-right**; zoom without pan/tilt crops him out.

```python
z = 1.35  # pick 1.25–1.55
item.SetProperties({
    "TransformEnabled": True,
    "ZoomGang": True,
    "ZoomX": z,
    "ZoomY": z,
    "Pan": -900.0 * (z - 1.0),   # ~-270 at 1.3×
    "Tilt": 520.0 * (z - 1.0),    # ~+155 at 1.3×
    "DynamicZoomEnabled": False,
})
```

If the phrase is him selecting on-screen content (code/UI), pan toward that instead of his face. If he already set Pan/Tilt, do not overwrite.

API cannot keyframe Inspector zoom. Punch-ins **must** be their own clips. API cannot set Dynamic Zoom start/end boxes; intro uses Resolve defaults.

## Audio

```python
audio = tl.GetItemListInTrack("audio", 1) or []
tl.NormalizeAudioLevel(audio, {
    "normalizationMode": "YouTube",
    "setLevelMode": resolve.NORMALIZE_AUDIO_SET_LEVEL_RELATIVE,
})
for a in audio:
    a.SetProperties({
        "AudioDialogueLevelerEnabled": True,
        "AudioDialogueLevelerMode": resolve.DIALOGUE_LEVELER_MODE_OPTIMIZE_MODERATE_LEVELS,
        "AudioDialogueLevelerReduceLoudDialogue": True,
        "AudioDialogueLevelerLiftSoftDialogue": True,
        "AudioDialogueLevelerBackgroundReduction": True,
    })
    a.SetFades({"FadeIn": 3.0, "FadeOut": 3.0})
```

`GetNormalizeAudioModes()` includes `"YouTube"`. Do **not** use independent per-clip normalize (short clips spike).

Voice Isolation stays off unless requested:

```python
a.SetVoiceIsolationState({"isEnabled": False, "amount": 0})
```

## Transcription → phrase windows

```python
ok = mpi.TranscribeAudio()
tr = mpi.GetTranscription()  # {language, segments: [{start, end, text, words}]}
```

MCP `run_script` timeout max 60s. If it dies mid-transcribe, poll `GetTranscription()` until `segments` is populated.

Timecodes look like `HH:MM:SS:FF` at timeline fps, on the **source** clip (Start TC usually `00:00:00:00`):

```python
def tc_to_frame(tc, fps=30):
    h, m, s, f = map(int, tc.split(":"))
    return ((h * 60 + m) * 60 + s) * int(fps) + f
```

Intersect phrase `[zs, ze]` inclusive with keep ranges; emit separate clips tagged `zoom`. Skip intro source frames.

## Verify

- `main` is current; clip count = planned
- No gaps on V1/A1
- Exactly one intro clip: `DynamicZoomEnabled` and `ZoomX == 1.0`
- Each punch-in: `ZoomX >= 1.25` and `DynamicZoomEnabled is False`
- Face punch-ins: `Pan < 0` and `Tilt > 0` (low-right). Skip this check when the punch is on-screen content.
- Audio: `AudioVolume` raised, leveler enabled, fades 3
- Report `durSec = (tl.GetEndFrame() - tl.GetStartFrame()) / fps`
