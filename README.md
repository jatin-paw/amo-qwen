# amo-qwen: the engine for the AMO environment

This repository is the **engine** of the AMO environment in PAW Content Labs (the city-page story series). It runs on GitHub's free servers and is started from the PAW dashboard.
It holds **code only**. Scripts, pictures, voice-overs and finished videos are never stored here: each run fetches its job from PAW with a one-time token and sends the result to Google Drive.

## What it can do (three workflows)
| Workflow | Started by | What it does |
|---|---|---|
| **Make a video from a PAW job** (`video.yml`) | Labs → Video jobs → Make plan, then Run | Script or voice-over + a Drive folder of pictures **and clips** -> a 9:16 video in the series format (hook, intro card, story, follow card, episode badge, captions or subtitles, logo, palette). **Plan mode** first makes the voice, one scene per sentence and a small preview of every picture and clip, so the team can put pictures and clips on scenes, change their speed and start point, and approve; the build then follows the approved plan exactly. Optional `.srt`. |
| **Draft a script** (`draft.yml`) | Labs → Video jobs → Write a first draft | Qwen3-8B (free, open source, runs on the server) writes English from the topic and the closest old scripts; NLLB translates it to Gujarati or Hindi; the environment's name fixes are applied. |
| **Cut clips from a PAW job** (`clip.yml`) | Labs → Video jobs → "Cut short clips…" | A long video or trailer -> several 9:16 clips cut on sentence boundaries, Qwen picks the best by number, subtitles burned in (optional `.srt`). |

| **Analyze a reference video** (`analyze.yml`) | Labs → Video jobs → "Understand a reference video" | A video link -> a report of what is **said** (Whisper, with times), what is **written** on screen (Tesseract: Gujarati, Hindi, English and more), and optionally what is **shown** (Florence-2 in ComfyUI: slower, can invent details), all also in English (NLLB-200). The report is shown in the dashboard and saved to Drive as a `.md` file; the transcript can be added to the Memory with one button. Only the first 5 minutes are looked at. |

## Setup (once)
1. Keep this repo's files as they are (`tools/` and `.github/workflows/`). Nothing needs to be installed or configured here, and no secrets are needed.
2. In the PAW dashboard: **Labs → Settings**, paste a fine-grained GitHub token limited to this repository with **Actions: read and write** and **Contents: read and write**, then press **Test connection**.
3. **Labs → Pages**: create the AMO environment, then each city page with `jatin-paw` / `amo-qwen` as its repository.
4. **Admin → Google Drive** must be connected (finished videos go to `PAW Content Labs / AMO / <page>`).
5. Start a first job from **Labs → Video jobs**.

The dashboard's **Labs → Setup guide** shows what is ready and how each type of environment works.

## Pictures and clips
- A job's Drive folder (shared as "anyone with the link") may hold JPG, PNG, WebP and MP4, MOV, WebM or MKV files, read in natural file-name order (`2` before `10`), up to 60 files. A video over 700 MB is skipped and the run says so.
- Without a plan, the pictures and clips are put on the scenes in sequence; a clip used by several scenes moves on through itself. Footage that is shorter than its scene loops from the point the team chose, not from the start of the file.
- Phone videos stored sideways (with a rotation flag) are turned upright.
- `python3 -m unittest discover -s tests` checks the scene logic (no ffmpeg needed).

## Sound
- Music beds (temple, calm, cinematic, upbeat) and effects (whoosh, bell, pop) are **made by the engine itself** (`tools/sounds.py`, numpy only): they are original, nothing is downloaded and there is no licence to worry about. The same name and length always give the same sound.
- `tools/mix.py` brings the voice to a steady loudness (about -15 LUFS), lays the music under it so it gets quieter while the voice speaks, puts soft effects on the scene changes, and keeps the peaks below -1.5 dBFS. Without music and effects the voice goes through untouched.
- A job can also bring its own track (a Drive share link, repeated to fit and faded). Only use music you own or may use; it is used for that video only and is not kept.
- `python3 tools/sounds.py --previews <folder>` writes every bed and effect as an mp3 (the dashboard's Sound page plays these).

## Pictures for a "From a headline" job
- Workflow `images.yml` ("Draw the pictures of a PAW job") installs ComfyUI (CPU) and a small Stable Diffusion 1.5 model (about 2 GB, cached after the first run), then `tools/images.py` draws only the pictures PAW says are waiting, one by one, and sends each back to PAW as a small JPEG. Nothing is kept here.
- It is free but slow: expect minutes per picture on the free server. The run stops after about three hours.
- The prompts come from PAW (written free from the script, or by Claude); the team approves, rejects or redraws every picture in the Labs.

## Notes
- This repository is public, so nothing private may be committed here. The workflows never write results into it.
- Free servers have no graphics card: only small models run (Qwen3-8B, Whisper, NLLB). The first run downloads the models (a few GB, cached after).
- AI drafts can invent facts and names: the team always checks the script before approving.
- Rights: only use videos and pictures you own or may reuse.
