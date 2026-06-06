import json
import os
import subprocess
import time
from pathlib import Path

import imageio_ffmpeg
from django.conf import settings


def _run_json_curl(args):
    result = subprocess.run(args, check=True, capture_output=True, text=True)
    payload = json.loads(result.stdout)
    if "error" in payload:
        raise RuntimeError(payload["error"])
    return payload


def generate_video_artifact(job):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set.")

    run_dir = Path(settings.MEDIA_ROOT) / "runs" / f"job-{job.id}"
    run_dir.mkdir(parents=True, exist_ok=True)
    prompt = job.prompt or (
        "Create a cinematic vertical 9:16 motivational video with clean on-screen text, "
        f"theme: {job.theme}, title: {job.title}. No logos or celebrity likeness."
    )

    video = _run_json_curl(
        [
            "curl.exe" if os.name == "nt" else "curl",
            "--ssl-no-revoke",
            "-sS",
            "https://api.openai.com/v1/videos",
            "-H",
            f"Authorization: Bearer {api_key}",
            "-F",
            "model=sora-2",
            "-F",
            f"prompt={prompt}",
            "-F",
            "seconds=12",
            "-F",
            "size=720x1280",
        ]
    )
    video_id = video["id"]

    while True:
        status_payload = _run_json_curl(
            [
                "curl.exe" if os.name == "nt" else "curl",
                "--ssl-no-revoke",
                "-sS",
                f"https://api.openai.com/v1/videos/{video_id}",
                "-H",
                f"Authorization: Bearer {api_key}",
            ]
        )
        if status_payload.get("status") == "completed":
            break
        if status_payload.get("status") == "failed":
            raise RuntimeError(json.dumps(status_payload))
        time.sleep(20)

    raw_path = run_dir / "raw.mp4"
    subprocess.run(
        [
            "curl.exe" if os.name == "nt" else "curl",
            "--ssl-no-revoke",
            "-L",
            "-sS",
            f"https://api.openai.com/v1/videos/{video_id}/content",
            "-H",
            f"Authorization: Bearer {api_key}",
            "-o",
            str(raw_path),
        ],
        check=True,
    )

    final_path = run_dir / "final.mp4"
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ffmpeg, "-y", "-i", str(raw_path), "-c", "copy", str(final_path)], check=True)
    return final_path, {"openai_video_id": video_id, "prompt": prompt}
