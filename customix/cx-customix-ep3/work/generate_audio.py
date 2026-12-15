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

OUT_DIR = Path(r"d:\Story Plan\cx-customix-ep3\work\episode3-hyperframes\assets\audio")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Confident, warm male CEO voice (Liam - TX3LPaxmHKxFdv7VOQHJ)
GOLF_VOICE_ID = "TX3LPaxmHKxFdv7VOQHJ"

CLIPS = [
    ("vo_s3", "Customix เรามี 2 บริการหลักครับ บริการแรกคือการสร้างระบบใหม่ครบวงจร ทั้งเว็บบริษัท ร้านค้าออนไลน์ แอปมือถือ รวมถึงระบบจัดการภายในองค์กรแบบ ERP ที่ใช้ Odoo จัดการตั้งแต่ขาด ลา มาสาย อนุมัติลา จัดการ Timesheet จัดการโครงการ ค่าใช้จ่าย และใบแจ้งหนี้ต่างๆ และถ้าธุรกิจต้องเชื่อมกับระบบอื่น ทั้ง Payment Gateway, e-KYC หรือระบบขนส่ง เรามีพาร์ตเนอร์มากมายที่พร้อมเชื่อมเข้าหากันได้ครบเลยครับ"),
    ("vo_s5", "มีระบบที่อยากทำ หรือมีโปรเจกต์ที่กำลังขาดคน เอามาคุยกับเราได้ครับ และถ้าอยากรู้ว่า Odoo ทำอะไรได้บ้าง รอฟังตอนต่อไปนะครับ"),
]


def probe_dur(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(res.stdout.strip())


def synth_vo(name: str, text: str) -> float:
    raw = OUT_DIR / f"_raw_{name}.mp3"
    out = OUT_DIR / f"{name}.mp3"
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{GOLF_VOICE_ID}"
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

    # Trim leading/trailing silence & normalize loudness to -14 LUFS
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


def main():
    meta = {}
    for name, text in CLIPS:
        dur = synth_vo(name, text)
        meta[name] = {"duration": round(dur, 3), "text": text}
    (OUT_DIR / "vo_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Saved vo_meta.json")


if __name__ == "__main__":
    main()
