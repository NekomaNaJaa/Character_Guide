import json
import subprocess
import urllib.request
from pathlib import Path

API_KEY = None
for env_file in [Path(r"d:\Story Plan\customix-authority-ad\.env"), Path(r"d:\Story Plan\.env")]:
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("ELEVENLABS_API_KEY="):
                val = line.split("=", 1)[1].strip().strip('"').strip("'")
                if val.startswith("sk_"):
                    API_KEY = val
                    break
    if API_KEY:
        break
if not API_KEY:
    raise RuntimeError("Missing valid ELEVENLABS_API_KEY")

OUT_DIR = Path(r"d:\Story Plan\customix-house-metaphor\assets\audio")
OUT_DIR.mkdir(parents=True, exist_ok=True)

VOICES = {
    "george":   "TX3LPaxmHKxFdv7VOQHJ",
    "per":      "iP95p4xoKVk53GoZ742B",
    "narrator": "nPczCjzI2devNBz1zQrb",
}

CLIPS = [
    ("vo_01_george",   "george",   "สวัสดีครับ ผมจอร์จครับ! ผมใช้ AI สร้างบ้านหลังนี้เสร็จในไม่กี่วัน หน้าตาดูดี แถมคนก็แห่เข้ามาใช้งานเต็มไปหมด!"),
    ("vo_02_george",   "george",   "แต่พอผมก้มลงมาดูรากฐานที่ AI เจนให้ โค้ดข้างในมันพันกันยุ่งและไร้โครงสร้างสุดๆ"),
    ("vo_03_george",   "george",   "แค่ผมจะต่อเติมห้องเล็กๆ เพิ่มฟีเจอร์นิดเดียว บ้านทั้งหลังก็แทบถล่ม จะรื้อทำใหม่ คนข้างในก็รอไม่ได้แล้วเนี่ย!"),
    ("vo_03b_per_intro", "per",    "ใจเย็นจอร์จ ผมเปอร์ จาก Customix!"),
    ("vo_04_per",      "per",      "ไม่ต้องทุบบ้านทิ้ง แค่ให้ Customix ลงมาวางเสาเข็มให้ใหม่"),
    ("vo_05_narrator", "narrator", "เราจัดระเบียบโค้ดและฐานข้อมูลให้เป็นระบบ เสริมโครงสร้างให้แข็งแรง โดยระบบยังรันต่อได้แบบไม่ต้องหยุดแม้แต่วินาทีเดียว"),
    ("vo_06_per",      "per",      "AI ช่วยให้เริ่มได้ไว แต่ Customix ทำให้ระบบโตต่อได้ไกล โดยไม่พัง"),
    ("vo_07_narrator", "narrator", "ติดปัญหาโค้ด AI พันกัน ปรึกษา Customix วันนี้ ก่อนระบบจะรับไม่ไหว"),
]

SFX_SPECS = [
    ("sfx_boom_sparkle.mp3",  "Bright magical sparkle chime and clean UI pop", 1.0),
    ("sfx_whoosh.mp3",        "Deep smooth cinematic transition whoosh", 0.8),
    ("sfx_crack_alert.mp3",   "Urgent digital error alert buzzer with short structural crack", 1.0),
    ("sfx_brake_screech.mp3", "Cartoon shoe skid brake screech stop sound effect", 0.8),
    ("sfx_wrench.mp3",        "Crisp metallic wrench ratchet click and power up chime", 1.0),
    ("sfx_cta_chime.mp3",     "Warm modern uplifting logo reveal chime", 1.2),
]

BGM_SPECS = [
    ("bgm_act1.mp3", "Light upbeat modern tech marimba and soft synth background beat, clean instrumental loop", 16.0),
    ("bgm_act2.mp3", "Tense urgent minimal electronic pulse and subtle rhythmic bass, clean instrumental", 10.0),
    ("bgm_act3.mp3", "Inspiring confident uplifting corporate tech synth and light beat, clean instrumental", 22.0),
]


def get_duration(mp3_path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(mp3_path)],
        capture_output=True, text=True, check=True
    )
    return float(res.stdout.strip())


def post_elevenlabs(url: str, payload: dict, raw_path: Path):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"xi-api-key": API_KEY, "Content-Type": "application/json", "Accept": "audio/mpeg"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        raw_path.write_bytes(resp.read())


def normalize_audio(raw_path: Path, out_path: Path, target_i: str):
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_path),
        "-af", f"loudnorm=I={target_i}:TP=-1.5:LRA=11",
        "-ar", "44100", "-ac", "2", str(out_path)
    ], capture_output=True, check=True)
    raw_path.unlink(missing_ok=True)


def main():
    durations = {}
    for name, role, text in CLIPS:
        raw = OUT_DIR / f"_raw_{name}.mp3"
        out = OUT_DIR / f"{name}.mp3"
        post_elevenlabs(
            f"https://api.elevenlabs.io/v1/text-to-speech/{VOICES[role]}",
            {"text": text, "model_id": "eleven_v3"},
            raw,
        )
        normalize_audio(raw, out, "-14")
        dur = round(get_duration(out), 2)
        durations[name] = dur
        (OUT_DIR / f"{name}.json").write_text(
            json.dumps({"name": name, "role": role, "text": text, "duration": dur}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"VO {name}: {dur:.2f}s")

    for fname, prompt, sec in SFX_SPECS:
        raw = OUT_DIR / f"_raw_{fname}"
        out = OUT_DIR / fname
        post_elevenlabs(
            "https://api.elevenlabs.io/v1/sound-generation",
            {"text": prompt, "duration_seconds": sec, "prompt_influence": 0.45},
            raw,
        )
        normalize_audio(raw, out, "-16")
        print(f"SFX {fname}: {get_duration(out):.2f}s")

    for fname, prompt, sec in BGM_SPECS:
        raw = OUT_DIR / f"_raw_{fname}"
        out = OUT_DIR / fname
        post_elevenlabs(
            "https://api.elevenlabs.io/v1/sound-generation",
            {"text": prompt, "duration_seconds": sec, "prompt_influence": 0.35},
            raw,
        )
        normalize_audio(raw, out, "-24")
        print(f"BGM {fname}: {get_duration(out):.2f}s")

    print("DONE_ALL_AUDIO", json.dumps(durations))


if __name__ == "__main__":
    main()
