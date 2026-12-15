import json
import subprocess
import urllib.request
from pathlib import Path

API_KEY = None
env_file = Path(r"d:\Story Plan\.env")
if env_file.exists():
    for line in env_file.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("ELEVENLABS_API_KEY="):
            val = line.split("=", 1)[1].strip().strip('"').strip("'")
            if val.startswith("sk_"):
                API_KEY = val
                break
if not API_KEY:
    raise RuntimeError("Missing valid ELEVENLABS_API_KEY in d:\\Story Plan\\.env")

OUT_DIR = Path(r"d:\Story Plan\customix\cx-ghost-data-ep1\work\assets\audio")
OUT_DIR.mkdir(parents=True, exist_ok=True)

NARRATOR_ID = "nPczCjzI2devNBz1zQrb"  # Deep mysterious narrator
OWNER_ID = "TX3LPaxmHKxFdv7VOQHJ"     # Liam (Golf / Company Owner)

VO_CLIPS = [
    ("vo_s1_narrator", NARRATOR_ID, "คุณเคยได้ยินเรื่องเล่าของบริษัทแห่งหนึ่งไหม... บริษัทที่ทุกคืนจะมีข้อมูลบางอย่างหายไป... ทั้งที่ไม่มีใครแตะต้องมันเลย"),
    ("vo_s2_owner", OWNER_ID, "แปลกจัง... เมื่อกี้ฝ่ายขายบอกว่ามีออเดอร์เข้ามา 50 รายการ แล้วทำไมฝ่ายคลังบอกว่ามีแค่ 35?"),
    ("vo_s3_owner", OWNER_ID, "ใครเป็นคนเบิกของออกไป?! ทำไมไม่มีใครรู้เรื่องเลย!"),
    ("vo_s4_narrator", NARRATOR_ID, "บางครั้ง... สิ่งที่น่ากลัวที่สุด ไม่ใช่สิ่งที่มองเห็น... แต่คือสิ่งที่คุณไม่เคยรู้ว่ามันกำลังเกิดขึ้น"),
    ("vo_s5_owner", OWNER_ID, "ฮัลโหล... อะไรนะ?! ข้อมูลลูกค้าหายไปหมดเลยเหรอ?!"),
    ("vo_s5_narrator_1", NARRATOR_ID, "และนั่น... เป็นเพียงจุดเริ่มต้นของฝันร้าย"),
    ("vo_s5_narrator_2", NARRATOR_ID, "แต่ถ้าผมบอกคุณว่า... มีบางสิ่งที่สามารถจัดการความวุ่นวายทั้งหมดนี้ได้ล่ะ?"),
]

SFX_CLIPS = [
    ("sfx_page_turn", "Old dusty leather book opening and dry paper pages turning with eerie cold wind", 3.5),
    ("sfx_clock_typing", "Mechanical wall clock ticking in quiet night office with fast keyboard typing and notification chime", 4.5),
    ("sfx_glitch", "Sharp digital glitch data corruption distortion sound effect", 1.5),
    ("sfx_footsteps_metal", "Slow footsteps walking in empty warehouse with eerie metallic clank echo", 3.5),
    ("sfx_boom_stinger", "Dramatic deep horror boom impact and sharp suspense stinger", 2.5),
    ("sfx_phone_ring", "Urgent office desk telephone ringing with rapid digital notification alerts", 3.0),
    ("sfx_book_slam", "Heavy ancient book slamming shut with deep sub-bass cinematic impact", 2.5),
]

BGM_CLIPS = [
    ("bgm_dark_drone", "Dark ambient horror drone, ominous low synth pad, eerie mysterious atmosphere, slow build, no percussion", 22.0),
    ("bgm_tense_pulse", "Suspenseful dark corporate mystery thriller music, tense pulsing bass, ticking undertone, cinematic", 22.0),
]


def probe_dur(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(res.stdout.strip())


def synth_vo(name: str, voice_id: str, text: str) -> float:
    raw = OUT_DIR / f"_raw_{name}.mp3"
    out = OUT_DIR / f"{name}.mp3"
    if out.exists():
        dur = probe_dur(out)
        print(f"{name} (cached): {dur:.3f}s")
        return dur
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    payload = json.dumps({
        "text": text,
        "model_id": "eleven_v3",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.78,
        },
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "xi-api-key": API_KEY,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        raw.write_bytes(resp.read())

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw),
            "-af", "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.05,areverse,loudnorm=I=-14:TP=-1.5:LRA=11",
            "-ar", "48000", "-ac", "2", "-b:a", "192k", str(out),
        ],
        check=True, capture_output=True,
    )
    raw.unlink(missing_ok=True)
    dur = probe_dur(out)
    print(f"{name}: {dur:.3f}s")
    return dur


def synth_sound(name: str, prompt: str, duration_seconds: float, target_lufs: int) -> float:
    raw = OUT_DIR / f"_raw_{name}.mp3"
    out = OUT_DIR / f"{name}.mp3"
    if out.exists():
        dur = probe_dur(out)
        print(f"{name} (cached): {dur:.3f}s")
        return dur
    url = "https://api.elevenlabs.io/v1/sound-generation"
    payload = json.dumps({
        "text": prompt,
        "duration_seconds": duration_seconds,
        "prompt_influence": 0.45,
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "xi-api-key": API_KEY,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        raw.write_bytes(resp.read())

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw),
            "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11",
            "-ar", "48000", "-ac", "2", "-b:a", "192k", str(out),
        ],
        check=True, capture_output=True,
    )
    raw.unlink(missing_ok=True)
    dur = probe_dur(out)
    print(f"{name}: {dur:.3f}s")
    return dur


def main():
    meta = {}
    for name, vid, text in VO_CLIPS:
        dur = synth_vo(name, vid, text)
        meta[name] = {"duration": round(dur, 3), "text": text, "kind": "vo"}
    for name, prompt, req_dur in SFX_CLIPS:
        dur = synth_sound(name, prompt, req_dur, -16)
        meta[name] = {"duration": round(dur, 3), "kind": "sfx"}
    for name, prompt, req_dur in BGM_CLIPS:
        dur = synth_sound(name, prompt, req_dur, -24)
        meta[name] = {"duration": round(dur, 3), "kind": "bgm"}
    (OUT_DIR / "vo_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Saved vo_meta.json")


if __name__ == "__main__":
    main()
