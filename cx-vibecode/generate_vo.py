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

OUT_DIR = Path(r"d:\Story Plan\customix-urgent-rescue\assets\audio")

VOICES = {
    "george":   "TX3LPaxmHKxFdv7VOQHJ", # Liam (frantic young owner)
    "per":      "iP95p4xoKVk53GoZ742B", # Chris (bold confident engineer)
    "narrator": "nPczCjzI2devNBz1zQrb", # Brian (steady narrator)
}

CLIPS = [
    ("vo_01_george",   "george",   "เฮ้ยๆ AI สร้างร้านแป๊บเดียวเอง ทำไมลูกค้าเข้าพร้อมกันแล้วมันค้างงง! ออเดอร์หายหมดแล้ว!"),
    ("vo_02_per",      "per",      "หลบไป เดี๋ยวจัดการให้! ของแบบนี้มันไม่ได้แก้แค่หน้าเว็บ ต้องรื้อฐานรากด้วย Software Engineering!"),
    ("vo_03_narrator", "narrator", "ระบบกลับมาเสถียร ดูแลต่อได้ และรองรับลูกค้าได้อีกเป็นสิบเท่า โดยธุรกิจไม่ต้องหยุดเดิน"),
    ("vo_04_per",      "per",      "เราแยกทุกส่วนให้ชัด ตั้งแต่ไล่เช็ค ออกแบบ เขียนใหม่ เทสต์จนชัวร์ แล้วค่อยปล่อยขึ้นระบบจริง"),
    ("vo_05_narrator", "narrator", "อย่าปล่อยให้วันที่ขายดีที่สุด กลายเป็นวันที่คุณต้องมานั่งล่กเพราะระบบพัง"),
    ("vo_06_per",      "per",      "อยากโตแบบระบบไม่พัง ทักหา Customix ได้เลย"),
]


def get_duration(mp3_path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(mp3_path)],
        capture_output=True, text=True, check=True
    )
    return float(res.stdout.strip())


def synth_vo(name: str, role: str, text: str):
    raw = OUT_DIR / f"_raw_{name}.mp3"
    out = OUT_DIR / f"{name}.mp3"
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICES[role]}"
    payload = json.dumps({"text": text, "model_id": "eleven_v3"}).encode("utf-8")
    req = urllib.request.Request(
        url, data=payload,
        headers={"xi-api-key": API_KEY, "Content-Type": "application/json", "Accept": "audio/mpeg"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw.write_bytes(resp.read())
    # Normalize all VO clips to identical -14 LUFS loudness
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw),
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=5",
        "-ar", "44100", "-ac", "2", str(out)
    ], capture_output=True, check=True)
    raw.unlink(missing_ok=True)
    dur = get_duration(out)
    print(f"OK {name} ({role}): {dur:.2f}s")


if __name__ == "__main__":
    for name, role, text in CLIPS:
        synth_vo(name, role, text)
