import json
import os
import subprocess
import time
from pathlib import Path

import imageio_ffmpeg


API_KEY = os.environ.get("OPENAI_API_KEY")
if not API_KEY:
    raise SystemExit("OPENAI_API_KEY is not set.")

MODEL = "sora-2"
SIZE = "720x1280"
SECONDS = "12"
TOTAL_SECONDS = 45
VOICE_MODEL = "gpt-4o-mini-tts"
VOICE_NAME = "coral"
FONT_FILE = Path(r"C:\Windows\Fonts\arialbd.ttf")

THEME = {
    "name": "Consistency",
    "title": "Consistency Compounds",
    "voiceover": (
        "You do not change your life in one perfect day. "
        "You change it by keeping one promise to yourself today. "
        "One workout. One page. One hard conversation. One focused hour. "
        "Consistency looks small when you do it, but powerful when you repeat it. "
        "The wins do not arrive all at once. "
        "They stack. Quietly. Daily. Relentlessly. "
        "So stop waiting to feel ready. "
        "Start, even if the step is tiny. "
        "Protect the routine. Respect the process. "
        "Let discipline carry you when motivation gets quiet. "
        "Keep going. What feels ordinary today is building something uncommon."
    ),
    "scenes": [
        {
            "slug": "01_dawn",
            "caption": "ONE PROMISE",
            "prompt": (
                "Cinematic vertical motivational reel, portrait 9:16. "
                "Predawn blue hour in a quiet city apartment, athlete silences alarm, sits up immediately, ties shoes, and takes one deep breath by the window, "
                "slow push-in, realistic skin texture, subtle handheld energy, disciplined mood, no logos, no celebrity likenesses. "
                "Ambient synced audio: soft room tone, fabric movement, distant city hum. "
                "On-screen caption in bold minimal style: ONE PROMISE."
            ),
        },
        {
            "slug": "02_training",
            "caption": "STACK THE DAYS",
            "prompt": (
                "Cinematic vertical motivational reel, portrait 9:16. "
                "Early morning training montage in a nearly empty gym, jump rope, notebook notes, sweat, close-ups of focused eyes and hands, "
                "quick but clean pacing, rich contrast, realistic, determined mood, no logos. "
                "Ambient synced audio: rope hits, shoes on floor, controlled breathing. "
                "On-screen caption in bold minimal style: STACK THE DAYS."
            ),
        },
        {
            "slug": "03_routine",
            "caption": "SMALL COUNTS",
            "prompt": (
                "Cinematic vertical motivational reel, portrait 9:16. "
                "Macro shots of simple repeated actions: crossing off a calendar day, filling a water bottle, writing goals in a journal, lacing shoes again, "
                "golden morning light, shallow depth of field, symbolic but realistic, hopeful tone. "
                "Ambient synced audio: marker strokes, page turns, water pour, light footsteps. "
                "On-screen caption in bold minimal style: SMALL COUNTS."
            ),
        },
        {
            "slug": "04_arrival",
            "caption": "KEEP GOING",
            "prompt": (
                "Cinematic vertical motivational reel, portrait 9:16. "
                "Sunrise hilltop finish, person reaches the crest and keeps jogging past the viewpoint instead of stopping, wind moving jacket, powerful silhouette, "
                "smooth rising camera, triumphant but grounded, realistic, emotional payoff, no logos. "
                "Ambient synced audio: wind, footsteps slowing, distant birds. "
                "On-screen caption in bold minimal style: KEEP GOING."
            ),
        },
    ],
}

OUT_DIR = Path(__file__).resolve().parent / "output" / time.strftime("%Y%m%d-%H%M%S")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def run_json_curl(args: list[str]) -> dict:
    result = subprocess.run(args, check=True, capture_output=True, text=True)
    payload = json.loads(result.stdout)
    if "error" in payload:
        raise RuntimeError(payload["error"])
    return payload


def create_video(prompt: str) -> str:
    video = run_json_curl(
        [
            "curl.exe",
            "--ssl-no-revoke",
            "-sS",
            "https://api.openai.com/v1/videos",
            "-H",
            f"Authorization: Bearer {API_KEY}",
            "-F",
            f"model={MODEL}",
            "-F",
            f"prompt={prompt}",
            "-F",
            f"seconds={SECONDS}",
            "-F",
            f"size={SIZE}",
        ]
    )
    return video["id"]


def wait_for_video(video_id: str) -> dict:
    while True:
        video = run_json_curl(
            [
                "curl.exe",
                "--ssl-no-revoke",
                "-sS",
                f"https://api.openai.com/v1/videos/{video_id}",
                "-H",
                f"Authorization: Bearer {API_KEY}",
            ]
        )
        status = video.get("status")
        progress = video.get("progress")
        print(f"{video_id}: {status} {progress if progress is not None else ''}")
        if status == "completed":
            return video
        if status == "failed":
            raise RuntimeError(f"Video generation failed: {json.dumps(video, indent=2)}")
        time.sleep(20)


def download_video(video_id: str, path: Path) -> None:
    subprocess.run(
        [
            "curl.exe",
            "--ssl-no-revoke",
            "-L",
            "-sS",
            f"https://api.openai.com/v1/videos/{video_id}/content",
            "-H",
            f"Authorization: Bearer {API_KEY}",
            "-o",
            str(path),
        ],
        check=True,
    )


def create_voiceover(text: str, path: Path) -> None:
    body = json.dumps(
        {
            "model": VOICE_MODEL,
            "voice": VOICE_NAME,
            "input": text,
            "instructions": "Warm, uplifting, confident motivational narration with cinematic pacing and crisp emphasis.",
            "format": "mp3",
        }
    )
    subprocess.run(
        [
            "curl.exe",
            "--ssl-no-revoke",
            "-sS",
            "https://api.openai.com/v1/audio/speech",
            "-H",
            f"Authorization: Bearer {API_KEY}",
            "-H",
            "Content-Type: application/json",
            "-d",
            body,
            "-o",
            str(path),
        ],
        check=True,
    )


def stitch_videos(paths: list[Path]) -> Path:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    list_file = OUT_DIR / "clips.txt"
    list_file.write_text("".join(f"file '{path.as_posix()}'\n" for path in paths), encoding="utf-8")
    combined = OUT_DIR / "combined.mp4"
    subprocess.run(
        [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(list_file), "-c", "copy", str(combined)],
        check=True,
    )
    return combined


def escape_drawtext(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace(":", r"\:")
        .replace("'", r"\'")
        .replace(",", r"\,")
        .replace("[", r"\[")
        .replace("]", r"\]")
    )


def burn_captions(input_video: Path, captions: list[str]) -> Path:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    output_video = OUT_DIR / "captioned.mp4"
    filters = []
    for index, caption in enumerate(captions):
        start = index * 12
        end = min(start + 12, TOTAL_SECONDS)
        filters.append(
            "drawtext="
            f"fontfile='{FONT_FILE.as_posix()}':"
            f"text='{escape_drawtext(caption)}':"
            "fontcolor=white:fontsize=52:"
            "box=1:boxcolor=black@0.35:boxborderw=18:"
            "x=(w-text_w)/2:y=h-180:"
            f"enable='between(t,{start},{end})'"
        )
    subprocess.run(
        [ffmpeg, "-y", "-i", str(input_video), "-vf", ",".join(filters), "-t", str(TOTAL_SECONDS), str(output_video)],
        check=True,
    )
    return output_video


def add_voiceover(input_video: Path, voiceover_path: Path) -> Path:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    final_video = OUT_DIR / "motivational-reel-45s.mp4"
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(input_video),
            "-i",
            str(voiceover_path),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-af",
            "apad",
            "-t",
            str(TOTAL_SECONDS),
            str(final_video),
        ],
        check=True,
    )
    return final_video


def write_run_artifacts() -> tuple[Path, Path]:
    script_path = OUT_DIR / "script.txt"
    prompts_path = OUT_DIR / "prompts.json"
    script_text = (
        f"Title: {THEME['title']}\n"
        f"Theme: {THEME['name']}\n"
        "Voiceover:\n"
        f"{THEME['voiceover']}\n"
    )
    script_path.write_text(script_text, encoding="utf-8")
    prompts_path.write_text(json.dumps(THEME, indent=2), encoding="utf-8")
    return script_path, prompts_path


def write_metadata(video_ids: list[str], final_video: Path) -> Path:
    metadata = {
        "title": THEME["title"],
        "theme": THEME["name"],
        "model": MODEL,
        "video_settings": {
            "size": SIZE,
            "seconds_per_clip": int(SECONDS),
            "clip_count": len(THEME["scenes"]),
            "assembled_duration_seconds": len(THEME["scenes"]) * int(SECONDS),
            "final_duration_seconds": TOTAL_SECONDS,
            "format": "9:16 portrait",
        },
        "audio_settings": {
            "model": VOICE_MODEL,
            "voice": VOICE_NAME,
        },
        "video_ids": video_ids,
        "final_video": str(final_video),
        "final_script": THEME["voiceover"],
        "scene_prompts": THEME["scenes"],
    }
    metadata_path = OUT_DIR / "metadata.json"
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata_path


def main() -> None:
    write_run_artifacts()

    clip_paths: list[Path] = []
    video_ids: list[str] = []
    for scene in THEME["scenes"]:
        print(f"Creating {scene['slug']}...")
        video_id = create_video(scene["prompt"])
        video_ids.append(video_id)
        wait_for_video(video_id)
        clip_path = OUT_DIR / f"{scene['slug']}.mp4"
        download_video(video_id, clip_path)
        clip_paths.append(clip_path)

    voiceover_path = OUT_DIR / "voiceover.mp3"
    create_voiceover(THEME["voiceover"], voiceover_path)

    combined = stitch_videos(clip_paths)
    captioned = burn_captions(combined, [scene["caption"] for scene in THEME["scenes"]])
    final_video = add_voiceover(captioned, voiceover_path)
    metadata_path = write_metadata(video_ids, final_video)

    print(f"TITLE={THEME['title']}")
    print(f"THEME={THEME['name']}")
    print(f"FINAL={final_video}")
    print(f"METADATA={metadata_path}")


if __name__ == "__main__":
    main()
