import json
import subprocess
import urllib.request
from pathlib import Path

API_KEY = None
for env_file in [Path(r"d:\Story Plan\.env")]:
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("ELEVENLABS_API_KEY="):
                val = line.split("=", 1)[1].strip().strip('"').strip("'")
                if val.startswith("sk_"):
                    API_KEY = val
                    break
if not API_KEY:
    raise RuntimeError("Missing valid ELEVENLABS_API_KEY")

OUT_DIR = Path(r"d:\Story Plan\cx-wash-ep2\assets\audio")
OUT_DIR.mkdir(parents=True, exist_ok=True)

VOICES = {
    "art":   "TX3LPaxmHKxFdv7VOQHJ",  # Liam - Energetic, Social Media Creator male
    "tuk":   "cgSgspJ2msm6clMCkdW9",  # Jessica - Playful, Bright, Warm female
    "ghost": "pFZP5JQG7iQjIQuC4Bku",  # Lily - Velvety Actress female
}

CLIPS = [
    ("vo_s0_recap", "art",   "สวัสดีครับ ผมอาร์ทครับ! จากตอนที่แล้ว ผมออกไปซักผ้าตอนดึกแล้วเจอผีหลอก จนไม่กล้าซักผ้าหลายวัน ผ้าเหม็นเต็มห้อง... แล้วอยู่ๆ ก็มีคนมาเคาะประตู!"),
    ("vo_s1_art",   "art",   "ผะ... ผีป่ะเนี่ย?!"),
    ("vo_s1_tuk",   "tuk",   "ไม่ใช่ผี ตั๊กเอง ได้กลิ่นแรงมาก เลยแวะมาดู"),
    ("vo_s2_tuk",   "tuk",   "ตั๊กเป็น COO ของ CX ซักไว บริการรับส่งซักผ้าผ่าน LINE OA"),
    ("vo_s2_art",   "art",   "คือผมทำงานทั้งวัน ไม่ว่างซักตอนกลางวัน พอไปซักตอนดึกก็เจอผีหลอก!"),
    ("vo_s3_tuk1",  "tuk",   "ใช้ CX ซักไว สิ ไม่ต้องโหลดแอป แค่ทัก LINE OA มีไรเดอร์มารับผ้าถึงหน้าห้อง ซัก อบ พับ เสร็จก็ส่งคืนให้เลย"),
    ("vo_s3_art",   "art",   "อ้าว แค่แอดไลน์อย่างเดียวเลยเหรอ?"),
    ("vo_s3_tuk2",  "tuk",   "ใช่ แค่นั้นเลย"),
    ("vo_s4_art",   "art",   "สบายเลย คืนนี้นอนดูซีรีส์ยาวๆ ไม่ต้องหอบผ้าไปซักตอนดึกแล้ว"),
    ("vo_s5_ghost", "ghost", "[crying] [sobbing] ฮือ... ตั้งแต่มี CX ซักไว ไม่มีใครออกมาซักผ้าดึกเลย... ตกงานแล้วเนี่ย..."),
    ("vo_s5_tuk",   "tuk",   "ไม่อยากเสี่ยงเจอผีตอนดึก ทัก LINE OA ของ CX ซักไว ได้เลยนะ"),
]


def get_duration(mp3_path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(mp3_path)],
        capture_output=True, text=True, check=True,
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
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw),
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=5",
        "-ar", "44100", "-ac", "2", str(out),
    ], capture_output=True, check=True)
    raw.unlink(missing_ok=True)
    dur = get_duration(out)
    print(f"{name}: {dur:.2f}s ({role})")


if __name__ == "__main__":
    for name, role, text in CLIPS:
        synth_vo(name, role, text)
