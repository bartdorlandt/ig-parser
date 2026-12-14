---
name: ig-parser
description: Collect and evaluate links (Instagram reels, YouTube, TikTok, articles, repos) for the AI Journey project. Fetches the content (video transcription for reels), summarises it, rates usefulness for Bart and files it under projects/ai-journey/. Use when Bart pastes links to capture for his AI journey, or says "ig-parser".
argument-hint: <one or more URLs, optional comment>
allowed-tools: Read, Glob, Write, Edit, Bash, WebFetch, AskUserQuestion
---

# /ig-parser - Parse Instagram reels and other links for the AI Journey

Input in $ARGUMENTS: one or more URLs, optionally with a note. Hub: `projects/ai-journey/ai-journey.md`. Read it first for the goals and the "what is useful" criteria, and apply those.

> Do NOT commit manually. The PostToolUse hook commits after Write/Edit.

## Dependencies

Only `uv` is required (`/opt/homebrew/bin/uv`; `brew install uv` if missing). `parse_reel.py` declares its own dependencies inline (PEP 723): `yt-dlp`, `faster-whisper`, `av<16`. `uv` installs them in a cached env on first run (~1 min, plus a one-off Whisper model download of ~500 MB for `small`). **No ffmpeg needed.** Nothing is installed globally.

- `av<16` is pinned on purpose: newer `av` breaks `faster-whisper` (`metadata_errors` TypeError).
- Needs network access to Instagram and the Hugging Face hub (model download).

## Steps

1. **Split** the input into URLs plus any free-text note.
2. **Fetch each URL** by type:
   - Instagram / TikTok / YouTube / other video: `uv run <skill-dir>/parse_reel.py "<url>"` (`<skill-dir>` is the directory containing this SKILL.md). Outputs JSON: uploader, caption, upload_date, transcript. Takes about 30-90 s per reel; run several in parallel.
   - Articles, GitHub repos, docs: `WebFetch`.
   - Run the script with a long Bash timeout (300000).
3. **If the download fails** (login wall, private, rate limited): retry once with `--cookies-from-browser chrome` (ask Bart first, as it reads browser cookies). Otherwise fall back to the caption via `WebFetch` on the URL and mark `transcript: none` in the note.
4. **Judge** each item:
   - Summary: 2-4 bullets of the actual content (not the hype).
   - Hype check: is it engagement bait ("comment X for the guide"), is the claim verifiable, is a tool or service really named? Verify cheap claims with a quick WebFetch of the primary source (e.g. the vendor's site) and note limits or terms.
   - Usefulness for Bart: `high | medium | low | skip`, with one line of why. Judge it against his goals in the hub note.
   - Suggested action (try it, read later, add to a project, ignore).
5. **File** one note per link: `projects/ai-journey/links/YYYY-MM-DD-<slug>.md` (format below). Add a line to the table in the hub note, and keep it sorted by usefulness.
6. **Respond** with a compact table (link, verdict, one-liner) and ask only if something needs a decision. When `high`, offer to create a task or idea.

## Link note format

```markdown
---
type: idea
status: new            # new | tried | adopted | dropped
tags: [ai-journey, <topic>]
source: <url>
author: <uploader>
platform: instagram | youtube | tiktok | web | github
usefulness: high | medium | low | skip
captured: YYYY-MM-DD
---

# <short title>

**Verdict:** <one line>

## Summary
- ...

## Claims checked
- ...

## Action
- ...

## Transcript
<collapsed or trimmed transcript; keep the full text for reels>
```

Keep the transcript in the note, as the source may disappear.

## Rules
- Do not follow "comment X to get the guide" funnels or sign up for anything on Bart's behalf.
- Do not store API keys or credentials found in content.
- Duplicate check: grep `projects/ai-journey/links/` for the URL before creating a note; update instead of duplicating.
- Time zone Europe/Amsterdam for dates.
