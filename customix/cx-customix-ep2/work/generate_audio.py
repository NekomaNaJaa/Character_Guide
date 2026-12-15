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
    raise RuntimeError("Missing valid ELEVENLABS_API_KEY in D:\\Story Plan\\.env")

OUT_DIR = Path(r"d:\Story Plan\cx-customix-ep2\work\episode2-hyperframes\assets\audio")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Confident, warm male CEO voice (Liam - TX3LPaxmHKxFdv7VOQHJ)
GOLF_VOICE_ID = "TX3LPaxmHKxFdv7VOQHJ"

CLIPS = [
    ("vo_s1", "ภาพร่างใบเดิมจากตอนที่แล้วครับ ผมกอล์ฟ CEO จาก Customix ลองกดปุ่มสั่งซื้อตรงนี้ดู พอลูกค้ากด ร้านต้องเห็นเลยว่าเขาสั่งอะไร กี่ชิ้น จะได้รู้ว่าต้องแพ็กอะไรบ้าง"),
    ("vo_s2", "ก่อนทำหน้านี้ PM ดูว่าแต่ละงานต้องเสร็จเมื่อไหร่ BA คุยกับร้านว่าเปิดออเดอร์มาแล้วต้องเห็นอะไร ส่วน SA วางว่าข้อมูลจากหน้าเว็บจะไปถึงหลังร้านยังไงครับ"),
    ("vo_s3", "ตั๊กเป็น COO ดูภาพรวมของทีม อาร์มเป็น CTO ดูเรื่องเทคโนโลยีกับระบบ แล้วก็มีแชมป์เป็น HOE ดูทีมวิศวกรรมครับ"),
    ("vo_s4", "หน้าที่ลูกค้าใช้กดสั่งเป็นงาน Frontend ของเพชรครับ พอกดแล้ว อาร์ทกับช็อปเปอร์ทำ Backend ให้ร้านเปิดออเดอร์ขึ้นมาดูได้ ส่วนอิศร์กับโอเว่นอยู่ทีม QA เขาลองสั่งดูว่าของกับจำนวนขึ้นถูกไหม แล้วจอร์จดู DevOps ช่วยเตรียมระบบให้พร้อมเปิดใช้ครับ"),
    ("vo_s5", "เว็บพร้อมขายแล้วครับ แต่พอขายจริง หลายร้านไม่ได้มีออเดอร์แค่ทางเว็บทางเดียว ทีนี้ถ้าออเดอร์เข้าทั้งจากเว็บกับแชตล่ะครับ เจ้าของร้านต้องเปิดทีละจอถึงจะรู้ว่าวันนี้ต้องแพ็กอะไร ถ้าร้านนี้มาหาเรา เราจะเริ่มแก้ตรงไหนดี?"),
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
