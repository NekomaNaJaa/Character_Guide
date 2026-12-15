import re
from pathlib import Path

CHARS_DIR = Path(r"d:\Story Plan\characters")
COMP_DIR = Path(r"d:\Story Plan\cx-customix-ep3\work\episode3-hyperframes\compositions")


def mouth_svg(prefix: str) -> str:
    return (
        f'<path id="{prefix}-mouth-closed" d="M-20,42 Q0,58 20,42" fill="none" stroke="#1b2230" stroke-width="7" stroke-linecap="round" />\n'
        f'        <g id="{prefix}-mouth-open" opacity="0" style="transform-origin: 0px 46px;">\n'
        f'          <path d="M-19,38 Q0,42 19,38 Q16,66 0,66 Q-16,66 -19,38 Z" fill="#991b1b" stroke="#1b2230" stroke-width="6" stroke-linejoin="round" />\n'
        f'          <ellipse cx="0" cy="58" rx="10" ry="5" fill="#f472b6" />\n'
        f'        </g>'
    )


def talk_js(prefix: str, start: float, end: float) -> str:
    dur = max(0.2, end - start)
    reps = max(2, int(round(dur / 0.14)))
    if reps % 2 == 0:
        reps += 1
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


def patch_scene(filename: str, comp_id: str, prefix: str, start: float, end: float):
    p = COMP_DIR / filename
    txt = p.read_text(encoding="utf-8")
    golf_raw = (CHARS_DIR / "golf.svg").read_text(encoding="utf-8")
    golf_raw = re.sub(
        r'<svg\s+viewBox="([^"]+)"[^>]*>',
        r'<svg class="char-img" style="overflow:visible;" viewBox="\1" xmlns="http://www.w3.org/2000/svg">',
        golf_raw, count=1,
    )
    target = '<path id="golf-mouth" d="M-20,42 Q0,58 20,42" fill="none" stroke="#1b2230" stroke-width="7" stroke-linecap="round" />'
    assert target in golf_raw, "Mouth path not found in golf.svg"
    golf_raw = golf_raw.replace(target, mouth_svg(prefix))

    img_tag = '<img class="char-img" src="assets/characters/golf.svg" alt="Golf" />'
    assert img_tag in txt, f"Golf img tag not found in {filename}"
    txt = txt.replace(img_tag, golf_raw, 1)

    tl_marker = f'window.__timelines["{comp_id}"] = tl;'
    assert tl_marker in txt, f"Timeline marker not found in {filename}"
    txt = txt.replace(tl_marker, talk_js(prefix, start, end) + f"\n    {tl_marker}")
    p.write_text(txt, encoding="utf-8")
    print(f"Patched {filename} with Golf lip-sync ({start:.2f}s..{end:.2f}s)")


if __name__ == "__main__":
    patch_scene("scene-1.html", "scene-1", "s1-golf", 1.65, 4.56)
    patch_scene("scene-2.html", "scene-2", "s2-golf", 0.35, 15.74)
    patch_scene("scene-3.html", "scene-3", "s3-golf", 0.35, 14.75)
    patch_scene("scene-4.html", "scene-4", "s4-golf", 0.35, 14.86)
    patch_scene("scene-5.html", "scene-5", "s5-golf", 0.40, 4.23)
