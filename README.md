# amo-qwen: the engine for the AMO environment

This repository is the **engine** of the AMO environment in PAW Content Labs (the city-page story series). It runs on GitHub's free servers and is started from the PAW dashboard.
It holds **code only**. Scripts, pictures, voice-overs and finished videos are never stored here: each run fetches its job from PAW with a one-time token and sends the result to Google Drive.

## What it can do (three workflows)
| Workflow | Started by | What it does |
|---|---|---|
| **Make a video from a PAW job** (`video.yml`) | Labs → Video jobs → Run | Script or voice-over + a Drive folder of pictures -> a 9:16 video in the series format (hook, intro card, story, follow card, episode badge, captions or subtitles, logo, palette). Optional `.srt`. |
| **Draft a script** (`draft.yml`) | Labs → Video jobs → Write a first draft | Qwen3-8B (free, open source, runs on the server) writes English from the topic and the closest old scripts; NLLB translates it to Gujarati or Hindi; the environment's name fixes are applied. |
| **Cut clips from a PAW job** (`clip.yml`) | Labs → Video jobs → "Cut short clips…" | A long video or trailer -> several 9:16 clips cut on sentence boundaries, Qwen picks the best by number, subtitles burned in (optional `.srt`). |

## Setup (once)
1. Keep this repo's files as they are (`tools/` and `.github/workflows/`). Nothing needs to be installed or configured here, and no secrets are needed.
2. In the PAW dashboard: **Labs → Settings**, paste a fine-grained GitHub token limited to this repository with **Actions: read and write** and **Contents: read and write**, then press **Test connection**.
3. **Labs → Pages**: create the AMO environment, then each city page with `jatin-paw` / `amo-qwen` as its repository.
4. **Admin → Google Drive** must be connected (finished videos go to `PAW Content Labs / AMO / <page>`).
5. Start a first job from **Labs → Video jobs**.

The dashboard's **Labs → Setup guide** shows what is ready and how each type of environment works.

## Notes
- This repository is public, so nothing private may be committed here. The workflows never write results into it.
- Free servers have no graphics card: only small models run (Qwen3-8B, Whisper, NLLB). The first run downloads the models (a few GB, cached after).
- AI drafts can invent facts and names: the team always checks the script before approving.
- Rights: only use videos and pictures you own or may reuse.
