#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["yt-dlp", "faster-whisper", "av<16"]
# ///
"""Download a video link (Instagram reel, YouTube, TikTok, ...) and print JSON
with metadata, caption and a Whisper transcript. No ffmpeg needed."""
import argparse
import json
import sys
import tempfile
from pathlib import Path

import yt_dlp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--model", default="small", help="whisper model: tiny/base/small/medium")
    ap.add_argument("--cookies-from-browser", help="e.g. chrome, safari, firefox (for login-walled posts)")
    ap.add_argument("--keep", help="directory to keep the downloaded video in")
    args = ap.parse_args()

    out = Path(args.keep) if args.keep else Path(tempfile.mkdtemp(prefix="reel-"))
    out.mkdir(parents=True, exist_ok=True)
    opts = {"outtmpl": str(out / "%(id)s.%(ext)s"), "quiet": True, "no_warnings": True, "noprogress": True}
    if args.cookies_from_browser:
        opts["cookiesfrombrowser"] = (args.cookies_from_browser,)

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(args.url, download=True)
            video = ydl.prepare_filename(info)
    except Exception as e:
        print(json.dumps({"url": args.url, "error": f"download failed: {e}"}))
        sys.exit(1)

    result = {
        "url": args.url,
        "uploader": info.get("uploader") or info.get("channel"),
        "title": info.get("title"),
        "caption": info.get("description"),
        "duration": info.get("duration"),
        "upload_date": info.get("upload_date"),
        "video_path": video if args.keep else None,
    }

    try:
        from faster_whisper import WhisperModel

        model = WhisperModel(args.model, compute_type="int8")
        segs, tinfo = model.transcribe(video)
        result["language"] = tinfo.language
        result["transcript"] = " ".join(s.text.strip() for s in segs)
    except Exception as e:
        result["transcript"] = None
        result["transcript_error"] = str(e)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
