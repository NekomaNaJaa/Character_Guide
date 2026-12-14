---
name: cx-animation
description: >-
  Complete production standard for 1080x1920 vertical 2D cartoon & motion-graphics
  animations in HyperFrames + GSAP (Customix & CX Wash style). Covers visual themes,
  lighting, color palettes, character SVGs & pivots, lip-sync, camera zoom-in/zoom-out/shake,
  velocity-matched scene transitions, Thai subtitles, ElevenLabs + FFmpeg audio mixing,
  and pre-render QA checks.
---

# CX Animation Production Standard (HyperFrames + GSAP)

คู่มือมาตรฐานการผลิตวิดีโอแอนิเมชันแนวตั้ง (`1080x1920`, `30fps`, `lang="th"`) ด้วย **HyperFrames + GSAP 3.15 + SVG + ElevenLabs + FFmpeg** ที่รวบรวมจากโปรเจกต์ `characters/`, `customix/` และ `CX Wash/` เพื่อให้ครั้งต่อไปผู้ใช้สามารถ **เรียกใช้ Skill แล้วบอกแค่เนื้อเรื่องที่ต้องการได้เลย** โดย AI จะเลือกภาพ แสง สี ตัวละคร มุมกล้อง เสียงพากย์ SFX BGM ซับไตเติล และเรนเดอร์ `.mp4` ให้อัตโนมัติตามมาตรฐานเดียวกันทั้งหมด

---

## 0. โหมดอัตโนมัติเมื่อผู้ใช้บอกแค่เนื้อเรื่อง (Autopilot Story-to-Video Rules)

เมื่อผู้ใช้ส่งแค่ **เนื้อเรื่อง / ไอเดีย / บทคร่าวๆ** โดยไม่ได้ระบุรายละเอียดเทคนิค ให้ AI ตัดสินใจอัตโนมัติตามค่าเริ่มต้นนี้ทันที (ไม่ต้องถามย้ำเรื่องฟอร์แมต):

1. **สเปกพื้นฐาน**: แนวตั้ง `1080×1920`, `30fps`, ภาษาไทย (`lang="th"`), ฟอนต์ `LeelawadeeCustom` (`leelawad.ttf` / `leelawdb.ttf`)
2. **โครงสร้างการเล่าเรื่อง (5–6 ฉาก, 45–85 วินาที)**:
   - **Scene 1 (Hook / Problem)**: เปิดด้วยปัญหาหรือเหตุการณ์ชวนติดตาม (8–12 วินาที)
   - **Scene 2 (Escalation / Investigation)**: ขยายปมปัญหา หรือความวุ่นวาย (10–15 วินาที)
   - **Scene 3 (Solution / Reveal)**: เปิดตัวทางออก / ระบบ / บริการ พร้อม UI หรือภาพประกอบชัดเจน (12–25 วินาที)
   - **Scene 4 (Proof / Detail)**: ตัวอย่างการใช้งานจริง / ทีมงาน / ผลลัพธ์ (7–18 วินาที)
   - **Scene 5 (Outro / CTA)**: สรุปจบ + มุกตลก/Teaser + โลโก้ + CTA Pill (8–13 วินาที)
3. **การเลือก Theme & Subtitle อัตโนมัติ**:
   - เรื่องแนว **Tech / SaaS / ERP / Corporate** → ใช้ **Theme A (Corporate / Tech Studio)** + **Subtitle Style A (Pill Box + Progress Bar)**
   - เรื่องแนว **ออฟฟิศ / บ้าน / อธิบายเปรียบเทียบ / สบายๆ** → ใช้ **Theme B (Warm Cartoon / Office / House)** + **Subtitle Style B (Outlined Text)**
   - เรื่องแนว **ผี / สยองขวัญ / กลางคืน / ซอยเปลี่ยว / ปัญหาลึกลับ** → ใช้ **Theme C (Dark / Night / Horror / Alley)** + **Subtitle Style B (Outlined Text)**
4. **การแคสต์ตัวละครและเสียงอัตโนมัติ**: ดึง SVG จาก `d:\Story Plan\characters\` และจับคู่กับ ElevenLabs Voice ID ตามตารางในหัวข้อ 3 และ 7
5. **ลำดับการผลิตอัตโนมัติ**: เขียนสคริปต์สร้างเสียง (`generate_audio.py`) → วัดความยาวจริง (`vo_meta.json`) → สร้าง `compositions/scene-*.html` + `captions.html` → ประกอบ `index.html` → รัน `npm run check` → ตรวจภาพด้วย `npx hyperframes snapshot` → เรนเดอร์เป็น `outputs/<project-name>.mp4`

---

## 1. โครงสร้างโปรเจกต์และไฟล์มาตรฐาน (Project Structure & Contract)

ทุกโปรเจกต์ใหม่ต้องแยกโฟลเดอร์เป็น **`outputs/`** (สำหรับเก็บไฟล์ `.mp4` ที่เรนเดอร์เสร็จแล้ว) และ **`work/`** (สำหรับเก็บไฟล์ HyperFrames, สคริปต์สร้างเสียง, assets และ compositions ทั้งหมด) ดังนี้:

```text
<project-name>/
├── outputs/                        # ไฟล์วิดีโอ .mp4 ที่เรนเดอร์เสร็จสมบูรณ์
│   └── <project-name>.mp4
└── work/                           # พื้นที่ทำงานทั้งหมด (HyperFrames project & build scripts)
    ├── generate_audio.py           # สคริปต์สร้าง VO / SFX / BGM (ElevenLabs + FFmpeg)
    ├── index.html                  # Master timeline (รวม scenes, captions, BGM, VO, SFX, seam transitions)
    ├── hyperframes.json            # Config ของ HyperFrames CLI
    ├── package.json                # npm run check / dev / render
    ├── assets/
    │   ├── fonts/
    │   │   ├── leelawad.ttf        # Leelawadee Regular (400)
    │   │   └── leelawdb.ttf        # Leelawadee Bold (700)
    │   ├── audio/
    │   │   ├── vo_*.mp3            # เสียงพากย์แยกตามฉาก/ตัวละคร (-14 LUFS)
    │   │   ├── vo_meta.json        # เก็บ duration ที่วัดจริงจาก ffprobe
    │   │   ├── bgm_*.mp3           # ดนตรีประกอบแยกตามช่วงอารมณ์
    │   │   └── sfx_*.mp3           # เสียงเอฟเฟกต์
    │   └── customix-logo.png       # โลโก้สำหรับ Outro/Endcard
    └── compositions/
        ├── scene-1.html ... scene-N.html
        └── captions.html           # Overlay ซับไตเติลภาษาไทย
```

> **หมายเหตุ**: ในบางโปรเจกต์ที่มีสคริปต์ Python ช่วยแพตช์หลายไฟล์ (เช่น `customix/cx-customix-ep1..3`) อาจวางโปรเจกต์ HyperFrames ไว้ใน `work/episodeN-hyperframes/` และวางสคริปต์ `.py` / `storyboard.txt` ไว้ที่ `work/` โดยตรงได้ แต่ไม่ว่าจะแบบไหน **ต้องแยก `outputs/` ออกจาก `work/` เสมอ** เพื่อให้ไฟล์ส่งมอบไม่ปะปนกับไฟล์ทำงานและแคช `.hyperframes/`

### กฎบังคับของ HyperFrames (ห้ามฝ่าฝืน)
1. **Canvas & FPS**: `data-width="1080"`, `data-height="1920"`, `data-fps="30"`, `data-layout-allow-overlap="true"` บน `#root` ใน `index.html`
2. **ห้ามมีพื้นหลังโปร่งใสที่ `#root`**: ตั้ง `background` ของ `html, body, #root` ให้เป็นสีเข้มทึบ (เช่น `#0f172a`, `#18202c`, `#0b1628`) เพื่อป้องกัน **White Flash** ตอนเปลี่ยนฉาก
3. **Timeline Registration**: ทุกไฟล์ composition ต้องสร้าง paused timeline และลงทะเบียนบน `window.__timelines`:
   ```js
   window.__timelines = window.__timelines || {};
   const tl = gsap.timeline({ paused: true });
   // ... animations ...
   window.__timelines["<composition-id>"] = tl;
   tl.seek(0);
   ```
4. **Deterministic Only**: ห้ามใช้ `Math.random()`, `Date.now()`, `requestAnimationFrame`, หรือ network fetch ระหว่างเล่นแอนิเมชัน เพื่อให้ render ทุกเฟรมซ้ำได้ 100%
5. **Timed Elements & Layout Ignore**:
   - องค์ประกอบที่มีเวลาแสดงผลต้องใส่ `class="clip"` และ `data-start` + `data-duration`
   - ใส่ `data-layout-ignore="true"` บน `#captions` และ `<text>` ที่อยู่ใน SVG prop เพื่อไม่ให้ layout linter แจ้งเตือนผิดพลาด
6. **Overflow Visible สำหรับตัวละคร**: `<svg class="char-img" style="overflow:visible;">` และ `.char-slot { overflow: visible; }` เพื่อไม่ให้แขนที่ยกสูงหรือพร็อพที่ถืออยู่ถูกตัดขอบ `viewBox`

---

## 2. การจัดวางพื้นที่หน้าจอ (1080×1920 Safe Zones & Layout)

แบ่งพื้นที่แนวตั้ง `1080×1920` ออกเป็น 4 โซนชัดเจนเพื่อไม่ให้ซับไตเติลทับหน้าตัวละครหรือ UI:

| โซน (Y-Axis) | ตำแหน่ง `top` | หน้าที่และการจัดวาง |
| :--- | :--- | :--- |
| **Header / Title Pill / EP Badge** | `110px – 260px` | ป้ายชื่อตอน, Title Pill แคปซูล, Kicker |
| **Screen / UI / Props Zone** | `260px – 760px` | จอทีวี, มือถือ LINE OA, การ์ดข้อมูล, บ้าน/ฉากหลัก |
| **Character Stage** | `720px – 1480px` | พื้นที่ยืน/เดินของตัวละคร (เส้นพื้นอยู่ที่ `y: 1210px – 1570px`) |
| **Subtitle Safe Zone** | `1515px – 1540px` | ซับไตเติล (`z-index: 50`) — **ห้ามวางหน้าตัวละครหรือข้อความสำคัญต่ำกว่า `y: 1480px`** |

- **Bottom Scrim (แนะนำสำหรับฉากพื้นหลังสว่าง/รายละเอียดเยอะ)**:
  วาง `.bottom-scrim` (`height: 430px`, `z-index: 40`, `linear-gradient(180deg, rgba(11, 21, 40, 0) 0%, rgba(11, 21, 40, 0.72) 100%)`) ไว้ใต้ `#captions` เพื่อให้อ่านซับไตเติลชัดทุกฉาก

---

## 3. ตัวละคร สัดส่วน ลายเส้น และการขยับ (Characters, Linework & Rigging)

ใช้ไฟล์ SVG จาก `d:\Story Plan\characters\` เป็นต้นแบบเสมอ (ดูรายละเอียดโค้ดสีใน `characters/CHARACTER_GUIDE.md` และตัวอย่างเทียบสัดส่วนใน `characters/characters-preview.html`):

### 3.1 รายชื่อตัวละครและสัดส่วนมาตรฐาน (Character Cast & Scale)

| ไฟล์ SVG | ชื่อตัวละคร | ลักษณะเด่น / บทบาท | Scale |
| :--- | :--- | :--- | :--- |
| `golf.svg` | **กอล์ฟ (Golf)** | CEO ของ Customix, ผู้ชายใส่สูท/มาดผู้นำ | `1.0` |
| `art.svg` | **อาร์ท (Art)** | พนักงานบริษัท เสื้อดำ กางเกงลายช้าง | `1.0` |
| `tuk.svg` | **ตั๊ก (Tuk)** | COO, ผู้หญิงผมยาวสีน้ำตาล เสื้อคลุมม่วงอ่อน | `0.94` |
| `arm.svg` | **อาร์ม (Arm)** | CTO, ตัวใหญ่กลม ใส่แว่น ผมแสกกลาง เสื้อขาว | `1.0` |
| `champ.svg` | **แชมป์ (Champ)** | HOE, ผมหยิกแสกกลาง เสื้อสีอิฐ กางเกงกากี | `1.0` |
| `george.svg` | **จอร์จ (George)** | DevOps / Vibe Coder, ผมยาวรากไทร ใส่แว่นกลม เสื้อขาว | `1.0` |
| `per.svg` | **เปอร์ (Per)** | ผู้เชี่ยวชาญ Customix, ผมรากไทร เสื้อดำ กระเป๋าโพนี่ | `1.0` |
| `donut.svg` | **โดนัท (Donut)** | ผู้ชายเงียบๆ ผิวเข้มนิดๆ เสื้อดำ กางเกงยีนส์ | `1.0` |
| `pat.svg` | **พัฒ (Pat)** | หุ่นอวบ ใส่แว่นกลม แจ็คเกตดำเปิดซิป | `1.0` |
| `owen.svg` | **โอเว่น (Owen)** | ทีม QA, ผมสั้นเซ็ต เสื้อขาว กางเกงเทาเข้ม | `1.0` |
| `petch.svg` | **เพชร (Petch)** | ทีม Frontend, ผมหยิกฟู เสื้อเหลืองมัสตาร์ด | `1.0` |
| `is.svg` | **อิศร์ (Is)** | ทีม QA, ใส่แว่นคานคู่ ชุดไทยราชปะแตน+โจงกระเบน | `0.96` |
| `little.svg` | **เติ้ล (Little)** | ผู้หญิงผมสั้นปะบ่า เสื้อยืดฟ้า กระเป๋าสะพายดำ | `0.94` |
| `top.svg` | **ท็อป (Top)** | ตัวเล็ก ใส่แว่นกลม ผมแสก 70:30 เสื้อขาว กางเกงครีม | `0.92` |
| `japan.svg` | **เจแปน (Japan)** | น้องสาวอาร์ท ตัวเล็ก ผมแกละ เสื้อชมพูสดใส | `0.86` |
| `ghost.svg` | **ผี (Ghost)** | ผีชุดขาวผมดำยาว (CX Wash EP1–EP2) | `1.0` |

### 3.2 มาตรฐานลายเส้น (Linework)
- **สีเส้นขอบ (Outline)**: `#1b2230` (ใช้ `#0f172a` สำหรับฉากมืด/ผี)
- **ความหนาเส้น (Stroke Width)**:
  - ศีรษะ: `8px–9px`
  - ลำตัว / แขน / ขา: `7px–8px`
  - รายละเอียดใบหน้า / เสื้อผ้า / พร็อพ: `5px–6px`

### 3.3 จุดหมุนมาตรฐาน (GSAP `svgOrigin` Pivots)
- แขนและขา (`#<name>-arm-l`, `#<name>-arm-r`, `#<name>-leg-l`, `#<name>-leg-r`): `svgOrigin: "0 0"`
- ศีรษะ (`#<name>-head`): `svgOrigin: "0 90"`
- ดวงตา (`#<name>-eyes`): กระพริบตาด้วย `{ scaleY: 0.1, svgOrigin: "0 0", duration: 0.08, repeat: 1, yoyo: true }`

### 3.4 การถือพร็อพ (Front-Arm Layering)
เมื่อตัวละครต้องถือของไว้หน้าลำตัว (เช่น Clipboard, แก้วกาแฟ, Tablet, Laptop, มือถือ QA):
- ต้องย้าย `<g id="<name>-arm-l">` ไปไว้ **ท้ายสุด** ก่อนปิด `</g>` หลักของตัวละคร เพื่อให้แขนซ้ายและพร็อพซ้อนอยู่ **ด้านหน้าลำตัว** ไม่จมเข้าไปในเสื้อ

### 3.5 ท่าเดิน (Walk Cycle Standard)
```js
function addWalk(targetSel, prefix, start, dur) {
  const steps = Math.max(2, Math.round(dur / 0.18));
  const stepDur = dur / steps;
  tl.to(targetSel, { rotation: 4.5, duration: 0.12, ease: "power1.out" }, start);
  tl.to(targetSel, { rotation: 0, duration: 0.14, ease: "power1.out" }, start + dur - 0.08);
  tl.fromTo(targetSel, { y: 0 }, { y: -14, duration: stepDur, repeat: steps - 1, yoyo: true, ease: "sine.inOut" }, start);
  tl.to(targetSel, { y: 0, duration: 0.1 }, start + dur);
  tl.fromTo(`#${prefix}-leg-l`, { rotation: -24, svgOrigin: "0 0" }, { rotation: 24, svgOrigin: "0 0", duration: stepDur, repeat: steps - 1, yoyo: true, ease: "sine.inOut" }, start);
  tl.fromTo(`#${prefix}-leg-r`, { rotation: 24, svgOrigin: "0 0" }, { rotation: -24, svgOrigin: "0 0", duration: stepDur, repeat: steps - 1, yoyo: true, ease: "sine.inOut" }, start);
  tl.fromTo(`#${prefix}-arm-l`, { rotation: 22, svgOrigin: "0 0" }, { rotation: -22, svgOrigin: "0 0", duration: stepDur, repeat: steps - 1, yoyo: true, ease: "sine.inOut" }, start);
  tl.fromTo(`#${prefix}-arm-r`, { rotation: -22, svgOrigin: "0 0" }, { rotation: 22, svgOrigin: "0 0", duration: stepDur, repeat: steps - 1, yoyo: true, ease: "sine.inOut" }, start);
  tl.to([`#${prefix}-leg-l`, `#${prefix}-leg-r`, `#${prefix}-arm-l`, `#${prefix}-arm-r`], { rotation: 0, svgOrigin: "0 0", duration: 0.12 }, start + dur);
}
```

### 3.6 ปากขยับตามเสียงพากย์ (Lip-Sync Standard)
แทนที่เส้นปากปกติด้วย `<path id="<prefix>-mouth-closed">` และ `<g id="<prefix>-mouth-open" opacity="0">` (สีปากด้านใน `#991b1b`, ลิ้น `#f472b6`) แล้วสั่งขยับตามช่วงเวลา VO:
```js
const dur = Math.max(0.2, end - start);
let reps = Math.max(2, Math.round(dur / 0.14));
if (reps % 2 === 0) reps += 1; // บังคับเลขคี่เพื่อให้จบในจังหวะปิดปาก
tl.to(`#${prefix}-mouth-closed`, { opacity: 0, duration: 0.05 }, start);
tl.to(`#${prefix}-mouth-open`, { opacity: 1, duration: 0.05 }, start);
tl.fromTo(`#${prefix}-mouth-open`,
  { scaleY: 0.25, svgOrigin: "0 44" },
  { scaleY: 1.05, svgOrigin: "0 44", duration: 0.14, repeat: reps, yoyo: true, ease: "sine.inOut" }, start);
tl.to(`#${prefix}-mouth-open`, { opacity: 0, scaleY: 0.2, duration: 0.06, overwrite: "auto" }, end);
tl.to(`#${prefix}-mouth-closed`, { opacity: 1, duration: 0.06 }, end);
```

---

## 4. โทนสี แสง และบรรยากาศ (Visual Themes & Lighting)

เลือกใช้ 1 ใน 3 โทนหลักตามอารมณ์ของเรื่อง:

1. **Theme A: Corporate / Tech Studio (Customix)**
   - **พื้นหลัง**: `#0f172a`, `#0b1628`, `#142234`, หรือ Radial Gradient `#132a46 -> #091322`
   - **สีเน้น (Accents)**: Cyan `#22d3ee` / `#38bdf8`, Gold `#fde047`, Green `#4ade80`, Red `#ef4444`
   - **แสงและพร็อพ**: ไฟสปอตไลต์/เสา LED กระพริบ (`opacity: 0.08 -> 0.16` หรือ `0.95`), จอมอนิเตอร์ขอบ `#22d3ee` พร้อมกราฟแท่งขยับ, รูปหกเหลี่ยมลอย (Hexagons)
2. **Theme B: Warm Cartoon / Office / House (Vibecode / ห้องสว่าง)**
   - **ท้องฟ้า/ผนัง**: Warm Cream `linear-gradient(180deg, #fffaf0 0%, #fdefd8 64%, #f4e4c8 100%)` หรือ Beige `#f1e7d5 -> #dfd0b6` (ถ้าเป็นฉากวิกฤตเปลี่ยนท้องฟ้าเป็นชมพูเตือน `#fff1f2 -> #ffe4e6 -> #f4e4c8`)
   - **พื้น**: พื้นไม้ `#c09565 -> #9e7447` หรือกระเบื้อง `#f6ebd5` ตาราง `130px × 130px` เส้น `rgba(27,34,48,0.12)` คั่นด้วยขอบพื้น `#e2cfa9` / `#cbb593`
   - **สิ่งมีชีวิตในฉาก**: ต้นไม้ใบไหว (`rotation: -3° -> +4°`, `duration: 1.2s`), พัดลมส่าย (`±10°`), นาฬิกาเดิน, ก้อนเมฆลอยช้าๆ
3. **Theme C: Dark / Night / Horror / Alley (CX Wash / Ghost Data)**
   - **พื้นหลัง**: `#18202c`, `#1e2636`, หน้าต่างกลางคืน `#0b1220` พร้อมพระจันทร์เสี้ยว `#fef08a`
   - **เอฟเฟกต์กลิ่นเหม็น/หลอน**: `radialGradient` สีเขียว `#4ade80` (`opacity: 0.55 -> 0`), ควันลอย, แมลงวันบิน, ป้ายการ์ตูนขอบหนา `#fef08a` + `#1b2230` + ข้อความ `#dc2626`

---

## 5. การเล่นมุมกล้องและการเปลี่ยนฉาก (Camera Rig & Transitions)

### 5.1 โครงสร้าง Camera Rig ภายในฉาก
ห่อทุกเลเยอร์ในฉากด้วย `<div id="cam">` (หรือ `.stage`) และใส่ **Oversized Background** (`left: -360px; top: -180px; width: 1800px; height: 2280px; viewBox="-360 -180 1800 2280"`) เพื่อไม่ให้เห็นขอบดำเวลาแพนหรือซูมออก:
```css
#root { perspective: 1400px; overflow: hidden; }
#cam { position: absolute; inset: 0; width: 1080px; height: 1920px; transform-origin: 50% 50%; transform-style: preserve-3d; }
```

### 5.2 เทคนิคการเล่นมุมกล้อง (In-Scene Camera Moves)
1. **Slow Push-In (Zoom-In ตามคนพูด)**:
   `tl.fromTo("#cam", { scale: 1.0, x: 0, y: 0 }, { scale: 1.07..1.12, x: -70, y: -20, duration: 2.5..8.3, ease: "power1.inOut" })`
2. **Dramatic Close-Up (Zoom-In เน้นสีหน้า/ตาแมว)**:
   `tl.to("#cam", { scale: 1.46, y: 120, duration: 1.6, ease: "power2.inOut" })`
3. **Pull-Back Reveal (Zoom-Out จากจุดเล็กไปเห็นภาพกว้าง)**:
   `tl.fromTo("#cam", { scale: 1.48, x: 0, y: 120 }, { scale: 1.0, x: 0, y: 0, duration: 1.35, ease: "power3.inOut" })`
4. **Lead-In Zoom (ซูมนำเข้าสู่ฉากถัดไปก่อน Seam)**:
   `tl.to("#cam", { scale: 1.25, y: -120, duration: 1.5, ease: "power2.in" })`
5. **Camera / Object Shake (สั่นสะเทือนเวลาตกใจหรือระบบพัง)**:
   วนลูปสลับทุก `0.12s`: `{ rotation: -2.2, x: -8 }` → `{ rotation: 2.2, x: 8 }` → `{ rotation: 0, x: 0 }`

### 5.3 การเปลี่ยนฉากใน `index.html` (Scene-to-Scene Seams)
เลือกใช้ตามประเภทการเล่าเรื่อง (ห้ามปล่อยตัดทื่อๆ โดยไม่มี momentum):

- **แบบที่ 1: Velocity-Matched `cut-the-curve` (เลื่อนซ้ายต่อเนื่อง — มาตรฐาน Customix)**
  ```js
  // ณ จุดตัดเวลา T
  master.to("#scene-1", { x: -130, duration: 0.24, ease: "power4.in" }, T - 0.24);
  master.fromTo("#scene-2", { x: 130 }, { x: 0, duration: 0.24, ease: "power4.out" }, T);
  ```
- **แบบที่ 2: `zoom-through` (พุ่งทะลุเข้าไปข้างใน/ใต้ดิน)**
  ```js
  tl.to("#s1-wrap", { scale: 1.18, filter: "blur(18px)", autoAlpha: 0, duration: 0.21, ease: "power3.in" }, T - 0.21);
  tl.fromTo("#s2-wrap",
    { autoAlpha: 0.15, scale: 0.78, filter: "blur(18px)" },
    { autoAlpha: 1, scale: 1.0, filter: "blur(0px)", duration: 0.5, ease: "expo.out", immediateRender: false }, T);
  ```
- **แบบที่ 3: `inverse zoom-through` (ถอยมุมกล้องออกมาสู่ภาพรวม/อัปเกรด)**
  ```js
  tl.to("#s4-wrap", { scale: 0.8, filter: "blur(18px)", autoAlpha: 0, duration: 0.21, ease: "power3.in" }, T - 0.21);
  tl.fromTo("#s5-wrap",
    { autoAlpha: 0.15, scale: 1.25, filter: "blur(18px)" },
    { autoAlpha: 1, scale: 1.0, filter: "blur(0px)", duration: 0.5, ease: "expo.out", immediateRender: false }, T);
  ```
- **แบบที่ 4: Brand Outro Zoom-Through (ปิดท้ายคลิป)**
  ซูม `#cam` ทะลุเข้าไป (`scale: 2.5, y: 120, opacity: 0, duration: 0.65, ease: "power3.in"`) เพื่อเปิด `#outro` (`opacity: 0->1, scale: 0.85->1.0, ease: "back.out(1.3)"`) พร้อมโลโก้, CTA pill, และ Teaser ตอนถัดไป

---

## 6. มาตรฐาน Subtitle (`compositions/captions.html`)

- **ฟอนต์**: `LeelawadeeCustom` / `LeelaUI` (`leelawad.ttf` / `leelawdb.ttf`), `font-weight: 700`
- **ตำแหน่ง**: `top: 1515px–1540px`, จัดกึ่งกลาง (`left: 50%; transform: translateX(-50%)`), `max-width: 920px–960px`
- **คำบรรยาย**: แบ่งเป็นวลีสั้นกระชับ (4–8 คำต่อจังหวะ) ซิงก์เวลาตรงกับไฟล์เสียง VO จริง
- **สีเน้นคำสำคัญ (Keyword Highlights)**:
  - ชื่อแบรนด์ / เทคโนโลยี: Cyan `#22d3ee` / `#38bdf8`
  - จุดสำคัญ / ตัวเลข / แจ้งเตือน: Gold `#fde047` / `#f6c343`
  - ผลลัพธ์ที่ดี / ผ่าน: Green `#4ade80`
  - ปัญหา / ข้อผิดพลาด: Red `#f87171`
- **รูปแบบกล่องซับ (เลือกใช้ 1 แบบต่อเรื่อง)**:
  - **Style A (Pill Box + Progress Bar — Customix)**: พื้นหลัง `rgba(12, 26, 46, 0.94)`, ขอบ `2px solid rgba(34, 211, 238, 0.45)`, `border-radius: 22px`, `font-size: 36px`, `white-space: nowrap`, มีแถบ `.cap-bar` วิ่งตามเวลาคำพูดด้านล่าง
  - **Style B (Outlined Text + Speaker Badge — CX Wash / Vibecode)**: ข้อความสีขาว `#ffffff` ขนาด `44px–52px` ขอบหนา `3px–4px` สี `#0f172a` / `#1b2230` ด้วย 8-direction `text-shadow` และมี `.cap-badge` แสดงชื่อคนพูดด้านบนเมื่อมีหลายตัวละคร

---

## 7. มาตรฐานระบบเสียง (ElevenLabs + FFmpeg Audio Pipeline)

อ่าน `ELEVENLABS_API_KEY` จาก `d:\Story Plan\.env` เสมอ:

1. **Voiceover (VO — `track-index: 2` หรือ `5`, `data-volume="1.0"`)**:
   - ใช้โมเดล `eleven_v3` (`stability: 0.5`, `similarity_boost: 0.78`)
   - รองรับ Emotion Tags ของ `eleven_v3` ในข้อความได้โดยตรง เช่น `[crying]`, `[sobbing]` (สำหรับฉากเศร้า/ผีร้องไห้)
   - **Voice IDs มาตรฐาน**:
     - `TX3LPaxmHKxFdv7VOQHJ` (Liam — อาร์ท / กอล์ฟ / จอร์จ)
     - `cgSgspJ2msm6clMCkdW9` (Jessica — ตั๊ก)
     - `pFZP5JQG7iQjIQuC4Bku` (Lily — ผี)
     - `iP95p4xoKVk53GoZ742B` (Per)
     - `nPczCjzI2devNBz1zQrb` (Narrator — ผู้บรรยายทุ้มลึก)
   - ประมวลผลด้วย `ffmpeg`: ตัดความเงียบหัว-ท้าย (`silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.05`) + ปรับความดังมาตรฐาน **`-14 LUFS`** (`loudnorm=I=-14:TP=-1.5:LRA=11`, `48000Hz`/`44100Hz` stereo) และบันทึกความยาวจริงลง `vo_meta.json` ด้วย `ffprobe`
2. **Sound Effects (SFX — `track-index: 3` หรือ `6`)**:
   - สร้างผ่าน ElevenLabs `POST /v1/sound-generation` (`prompt_influence: 0.45`) หรือ `ffmpeg lavfi` แล้ว normalize ที่ **`-16 LUFS`**
   - วางที่จุดสำคัญ: `sfx_whoosh` ก่อนเปลี่ยนฉาก `0.15s–0.20s` (`volume: 0.35–0.60`), `sfx_ding` ตอนปุ่ม/การ์ดเด้ง (`0.40–0.60`), `sfx_error` ตอนแจ้งเตือน (`0.42–0.70`), `sfx_cta_chime` ตอน Outro (`0.50–0.65`)
3. **Background Music (BGM — `track-index: 2` หรือ `4`)**:
   - สร้างผ่าน ElevenLabs `POST /v1/sound-generation` (`prompt_influence: 0.35`) แยกตามอารมณ์ฉาก (Upbeat / Tense / Horror / Corporate) แล้ว normalize ที่ **`-24 LUFS`** หรือตั้ง `data-volume="0.14"–"0.22"` ใน `index.html`
   - ต้องใส่ `data-fade-in="0.3–0.8"` และ `data-fade-out="0.6–1.8"` เสมอเพื่อไม่ให้เสียงดนตรีตัดขาดหรือกลบเสียงพูด

### Template สคริปต์สร้างเสียง (`work/generate_audio.py`)
```python
import json
import subprocess
import urllib.request
from pathlib import Path

API_KEY = None
env_file = Path(r"d:\Story Plan\.env")
for line in env_file.read_text(encoding="utf-8").splitlines():
    if line.strip().startswith("ELEVENLABS_API_KEY="):
        val = line.split("=", 1)[1].strip().strip('"').strip("'")
        if val.startswith("sk_"):
            API_KEY = val
            break
if not API_KEY:
    raise RuntimeError("Missing valid ELEVENLABS_API_KEY in d:\\Story Plan\\.env")

VOICES = {
    "golf":     "TX3LPaxmHKxFdv7VOQHJ",
    "art":      "TX3LPaxmHKxFdv7VOQHJ",
    "george":   "TX3LPaxmHKxFdv7VOQHJ",
    "tuk":      "cgSgspJ2msm6clMCkdW9",
    "ghost":    "pFZP5JQG7iQjIQuC4Bku",
    "per":      "iP95p4xoKVk53GoZ742B",
    "narrator": "nPczCjzI2devNBz1zQrb",
}

def probe_dur(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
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

def normalize_vo(raw: Path, out: Path):
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw),
        "-af", "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.05,areverse,loudnorm=I=-14:TP=-1.5:LRA=11",
        "-ar", "48000", "-ac", "2", "-b:a", "192k", str(out),
    ], check=True, capture_output=True)
    raw.unlink(missing_ok=True)
```

---

## 8. ขั้นตอนการทำงานและตรวจสอบคุณภาพ (Production & QA Checklist)

ทุกครั้งที่สร้างหรือแก้ไขคลิปใหม่ ต้องทำตามลำดับนี้ห้ามข้าม:

1. **Generate Audio ก่อนวาง Timeline**: รัน `generate_audio.py` สร้าง VO/SFX/BGM และอ่านค่า `duration` จาก `vo_meta.json` เพื่อตั้ง `data-start` / `data-duration` ของแต่ละฉากให้พอดีกับเสียงพูด (เผื่อหัว-ท้ายฉากละ `0.30s–0.45s`)
2. **Author Scenes & Captions**: สร้าง `compositions/scene-*.html` พร้อม Camera Rig, ปากขยับตรงเวลา VO และ `captions.html` ตรงเวลาเป๊ะ
3. **Assemble `index.html`**: ใส่ `#root` สีเข้ม, เชื่อมฉากด้วย `cut-the-curve` หรือ `zoom-through`, วาง BGM/VO/SFX
4. **Run Check**: รัน `npm run check` (ต้องไม่มี Error; ตรวจสอบ Warning ทุกจุด)
5. **Visual Snapshot Inspection**: รัน `npx hyperframes snapshot --at 1,5,10,...` (รวมถึงจุดเปลี่ยนฉากและจุดที่มีซับไตเติล) แล้วเปิดดูภาพจริงด้วยตาเพื่อเช็กว่าไม่มีแขนขาด, ไม่มีข้อความตกขอบ, และซับไม่บังหน้าตัวละคร
6. **Render Final MP4**: รัน `npm run render` เพื่อส่งออกไฟล์ MP4 สมบูรณ์ไปที่ `outputs/<project-name>.mp4`
