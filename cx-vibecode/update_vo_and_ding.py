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
    "george": "TX3LPaxmHKxFdv7VOQHJ", # Liam
    "per":    "iP95p4xoKVk53GoZ742B", # Chris
}

CLIPS = [
    ("vo_01_george", "george", "เห้ยๆ ทำไมลูกค้าสั่งของมาพร้อมกันเยอะๆ แล้วระบบมันค้าง ออเดอร์หายหมดแล้วเนี่ย"),
    ("vo_02_per",    "per",    "หลบไป เดี๋ยวจัดการให้! ไม่ใช่แค่หน้าเว็บใช้งานได้แล้วจะดี รากฐานของมันต้องดีด้วย"),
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
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw),
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=5",
        "-ar", "44100", "-ac", "2", str(out)
    ], capture_output=True, check=True)
    raw.unlink(missing_ok=True)
    dur = get_duration(out)
    print(f"OK {name}: {dur:.2f}s")


def make_ding():
    # Crisp bright bell "Ding!" for steps 1-5
    out = OUT_DIR / "sfx_ding.mp3"
    subprocess.run([
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "aevalsrc='(0.65*sin(2*PI*1318.5*t)+0.35*sin(2*PI*2637.0*t))*exp(-7.5*t)':d=0.45:s=44100",
        "-af", "loudnorm=I=-10:TP=-1.5",
        "-ar", "44100", "-ac", "2", str(out)
    ], capture_output=True, check=True)
    print("OK sfx_ding.mp3")


if __name__ == "__main__":
    for name, role, text in CLIPS:
        synth_vo(name, role, text)
    make_ding()
