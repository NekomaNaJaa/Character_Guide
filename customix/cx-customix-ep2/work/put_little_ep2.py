import re
from pathlib import Path

SCENE5 = Path(r"d:\Story Plan\cx-customix-ep2\work\episode2-hyperframes\compositions\scene-5.html")
LITTLE = Path(r"d:\Story Plan\characters\little.svg")

txt = SCENE5.read_text(encoding="utf-8")
little_raw = LITTLE.read_text(encoding="utf-8")

# 1) Update CSS: Little behind counter (z-index:1), counter-fg (z-index:2), golf-end in front (z-index:3)
txt = txt.replace(
    """.shopkeeper-wrap {
      position: absolute;
      left: 380px;
      top: 760px;
      width: 320px;
      height: 520px;
    }
    .golf-end {
      position: absolute;
      left: 0px;
      top: 810px;
      width: 330px;
      height: 594px;
    }""",
    """.shopkeeper-wrap {
      position: absolute;
      left: 370px;
      top: 720px;
      width: 340px;
      height: 612px;
      z-index: 1;
    }
    .counter-fg {
      position: absolute;
      left: 0;
      top: 0;
      width: 1080px;
      height: 1920px;
      z-index: 2;
      pointer-events: none;
    }
    .golf-end {
      position: absolute;
      left: 0px;
      top: 810px;
      width: 330px;
      height: 594px;
      z-index: 3;
    }""",
    1,
)

# Also keep full-paper on top of everything
txt = txt.replace(
    """.full-paper {""",
    """.full-paper {\n      z-index: 10;""",
    1,
)

# 2) Move counter out of #s5-bg into .counter-fg inside .mid-layer
counter_bg = """        <rect x="70" y="1095" width="940" height="140" rx="18" fill="#b5946b" stroke="#1b2230" stroke-width="7" />
        <rect x="90" y="1235" width="140" height="120" rx="10" fill="#d6b892" stroke="#1b2230" stroke-width="6" />
        <rect x="850" y="1235" width="140" height="120" rx="10" fill="#d6b892" stroke="#1b2230" stroke-width="6" />"""
assert counter_bg in txt, "Counter rects not found in #s5-bg"
txt = txt.replace(counter_bg, "", 1)

# 3) Inject #s5-owner-paper into #little-arm-l and add shocked-to-smile expression
paper_group = """        <g id="s5-owner-paper" transform="translate(-18, 92) rotate(-10)">
          <rect x="-34" y="-42" width="68" height="84" rx="8" fill="#fef3c7" stroke="#0f172a" stroke-width="6" />
          <line x1="-20" y1="-16" x2="20" y2="-16" stroke="#92400e" stroke-width="5" />
          <line x1="-20" y1="6" x2="16" y2="6" stroke="#92400e" stroke-width="5" />
        </g>"""
little_raw = little_raw.replace('<g id="little-arm-l">', '<g id="little-arm-l">\n' + paper_group, 1)

# Add panicked expression until Golf grabs the paper
old_mouth = '<path id="little-mouth" d="M-16,44 Q0,56 16,44" fill="none" stroke="#1b2230" stroke-width="6" stroke-linecap="round" />'
new_mouth = """<g id="s5-little-panic-face" opacity="0">
          <path d="M-48,-24 L-22,-32" fill="none" stroke="#1b2230" stroke-width="5.5" stroke-linecap="round" />
          <path d="M48,-24 L22,-32" fill="none" stroke="#1b2230" stroke-width="5.5" stroke-linecap="round" />
          <path d="M72,-46 C72,-46 84,-26 84,-18 C84,-11 78,-6 72,-6 C66,-6 60,-11 60,-18 C60,-26 72,-46 72,-46 Z" fill="#38bdf8" stroke="#0f172a" stroke-width="4" />
        </g>
        <ellipse id="s5-little-mouth-shock" opacity="0" cx="0" cy="48" rx="13" ry="16" fill="#991b1b" stroke="#1b2230" stroke-width="6" />
        <path id="s5-little-mouth-smile" d="M-16,44 Q0,56 16,44" fill="none" stroke="#1b2230" stroke-width="6" stroke-linecap="round" />"""
assert old_mouth in little_raw, "Mouth not found in little.svg"
little_raw = little_raw.replace(old_mouth, new_mouth, 1)

little_raw = re.sub(
    r'<svg\s+viewBox="([^"]+)"[^>]*>',
    r'<svg id="s5-owner" class="shopkeeper-wrap" style="overflow:visible;" viewBox="\1" xmlns="http://www.w3.org/2000/svg">',
    little_raw,
    count=1,
)

# 4) Replace #s5-owner silhouette and add .counter-fg right after #s5-panic
pat_owner = re.compile(r'<svg id="s5-owner" class="shopkeeper-wrap"[^>]*>.*?</svg>', re.DOTALL)
assert pat_owner.search(txt), "#s5-owner not found in ep2 scene-5.html"
txt = pat_owner.sub(little_raw, txt, count=1)

counter_fg_html = """        <div id="s5-panic" class="panic-mark">!?</div>

        <!-- Counter in front of Little (z-index: 2) and behind Golf (z-index: 3) -->
        <svg class="counter-fg" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
          <rect x="70" y="1095" width="940" height="140" rx="18" fill="#b5946b" stroke="#1b2230" stroke-width="7" />
          <rect x="90" y="1235" width="140" height="120" rx="10" fill="#d6b892" stroke="#1b2230" stroke-width="6" />
          <rect x="850" y="1235" width="140" height="120" rx="10" fill="#d6b892" stroke="#1b2230" stroke-width="6" />
        </svg>"""
txt = txt.replace('<div id="s5-panic" class="panic-mark">!?</div>', counter_fg_html, 1)

# 5) Add Little panic expression + arm/head motion when chat notification hits (4.5s..10.1s)
little_anim_js = """
    // Little reacts with panicked face when chat orders pop in (4.5s..10.1s), then smiles when Golf takes paper
    tl.to("#s5-little-mouth-smile", { opacity: 0, duration: 0.12 }, 4.5);
    tl.to(["#s5-little-mouth-shock", "#s5-little-panic-face"], { opacity: 1, duration: 0.14 }, 4.52);
    tl.to("#little-arm-l", { rotation: 22, svgOrigin: "0 0", duration: 0.35, repeat: 9, yoyo: true, ease: "sine.inOut" }, 4.8);
    tl.to("#little-arm-r", { rotation: -20, svgOrigin: "0 0", duration: 0.35, repeat: 9, yoyo: true, ease: "sine.inOut" }, 4.8);
    tl.to("#little-head", { rotation: -5, svgOrigin: "0 90", duration: 0.35, repeat: 9, yoyo: true, ease: "sine.inOut" }, 4.8);
    tl.to(["#s5-little-mouth-shock", "#s5-little-panic-face"], { opacity: 0, duration: 0.14 }, 10.1);
    tl.to("#s5-little-mouth-smile", { opacity: 1, duration: 0.18 }, 10.12);
"""
txt = txt.replace('    window.__timelines["scene-5"] = tl;', little_anim_js + '\n    window.__timelines["scene-5"] = tl;', 1)

SCENE5.write_text(txt, encoding="utf-8")
print("Updated ep2 scene-5.html with Little behind the counter!")
