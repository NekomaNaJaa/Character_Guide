import re
from pathlib import Path

CHARS_DIR = Path(r"d:\Story Plan\characters")
SCENE4 = Path(r"d:\Story Plan\cx-customix-ep3\work\episode3-hyperframes\compositions\scene-4.html")


def inline_char(txt: str, name: str, alt: str) -> str:
    raw = (CHARS_DIR / f"{name}.svg").read_text(encoding="utf-8")
    raw = re.sub(
        r'<svg\s+viewBox="([^"]+)"[^>]*>',
        r'<svg class="char-img" style="overflow:visible;" viewBox="\1" xmlns="http://www.w3.org/2000/svg">',
        raw, count=1,
    )
    img_tag = f'<img class="char-img" src="assets/characters/{name}.svg" alt="{alt}" />'
    assert img_tag in txt, f"Not found: {img_tag}"
    return txt.replace(img_tag, raw, 1)


def main():
    txt = SCENE4.read_text(encoding="utf-8")
    txt = inline_char(txt, "is", "Is")
    txt = inline_char(txt, "owen", "Owen")
    txt = inline_char(txt, "tuk", "Tuk")

    anim_js = '''
    function addWalkChar(wrapSel, prefix, start, dur) {
      const steps = Math.max(2, Math.round(dur / 0.18));
      const stepDur = dur / steps;
      tl.to(wrapSel, { rotation: -4, duration: 0.1, ease: "power1.out" }, start);
      tl.to(wrapSel, { rotation: 0, duration: 0.12, ease: "power1.out" }, start + dur - 0.08);
      tl.fromTo(wrapSel, { y: 0 }, { y: -12, duration: stepDur, repeat: steps - 1, yoyo: true, ease: "sine.inOut" }, start);
      tl.to(wrapSel, { y: 0, duration: 0.1 }, start + dur);
      tl.fromTo(`#${prefix}-leg-l`, { rotation: -22, svgOrigin: "0 0" }, { rotation: 22, svgOrigin: "0 0", duration: stepDur, repeat: steps - 1, yoyo: true, ease: "sine.inOut" }, start);
      tl.fromTo(`#${prefix}-leg-r`, { rotation: 22, svgOrigin: "0 0" }, { rotation: -22, svgOrigin: "0 0", duration: stepDur, repeat: steps - 1, yoyo: true, ease: "sine.inOut" }, start);
      tl.fromTo(`#${prefix}-arm-l`, { rotation: 20, svgOrigin: "0 0" }, { rotation: -20, svgOrigin: "0 0", duration: stepDur, repeat: steps - 1, yoyo: true, ease: "sine.inOut" }, start);
      tl.fromTo(`#${prefix}-arm-r`, { rotation: -20, svgOrigin: "0 0" }, { rotation: 20, svgOrigin: "0 0", duration: stepDur, repeat: steps - 1, yoyo: true, ease: "sine.inOut" }, start);
      tl.to([`#${prefix}-leg-l`, `#${prefix}-leg-r`, `#${prefix}-arm-l`, `#${prefix}-arm-r`], { rotation: 0, svgOrigin: "0 0", duration: 0.12 }, start + dur);
    }

    // Lively Golf gestures & head nods while explaining IT Outsourcing
    tl.to("#golf-arm-r", { rotation: -95, svgOrigin: "0 0", duration: 0.35, ease: "power2.out" }, 1.2);
    tl.to("#golf-head", { rotation: -5, svgOrigin: "0 90", duration: 0.32, repeat: 5, yoyo: true, ease: "sine.inOut" }, 1.5);
    tl.to("#golf-arm-r", { rotation: -15, svgOrigin: "0 0", duration: 0.4, ease: "power2.inOut" }, 4.5);
    tl.to("#golf-arm-l", { rotation: 95, svgOrigin: "0 0", duration: 0.35, ease: "back.out(1.4)" }, 6.8);
    tl.to("#golf-arm-l", { rotation: 10, svgOrigin: "0 0", duration: 0.4, ease: "power2.inOut" }, 8.6);
    tl.to("#golf-eyes", { scaleY: 0.1, svgOrigin: "0 0", duration: 0.08, repeat: 1, yoyo: true }, 2.8);
    tl.to("#golf-eyes", { scaleY: 0.1, svgOrigin: "0 0", duration: 0.08, repeat: 1, yoyo: true }, 7.5);
    tl.to("#golf-eyes", { scaleY: 0.1, svgOrigin: "0 0", duration: 0.08, repeat: 1, yoyo: true }, 12.2);

    // Is, Owen, and Tuk walk in with full leg/arm stride & wave!
    addWalkChar("#s4-is", "is", 5.6, 0.7);
    addWalkChar("#s4-owen", "owen", 6.0, 0.7);
    addWalkChar("#s4-tuk", "tuk", 9.8, 0.7);

    // Celebratory arm raise when 100% READY
    tl.to("#is-arm-r", { rotation: -120, svgOrigin: "0 0", duration: 0.35, ease: "back.out(1.6)" }, 7.3);
    tl.to("#owen-arm-r", { rotation: -120, svgOrigin: "0 0", duration: 0.35, ease: "back.out(1.6)" }, 7.45);
    tl.to(["#is-arm-r", "#owen-arm-r"], { rotation: -10, svgOrigin: "0 0", duration: 0.4, ease: "power2.inOut" }, 9.0);
    tl.to("#tuk-arm-r", { rotation: -100, svgOrigin: "0 0", duration: 0.35, ease: "back.out(1.5)" }, 10.6);
    tl.to("#tuk-head", { rotation: 5, svgOrigin: "0 90", duration: 0.3, repeat: 5, yoyo: true, ease: "sine.inOut" }, 10.8);
    tl.to(["#is-head", "#owen-head"], { rotation: -4, svgOrigin: "0 90", duration: 0.35, repeat: 6, yoyo: true, ease: "sine.inOut" }, 8.0);
'''

    marker = '    window.__timelines["scene-4"] = tl;'
    assert marker in txt, "Timeline marker not found"
    txt = txt.replace(marker, anim_js + "\n" + marker, 1)
    SCENE4.write_text(txt, encoding="utf-8")
    print("Animated scene-4.html characters!")


if __name__ == "__main__":
    main()
