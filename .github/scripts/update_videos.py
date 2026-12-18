import html
import json
import re
import sys
from pathlib import Path

CHANNEL = "UCzFjKxhvBba8RZOagQiLjIw"
START = "<!-- videos:start -->"
END = "<!-- videos:end -->"


def latest_videos(feed):
    if feed.get("channel_id") != CHANNEL:
        raise ValueError("Unexpected YouTube channel")

    videos = {}
    for item in feed["entries"]:
        if item.get("live_status") not in (None, "not_live"):
            continue
        if item.get("availability") not in (None, "public") or not item.get("duration"):
            continue
        video_id = item["id"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]{11}", video_id):
            raise ValueError("Invalid YouTube video ID")
        if item.get("url") != f"https://www.youtube.com/watch?v={video_id}":
            continue
        title = " ".join(item["title"].split())
        if not title:
            raise ValueError("Missing video title")
        videos[video_id] = title
        if len(videos) == 3:
            return videos
    raise ValueError("Fewer than three distinct public videos found")


def update(readme, videos):
    if readme.count(START) != 1 or readme.count(END) != 1 or readme.index(END) < readme.index(START):
        raise ValueError("Missing, repeated or misplaced video markers")
    before, _, remaining = readme.partition(START)
    _, _, after = remaining.partition(END)
    links = [
        f'  <a href="https://www.youtube.com/watch?v={video_id}">'
        f'<img src="https://i.ytimg.com/vi/{video_id}/mqdefault.jpg" '
        f'width="32%" alt="{html.escape(title)}"></a>'
        for video_id, title in videos.items()
    ]
    block = "\n".join([START, '<p align="center">', *links, "</p>", END])
    return before + block + after


if __name__ == "__main__":
    videos = latest_videos(json.load(sys.stdin))
    path = Path("README.md")
    original = path.read_text(encoding="utf-8")
    updated = update(original, videos)
    if updated != original:
        path.write_text(updated, encoding="utf-8")
        print("Updated videos:", ", ".join(videos))
    else:
        print("Videos are up to date.")
