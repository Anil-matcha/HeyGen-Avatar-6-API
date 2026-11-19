"""Minimal HeyGen Avatar 6 client for the Muapi API (photo, reference video, public avatar)."""
import os
import time

import requests

BASE = "https://api.muapi.ai/api/v1"


def _headers():
    key = os.environ.get("MUAPI_API_KEY")
    if not key:
        raise SystemExit("Set MUAPI_API_KEY first")
    return {"x-api-key": key, "Content-Type": "application/json"}


def _endpoint(turbo):
    return "heygen-avatar-6-turbo" if turbo else "heygen-avatar-6"


def _submit_and_wait(endpoint, body, poll_seconds=3, timeout=1200):
    resp = requests.post(f"{BASE}/{endpoint}", json=body, headers=_headers(), timeout=60)
    resp.raise_for_status()
    request_id = resp.json()["request_id"]
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = requests.get(f"{BASE}/predictions/{request_id}/result", headers=_headers(), timeout=60)
        r.raise_for_status()
        data = r.json()
        if data.get("status") == "completed":
            return data["outputs"][0]
        if data.get("status") == "failed":
            raise RuntimeError(f"Request {request_id} failed: {data.get('error') or data}")
        time.sleep(poll_seconds)
    raise TimeoutError(f"Request {request_id} did not finish in {timeout}s; check it before resubmitting")


def photo_to_video(photo_url, audio_url, turbo=False, resolution="1080p", prompt=None):
    """Animate one photo with 2-60s speech audio. Returns the MP4 URL."""
    body = {"images_list": [photo_url], "audio_url": audio_url, "resolution": resolution}
    if prompt:
        body["prompt"] = prompt
    return _submit_and_wait(_endpoint(turbo), body)


def reference_video_to_video(video_url, audio_url, photo_url=None, turbo=False, resolution="1080p", prompt=None):
    """Drive an animated/illustrated character from a reference video plus audio."""
    body = {"video_url": video_url, "audio_url": audio_url, "resolution": resolution}
    if photo_url:
        body["images_list"] = [photo_url]
    if prompt:
        body["prompt"] = prompt
    return _submit_and_wait(_endpoint(turbo), body)


def public_avatar_video(avatar, text=None, audio_url=None, voice="Warm Pro Narrator",
                        aspect_ratio="16:9", turbo=False, resolution="1080p", prompt=None):
    """Use a HeyGen public avatar with either text (billed on an estimated length) or audio."""
    if bool(text) == bool(audio_url):
        raise ValueError("send exactly one of text or audio_url")
    body = {"avatar": avatar, "aspect_ratio": aspect_ratio, "resolution": resolution}
    if text:
        body.update({"text": text, "voice": voice})
    else:
        body["audio_url"] = audio_url
    if prompt:
        body["prompt"] = prompt
    return _submit_and_wait(_endpoint(turbo), body)


if __name__ == "__main__":
    print(public_avatar_video("Abigail Office Front", text="Welcome to our product tour.", turbo=True))
