"""Animate a photo with an audio file using HeyGen Avatar 6 and download the MP4."""
import os
import sys

import requests

from heygen_avatar import photo_to_video


def main():
    if len(sys.argv) < 3:
        raise SystemExit("Usage: talking_photo.py PHOTO_URL AUDIO_URL [--turbo]")
    photo_url, audio_url = sys.argv[1], sys.argv[2]
    url = photo_to_video(photo_url, audio_url, turbo="--turbo" in sys.argv)
    os.makedirs("output", exist_ok=True)
    path = os.path.join("output", "avatar.mp4")
    with open(path, "wb") as f:
        f.write(requests.get(url, timeout=300).content)
    print(f"Saved {path} from {url}")


if __name__ == "__main__":
    main()
