import re
from pathlib import Path

CHARS_DIR = Path(r"d:\Story Plan\characters")
COMP_DIR = Path(r"d:\Story Plan\cx-customix-ep2\work\episode2-hyperframes\compositions")


def mouth_svg(prefix: str) -> str:
    return (
        f'<path id="{prefix}-mouth-closed" d="M-20,42 Q0,58 20,42" fill="none" stroke="#1b2230" stroke-width="7" stroke-linecap="round" />\n'
        f'                  <g id="{prefix}-mouth-open" opacity="0" style="transform-origin: 0px 46px;">\n'
        f'                    <path d="M-19,38 Q0,42 19,38 Q16,66 0,66 Q-16,66 -19,38 Z" fill="#991b1b" stroke="#1b2230" stroke-width="6" stroke-linejoin="round" />\n'
        f'                    <ellipse cx="0" cy="58" rx="10" ry="5" fill="#f472b6" />\n'
        f'                  </g>'
    )


def talk_js(prefix: str, start: float, end: float) -> str:
    dur = max(0.2, end - start)
    reps = max(2, int(round(dur / 0.14)))
    if reps % 2 == 0:
        reps += 1  # end on yoyo return
    return f'''
    // Lip-sync talking mouth animation for Golf ({start:.2f}s..{end:.2f}s)
    tl.to("#{prefix}-mouth-closed", {{ opacity: 0, duration: 0.05 }}, {start:.2f});
    tl.to("#{prefix}-mouth-open", {{ opacity: 1, duration: 0.05 }}, {start:.2f});
    tl.fromTo("#{prefix}-mouth-open",
      {{ scaleY: 0.25, svgOrigin: "0 44" }},
      {{ scaleY: 1.05, svgOrigin: "0 44", duration: 0.14, repeat: {reps}, yoyo: true, ease: "sine.inOut" }}, {start:.2f});
    tl.to("#{prefix}-mouth-open", {{ opacity: 0, scaleY: 0.2, duration: 0.06 }}, {end:.2f});
    tl.to("#{prefix}-mouth-closed", {{ opacity: 1, duration: 0.06 }}, {end:.2f});
'''


def patch_scene1():
    p = COMP_DIR / "scene-1.html"
    txt = p.read_text(encoding="utf-8")
    golf_raw = (CHARS_DIR / "golf.svg").read_text(encoding="utf-8")
    golf_raw = re.sub(
        r'<svg\s+viewBox="([^"]+)"[^>]*>',
        r'<svg class="char-img" style="overflow:visible;" viewBox="\1" xmlns="http://www.w3.org/2000/svg">',
        golf_raw, count=1,
    )
    golf_raw = golf_raw.replace(
        '<path id="golf-mouth" d="M-20,42 Q0,58 20,42" fill="none" stroke="#1b2230" stroke-width="7" stroke-linecap="round" />',
        mouth_svg("s1-golf"),
    )
    txt = txt.replace('<img class="char-img" src="assets/characters/golf.svg" alt="Golf" />', golf_raw)
    txt = txt.replace(
        '    window.__timelines["scene-1"] = tl;',
        talk_js("s1-golf", 8.50, 18.70) + '\n    window.__timelines["scene-1"] = tl;',
    )
    p.write_text(txt, encoding="utf-8")
    print("Patched scene-1.html with Golf lip-sync")


def patch_inline_scene(filename: str, comp_id: str, prefix: str, start: float, end: float):
    p = COMP_DIR / filename
    txt = p.read_text(encoding="utf-8")
    target = '<path d="M-20,42 Q0,58 20,42" fill="none" stroke="#1b2230" stroke-width="7" stroke-linecap="round" />'
    assert target in txt, f"Mouth path not found in {filename}"
    txt = txt.replace(target, mouth_svg(prefix), 1)
    txt = txt.replace(
        f'    window.__timelines["{comp_id}"] = tl;',
        talk_js(prefix, start, end) + f'\n    window.__timelines["{comp_id}"] = tl;',
    )
    p.write_text(txt, encoding="utf-8")
    print(f"Patched {filename} with Golf lip-sync")


if __name__ == "__main__":
    patch_scene1()
    patch_inline_scene("scene-3.html", "scene-3", "s3-golf", 0.35, 8.64)
    patch_inline_scene("scene-4.html", "scene-4", "s4-golf", 0.35, 16.74)
    patch_inline_scene("scene-5.html", "scene-5", "s5-golf", 8.65, 11.15)
