import re
from pathlib import Path

CHARS_DIR = Path(r"d:\Story Plan\characters")
COMP_DIR = Path(r"d:\Story Plan\cx-customix-ep2\work\episode2-hyperframes\compositions")


def load_inline_svg(name: str, prop_arm_l: str = "", prop_arm_r: str = "") -> str:
    raw = (CHARS_DIR / f"{name}.svg").read_text(encoding="utf-8")
    # Remove outer <svg ...> width/height so class="char-img" sizes it cleanly
    raw = re.sub(r'<svg\s+viewBox="([^"]+)"[^>]*>', r'<svg class="char-img" viewBox="\1" xmlns="http://www.w3.org/2000/svg">', raw, count=1)
    # Inject hand props right before </g> of arm-l / arm-r
    if prop_arm_l:
        raw = re.sub(
            rf'(<g id="{name}-arm-l">.*?)(\s*</g>)',
            lambda m: m.group(1) + "\n" + prop_arm_l + m.group(2),
            raw, count=1, flags=re.DOTALL,
        )
    if prop_arm_r:
        raw = re.sub(
            rf'(<g id="{name}-arm-r">.*?)(\s*</g>)',
            lambda m: m.group(1) + "\n" + prop_arm_r + m.group(2),
            raw, count=1, flags=re.DOTALL,
        )
    return raw


# Props in hand local coordinates (hand circle is at cx="0" cy="108..114")
PROP_CLIPBOARD = '''        <!-- COO Clipboard Prop -->
        <g transform="translate(-8, 86) rotate(12)">
          <rect x="-28" y="-36" width="56" height="72" rx="8" fill="#f8fafc" stroke="#1b2230" stroke-width="5" />
          <rect x="-14" y="-42" width="28" height="12" rx="4" fill="#0284c7" stroke="#1b2230" stroke-width="4" />
          <line x1="-16" y1="-12" x2="16" y2="-12" stroke="#0f766e" stroke-width="5" stroke-linecap="round" />
          <line x1="-16" y1="6" x2="12" y2="6" stroke="#64748b" stroke-width="5" stroke-linecap="round" />
          <line x1="-16" y1="22" x2="14" y2="22" stroke="#64748b" stroke-width="5" stroke-linecap="round" />
        </g>'''

PROP_PHONE_CALL = '''        <!-- CTO Smartphone Prop -->
        <g transform="translate(-14, 104) rotate(18)">
          <rect x="-14" y="-26" width="28" height="52" rx="6" fill="#0f172a" stroke="#1b2230" stroke-width="5" />
          <rect x="-9" y="-19" width="18" height="36" rx="2" fill="#38bdf8" />
        </g>'''

PROP_COFFEE_MUG = '''        <!-- HOE Coffee Mug Prop -->
        <g transform="translate(-10, 96) rotate(-8)">
          <rect x="-20" y="-18" width="38" height="40" rx="8" fill="#fef3c7" stroke="#1b2230" stroke-width="5" />
          <path d="M18,-10 Q32,-10 32,2 Q32,14 18,14" fill="none" stroke="#1b2230" stroke-width="5" />
          <path d="M-8,-26 Q-4,-34 -8,-42 M6,-26 Q10,-34 6,-42" fill="none" stroke="#94a3b8" stroke-width="4" stroke-linecap="round" />
        </g>'''

PROP_TABLET_UI = '''        <!-- Frontend UI Tablet Prop -->
        <g transform="translate(8, 92) rotate(-10)">
          <rect x="-32" y="-24" width="64" height="48" rx="8" fill="#0f172a" stroke="#1b2230" stroke-width="5" />
          <rect x="-25" y="-17" width="50" height="34" rx="4" fill="#fef3c7" />
          <rect x="-18" y="-10" width="36" height="10" rx="3" fill="#0284c7" />
          <rect x="-18" y="4" width="24" height="8" rx="3" fill="#16a34a" />
        </g>'''

PROP_LAPTOP = '''        <!-- Backend Laptop Prop -->
        <g transform="translate(10, 94) rotate(-8)">
          <rect x="-34" y="-26" width="68" height="44" rx="7" fill="#1e293b" stroke="#1b2230" stroke-width="5" />
          <line x1="-22" y1="-12" x2="10" y2="-12" stroke="#22d3ee" stroke-width="4" stroke-linecap="round" />
          <line x1="-22" y1="-2" x2="20" y2="-2" stroke="#4ade80" stroke-width="4" stroke-linecap="round" />
          <line x1="-22" y1="8" x2="6" y2="8" stroke="#fde047" stroke-width="4" stroke-linecap="round" />
        </g>'''

PROP_QA_PHONE = '''        <!-- QA Testing Phone Prop -->
        <g transform="translate(8, 96) rotate(-14)">
          <rect x="-16" y="-26" width="32" height="52" rx="7" fill="#0f172a" stroke="#1b2230" stroke-width="5" />
          <rect x="-11" y="-18" width="22" height="34" rx="3" fill="#dcfce7" />
          <path d="M-5,-2 L-1,4 L7,-6" fill="none" stroke="#16a34a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" />
        </g>'''

PROP_QA_CHECK = '''        <!-- QA Checklist Prop -->
        <g transform="translate(-8, 92) rotate(10)">
          <rect x="-26" y="-34" width="52" height="68" rx="8" fill="#ffffff" stroke="#1b2230" stroke-width="5" />
          <path d="M-16,-14 L-11,-9 L-3,-18" fill="none" stroke="#16a34a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" />
          <line x1="4" y1="-13" x2="16" y2="-13" stroke="#334155" stroke-width="4.5" stroke-linecap="round" />
          <path d="M-16,4 L-11,9 L-3,0" fill="none" stroke="#16a34a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" />
          <line x1="4" y1="5" x2="16" y2="5" stroke="#334155" stroke-width="4.5" stroke-linecap="round" />
        </g>'''

PROP_DEVOPS_TAB = '''        <!-- DevOps Live Console Prop -->
        <g transform="translate(-8, 92) rotate(12)">
          <rect x="-32" y="-24" width="64" height="48" rx="8" fill="#0f172a" stroke="#1b2230" stroke-width="5" />
          <circle cx="-14" cy="0" r="8" fill="#4ade80" />
          <line x1="0" y1="-6" x2="22" y2="-6" stroke="#a78bfa" stroke-width="5" stroke-linecap="round" />
          <line x1="0" y1="6" x2="16" y2="6" stroke="#22d3ee" stroke-width="5" stroke-linecap="round" />
        </g>'''


def patch_scene3():
    p = COMP_DIR / "scene-3.html"
    txt = p.read_text(encoding="utf-8")

    tuk_svg = load_inline_svg("tuk", prop_arm_l=PROP_CLIPBOARD)
    arm_svg = load_inline_svg("arm", prop_arm_r=PROP_PHONE_CALL)
    champ_svg = load_inline_svg("champ", prop_arm_l=PROP_COFFEE_MUG)

    txt = txt.replace('<img class="char-img" src="assets/characters/tuk.svg" alt="Tuk" />', tuk_svg)
    txt = txt.replace('<img class="char-img" src="assets/characters/arm.svg" alt="Arm" />', arm_svg)
    txt = txt.replace('<img class="char-img" src="assets/characters/champ.svg" alt="Champ" />', champ_svg)

    anim_code = """
    // Character working animations in Scene 3
    // Tuk (COO): reviewing clipboard + gesturing while coordinating team
    tl.fromTo("#tuk-arm-l", { rotation: -26, svgOrigin: "0 0" }, { rotation: -38, svgOrigin: "0 0", duration: 0.7, repeat: 11, yoyo: true, ease: "sine.inOut" }, 0.2);
    tl.fromTo("#tuk-arm-r", { rotation: -12, svgOrigin: "0 0" }, { rotation: -42, svgOrigin: "0 0", duration: 0.55, repeat: 13, yoyo: true, ease: "sine.inOut" }, 0.3);
    tl.fromTo("#tuk-head", { rotation: -3, svgOrigin: "0 90" }, { rotation: 4, svgOrigin: "0 90", duration: 0.85, repeat: 9, yoyo: true, ease: "sine.inOut" }, 0.2);

    // Arm (CTO): talking on the phone discussing tech & systems
    tl.fromTo("#arm-arm-r", { rotation: -138, svgOrigin: "0 0" }, { rotation: -146, svgOrigin: "0 0", duration: 0.7, repeat: 9, yoyo: true, ease: "sine.inOut" }, 2.2);
    tl.fromTo("#arm-arm-l", { rotation: 10, svgOrigin: "0 0" }, { rotation: 28, svgOrigin: "0 0", duration: 0.65, repeat: 9, yoyo: true, ease: "sine.inOut" }, 2.3);
    tl.fromTo("#arm-head", { rotation: -4, svgOrigin: "0 90" }, { rotation: 5, svgOrigin: "0 90", duration: 0.6, repeat: 10, yoyo: true, ease: "sine.inOut" }, 2.2);

    // Champ (HOE): holding coffee mug & gesturing in team standup
    tl.fromTo("#champ-arm-l", { rotation: -30, svgOrigin: "0 0" }, { rotation: -42, svgOrigin: "0 0", duration: 0.8, repeat: 5, yoyo: true, ease: "sine.inOut" }, 5.1);
    tl.fromTo("#champ-arm-r", { rotation: -18, svgOrigin: "0 0" }, { rotation: -58, svgOrigin: "0 0", duration: 0.45, repeat: 8, yoyo: true, ease: "sine.inOut" }, 5.2);
    tl.fromTo("#champ-head", { rotation: -4, svgOrigin: "0 90" }, { rotation: 4, svgOrigin: "0 90", duration: 0.65, repeat: 6, yoyo: true, ease: "sine.inOut" }, 5.1);
"""
    txt = txt.replace('    window.__timelines["scene-3"] = tl;', anim_code + '\n    window.__timelines["scene-3"] = tl;')
    p.write_text(txt, encoding="utf-8")
    print("Patched scene-3.html")


def patch_scene4():
    p = COMP_DIR / "scene-4.html"
    txt = p.read_text(encoding="utf-8")

    petch_svg = load_inline_svg("petch", prop_arm_l=PROP_TABLET_UI)
    art_svg = load_inline_svg("art", prop_arm_l=PROP_LAPTOP)
    per_svg = load_inline_svg("per")
    is_svg = load_inline_svg("is", prop_arm_r=PROP_QA_PHONE)
    owen_svg = load_inline_svg("owen", prop_arm_l=PROP_QA_CHECK)
    george_svg = load_inline_svg("george", prop_arm_l=PROP_DEVOPS_TAB)

    txt = txt.replace('<img class="char-img" src="assets/characters/petch.svg" alt="Petch" />', petch_svg)
    txt = txt.replace('<img class="char-img" src="assets/characters/art.svg" alt="Art" />', art_svg)
    txt = txt.replace('<img class="char-img" src="assets/characters/per.svg" alt="Chopper" />', per_svg)
    txt = txt.replace('<img class="char-img" src="assets/characters/is.svg" alt="Is" />', is_svg)
    txt = txt.replace('<img class="char-img" src="assets/characters/owen.svg" alt="Owen" />', owen_svg)
    txt = txt.replace('<img class="char-img" src="assets/characters/george.svg" alt="George" />', george_svg)

    anim_code = """
    // Character working animations in Scene 4
    // 1) Petch (Frontend): designing & tapping UI on tablet
    tl.fromTo("#petch-arm-l", { rotation: -28, svgOrigin: "0 0" }, { rotation: -36, svgOrigin: "0 0", duration: 0.5, repeat: 11, yoyo: true, ease: "sine.inOut" }, 0);
    tl.fromTo("#petch-arm-r", { rotation: 30, svgOrigin: "0 0" }, { rotation: 52, svgOrigin: "0 0", duration: 0.32, repeat: 18, yoyo: true, ease: "sine.inOut" }, 0);
    tl.fromTo("#petch-head", { rotation: -3, svgOrigin: "0 90" }, { rotation: 4, svgOrigin: "0 90", duration: 0.7, repeat: 8, yoyo: true, ease: "sine.inOut" }, 0);

    // 2) Art & Chopper (Backend): coding on laptop & discussing architecture together
    tl.fromTo("#art-arm-l", { rotation: -26, svgOrigin: "0 0" }, { rotation: -34, svgOrigin: "0 0", duration: 0.45, repeat: 16, yoyo: true, ease: "sine.inOut" }, 3.0);
    tl.fromTo("#art-arm-r", { rotation: 28, svgOrigin: "0 0" }, { rotation: 48, svgOrigin: "0 0", duration: 0.28, repeat: 24, yoyo: true, ease: "sine.inOut" }, 3.0);
    tl.fromTo("#art-head", { rotation: -2, svgOrigin: "0 90" }, { rotation: 5, svgOrigin: "0 90", duration: 0.65, repeat: 10, yoyo: true, ease: "sine.inOut" }, 3.0);
    tl.fromTo("#per-arm-l", { rotation: 20, svgOrigin: "0 0" }, { rotation: 56, svgOrigin: "0 0", duration: 0.45, repeat: 16, yoyo: true, ease: "sine.inOut" }, 3.2);
    tl.fromTo("#per-head", { rotation: -5, svgOrigin: "0 90" }, { rotation: 3, svgOrigin: "0 90", duration: 0.6, repeat: 11, yoyo: true, ease: "sine.inOut" }, 3.2);

    // 3) Is (Thai outfit) & Owen (QA): testing order on smartphone & checking QA list
    tl.fromTo("#is-arm-r", { rotation: 32, svgOrigin: "0 0" }, { rotation: 48, svgOrigin: "0 0", duration: 0.35, repeat: 20, yoyo: true, ease: "sine.inOut" }, 7.2);
    tl.fromTo("#is-head", { rotation: -3, svgOrigin: "0 90" }, { rotation: 4, svgOrigin: "0 90", duration: 0.65, repeat: 11, yoyo: true, ease: "sine.inOut" }, 7.2);
    tl.fromTo("#owen-arm-l", { rotation: -24, svgOrigin: "0 0" }, { rotation: -36, svgOrigin: "0 0", duration: 0.55, repeat: 14, yoyo: true, ease: "sine.inOut" }, 7.4);
    tl.fromTo("#owen-arm-r", { rotation: 24, svgOrigin: "0 0" }, { rotation: 46, svgOrigin: "0 0", duration: 0.38, repeat: 18, yoyo: true, ease: "sine.inOut" }, 7.4);
    tl.fromTo("#owen-head", { rotation: -4, svgOrigin: "0 90" }, { rotation: 3, svgOrigin: "0 90", duration: 0.7, repeat: 10, yoyo: true, ease: "sine.inOut" }, 7.4);

    // 4) George (DevOps): monitoring console & raising hand for LIVE deploy!
    tl.fromTo("#george-arm-l", { rotation: -26, svgOrigin: "0 0" }, { rotation: -36, svgOrigin: "0 0", duration: 0.55, repeat: 9, yoyo: true, ease: "sine.inOut" }, 12.0);
    tl.fromTo("#george-arm-r", { rotation: -20, svgOrigin: "0 0" }, { rotation: -145, svgOrigin: "0 0", duration: 0.55, ease: "back.out(1.4)" }, 13.8);
    tl.to("#george-arm-r", { rotation: -130, svgOrigin: "0 0", duration: 0.35, repeat: 5, yoyo: true, ease: "sine.inOut" }, 14.4);
    tl.fromTo("#george-head", { rotation: -3, svgOrigin: "0 90" }, { rotation: 4, svgOrigin: "0 90", duration: 0.65, repeat: 7, yoyo: true, ease: "sine.inOut" }, 12.0);
"""
    txt = txt.replace('    window.__timelines["scene-4"] = tl;', anim_code + '\n    window.__timelines["scene-4"] = tl;')
    p.write_text(txt, encoding="utf-8")
    print("Patched scene-4.html")


if __name__ == "__main__":
    patch_scene3()
    patch_scene4()
