# CX Animation & Character Guide (HyperFrames + GSAP + ElevenLabs)

คลังต้นแบบตัวละคร SVG, มาตรฐานการผลิตแอนิเมชันแนวตั้ง (`1080×1920`, `30fps`, ภาษาไทย) และ Skill สำเร็จรูป (`cx-animation`) สำหรับสร้างวิดีโอการ์ตูน & Motion Graphics ด้วย **HyperFrames + GSAP + ElevenLabs + FFmpeg**

---

## 1. การตั้งค่า `.env` และ ElevenLabs API Key (จำเป็นก่อนใช้งาน)

โปรเจกต์นี้ใช้ **ElevenLabs API** สำหรับสร้างเสียงพากย์ภาษาไทย (`eleven_v3`), เสียงเอฟเฟกต์ (`SFX`) และดนตรีประกอบ (`BGM`)

1. สมัครหรือเข้าสู่ระบบที่ [ElevenLabs](https://elevenlabs.io/)
2. ไปที่เมนู **API Keys** (มุมซ้ายล่างที่โปรไฟล์ → **API Keys** หรือหน้า Developers)
3. กด **Create API Key** แล้วคัดลอกคีย์ที่ขึ้นต้นด้วย `sk_`
4. สร้างไฟล์ชื่อ `.env` ไว้ที่โฟลเดอร์หลักของโปรเจกต์ (`./.env`) แล้ววางคีย์ลงไป:

```env
ELEVENLABS_API_KEY=sk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

> **คำเตือน**: ไฟล์ `.env` ถูกกำหนดให้อยู่ใน `.gitignore` แล้ว **ห้าม** commit หรือแชร์ API Key จริงขึ้น GitHub

---

## 2. วิธีใช้งานกับ AI (เรียกใช้ Skill แล้วบอกเนื้อเรื่องได้เลย)

ไฟล์มาตรฐานทั้งหมดถูกรวมไว้ใน:
- `.agents/skills/cx-animation/SKILL.md` (สำหรับให้ AI Agent โหลดเป็น Skill อัตโนมัติ)
- `SKILL.md` (ไฟล์อ้างอิงที่ root)

ครั้งต่อไปเมื่อต้องการสร้างตอนใหม่ สามารถเรียกใช้ Skill `/cx-animation` แล้วพิมพ์บอกแค่ **เนื้อเรื่อง / ไอเดีย / บทที่อยากได้** กับ AI ได้เลย โดยไม่ต้องกำหนดสเปกภาพ แสง สี ฟอนต์ มุมกล้อง ซับไตเติล หรือ Voice ID ใหม่ทุกครั้ง

---

## 3. โครงสร้างโฟลเดอร์

```text
.
├── .agents/skills/cx-animation/SKILL.md   # Skill มาตรฐานการผลิตแอนิเมชันครบวงจร
├── SKILL.md                               # สำเนา Skill ที่ root
├── README.md                              # คู่มือตั้งค่า .env และการใช้งาน
├── characters/                            # ตัวละคร Vector SVG (16 ตัว) + CHARACTER_GUIDE.md
├── customix/                              # โปรเจกต์ตัวอย่างแนว Tech / Corporate / Vibecode
└── CX Wash/                               # โปรเจกต์ตัวอย่างแนว Story / Dark / Horror Comedy
```

---

## 4. สิ่งที่ต้องติดตั้งในเครื่อง

- **Node.js** (สำหรับรัน `HyperFrames CLI`, `npm run check`, `npm run render`)
- **Python 3** (สำหรับรันสคริปต์สร้างเสียง `generate_audio.py` / `generate_vo.py`)
- **FFmpeg & ffprobe** (สำหรับ Trim ความเงียบ, Loudnorm `-14 LUFS`, และวัดความยาวไฟล์เสียง)
