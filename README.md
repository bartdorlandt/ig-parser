# ig-parser

Skill to parse Instagram reels (and YouTube/TikTok/web links): downloads the video with `yt-dlp`, transcribes it with `faster-whisper`, then summarises and rates the content for the AI Journey project.

Requires only `uv`; dependencies are declared inline in `skills/ig-parser/parse_reel.py`. No ffmpeg needed.
