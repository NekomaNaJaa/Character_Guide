import re
from pathlib import Path

CHARS_DIR = Path(r"d:\Story Plan\characters")
COMP_DIR = Path(r"d:\Story Plan\cx-customix-ep2\work\episode2-hyperframes\compositions")


def load_front_arm_svg(name: str, prop_arm_l: str = "", prop_arm_r: str = "", custom_arm_r: str = "") -> str:
    raw = (CHARS_DIR / f"{name}.svg").read_text(encoding="utf-8")
    # Make SVG overflow visible so raised arms & props NEVER clip at viewBox edges
    raw = re.sub(
        r'<svg\s+viewBox="([^"]+)"[^>]*>',
        r'<svg class="char-img" style="overflow:visible;" viewBox="\1" xmlns="http://www.w3.org/2000/svg">',
        raw, count=1,
    )

    # Extract Left Arm wrapper (<g transform="..."> <g id="<name>-arm-l">...</g> </g>) and move it IN FRONT of torso/head
    arm_l_pat = re.compile(
        rf'\s*<!--[^>]*Left Arm[^>]*-->\s*<g transform="[^"]+">\s*<g id="{name}-arm-l">.*?</g>\s*</g>',
        re.DOTALL,
    )
    m_l = arm_l_pat.search(raw)
    if m_l:
        arm_l_block = m_l.group(0)
        raw = raw[:m_l.start()] + raw[m_l.end():]
        if prop_arm_l:
            arm_l_block = re.sub(
                rf'(<g id="{name}-arm-l">.*?)(\s*</g>)',
                lambda m: m.group(1) + "\n" + prop_arm_l + m.group(2),
                arm_l_block, count=1, flags=re.DOTALL,
            )
        # Insert Left Arm right before closing </g> of main character group (so it renders IN FRONT of torso!)
        idx = raw.rfind("</g>")
        raw = raw[:idx] + arm_l_block + "\n  " + raw[idx:]

    if custom_arm_r:
        arm_r_pat = re.compile(
            rf'(<g id="{name}-arm-r">).*?(</g>)',
            re.DOTALL,
        )
        raw = arm_r_pat.sub(lambda m: m.group(1) + "\n" + custom_arm_r + "\n      " + m.group(2), raw, count=1)
    elif prop_arm_r:
        raw = re.sub(
            rf'(<g id="{name}-arm-r">.*?)(\s*</g>)',
            lambda m: m.group(1) + "\n" + prop_arm_r + m.group(2),
            raw, count=1, flags=re.DOTALL,
        )
    return raw


# Arm (CTO) bent right arm holding smartphone pressed directly against his right ear!
# Shoulder is at (108, -14); right ear is at (118, -158) -> ear relative to shoulder is (10, -144)
ARM_BENT_PHONE_ARM = '''        <!-- Bent Sleeve & Forearm reaching straight to Arm's right ear -->
        <path d="M0,0 Q42,-26 44,-68" fill="none" stroke="#f8fafc" stroke-width="44" stroke-linecap="round" />
        <path d="M0,0 Q42,-26 44,-68" fill="none" stroke="#1b2230" stroke-width="8" stroke-linecap="round" opacity="0" />
        <path d="M0,0 Q48,-24 46,-70 Q44,-104 20,-132" fill="none" stroke="#1b2230" stroke-width="46" stroke-linecap="round" stroke-linejoin="round" />
        <path d="M0,0 Q48,-24 46,-70" fill="none" stroke="#f8fafc" stroke-width="32" stroke-linecap="round" />
        <path d="M46,-70 Q44,-104 20,-132" fill="none" stroke="#eebe99" stroke-width="30" stroke-linecap="round" />
        <!-- Smartphone pressed right at ear -->
        <g transform="translate(10, -142) rotate(-14)">
          <rect x="-13" y="-28" width="26" height="54" rx="6" fill="#0f172a" stroke="#1b2230" stroke-width="5" />
          <rect x="-8" y="-21" width="16" height="38" rx="2" fill="#38bdf8" />
        </g>
        <!-- Hand holding phone at ear -->
        <circle cx="22" cy="-134" r="20" fill="#eebe99" stroke="#1b2230" stroke-width="7" />
        <!-- Call signal waves beside ear -->
        <path id="arm-call-wave" d="M38,-168 Q52,-154 44,-136 M52,-176 Q70,-156 60,-130" fill="none" stroke="#0284c7" stroke-width="5" stroke-linecap="round" />'''

PROP_CLIPBOARD = '''        <g transform="translate(14, 96) rotate(-12)">
          <rect x="-26" y="-34" width="52" height="68" rx="8" fill="#f8fafc" stroke="#1b2230" stroke-width="5" />
          <rect x="-13" y="-40" width="26" height="11" rx="4" fill="#0284c7" stroke="#1b2230" stroke-width="4" />
          <line x1="-14" y1="-10" x2="14" y2="-10" stroke="#0f766e" stroke-width="5" stroke-linecap="round" />
          <line x1="-14" y1="6" x2="10" y2="6" stroke="#64748b" stroke-width="5" stroke-linecap="round" />
          <line x1="-14" y1="22" x2="12" y2="22" stroke="#64748b" stroke-width="5" stroke-linecap="round" />
        </g>'''

PROP_COFFEE_MUG = '''        <g transform="translate(12, 98) rotate(8)">
          <rect x="-18" y="-18" width="36" height="38" rx="8" fill="#fef3c7" stroke="#1b2230" stroke-width="5" />
          <path d="M18,-10 Q30,-10 30,2 Q30,14 18,14" fill="none" stroke="#1b2230" stroke-width="5" />
          <path d="M-6,-26 Q-2,-34 -6,-42 M6,-26 Q10,-34 6,-42" fill="none" stroke="#64748b" stroke-width="4" stroke-linecap="round" />
        </g>'''

PROP_TABLET_UI = '''        <g transform="translate(16, 94) rotate(-8)">
          <rect x="-30" y="-22" width="60" height="44" rx="8" fill="#0f172a" stroke="#1b2230" stroke-width="5" />
          <rect x="-23" y="-15" width="46" height="30" rx="4" fill="#fef3c7" />
          <rect x="-16" y="-9" width="32" height="9" rx="3" fill="#0284c7" />
          <rect x="-16" y="4" width="22" height="7" rx="3" fill="#16a34a" />
        </g>'''

PROP_LAPTOP = '''        <g transform="translate(16, 94) rotate(-6)">
          <rect x="-32" y="-24" width="64" height="42" rx="7" fill="#1e293b" stroke="#1b2230" stroke-width="5" />
          <line x1="-20" y1="-10" x2="10" y2="-10" stroke="#22d3ee" stroke-width="4" stroke-linecap="round" />
          <line x1="-20" y1="0" x2="18" y2="0" stroke="#4ade80" stroke-width="4" stroke-linecap="round" />
          <line x1="-20" y1="10" x2="6" y2="10" stroke="#fde047" stroke-width="4" stroke-linecap="round" />
        </g>'''

PROP_QA_PHONE = '''        <g transform="translate(-8, 96) rotate(12)">
          <rect x="-15" y="-24" width="30" height="48" rx="7" fill="#0f172a" stroke="#1b2230" stroke-width="5" />
          <rect x="-10" y="-17" width="20" height="32" rx="3" fill="#dcfce7" />
          <path d="M-5,-2 L-1,4 L7,-6" fill="none" stroke="#16a34a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" />
        </g>'''

PROP_QA_CHECK = '''        <g transform="translate(14, 94) rotate(-8)">
          <rect x="-24" y="-32" width="48" height="64" rx="8" fill="#ffffff" stroke="#1b2230" stroke-width="5" />
          <path d="M-14,-12 L-9,-7 L-1,-16" fill="none" stroke="#16a34a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" />
          <line x1="4" y1="-11" x2="15" y2="-11" stroke="#334155" stroke-width="4.5" stroke-linecap="round" />
          <path d="M-14,5 L-9,10 L-1,1" fill="none" stroke="#16a34a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" />
          <line x1="4" y1="6" x2="15" y2="6" stroke="#334155" stroke-width="4.5" stroke-linecap="round" />
        </g>'''

PROP_DEVOPS_TAB = '''        <g transform="translate(14, 94) rotate(-8)">
          <rect x="-30" y="-22" width="60" height="44" rx="8" fill="#0f172a" stroke="#1b2230" stroke-width="5" />
          <circle cx="-12" cy="0" r="8" fill="#4ade80" />
          <line x1="2" y1="-6" x2="20" y2="-6" stroke="#a78bfa" stroke-width="5" stroke-linecap="round" />
          <line x1="2" y1="6" x2="14" y2="6" stroke="#22d3ee" stroke-width="5" stroke-linecap="round" />
        </g>'''


def replace_char_div(txt: str, div_id: str, new_svg: str) -> str:
    pat = re.compile(rf'(<div id="{div_id}"[^>]*>)\s*<svg.*?</svg>(\s*</div>)', re.DOTALL)
    res, n = pat.subn(lambda m: m.group(1) + "\n" + new_svg + m.group(2), txt, count=1)
    assert n == 1, f"Failed to replace {div_id}"
    return res


def replace_char_box_by_comment(txt: str, char_name: str, new_svg: str) -> str:
    pat = re.compile(rf'<svg class="char-img"[^>]*>\s*<!-- {char_name.upper()} .*?</svg>', re.DOTALL)
    res, n = pat.subn(lambda m: new_svg, txt, count=1)
    assert n == 1, f"Failed to replace {char_name}"
    return res


def fix_scene3():
    p = COMP_DIR / "scene-3.html"
    txt = p.read_text(encoding="utf-8")

    # Ensure char-slot & golf-walk allow overflow
    txt = txt.replace(".char-slot {", ".char-slot {\n      overflow: visible;")
    txt = txt.replace(".golf-walk {", ".golf-walk {\n      overflow: visible;")

    txt = replace_char_div(txt, "s3-tuk", load_front_arm_svg("tuk", prop_arm_l=PROP_CLIPBOARD))
    txt = replace_char_div(txt, "s3-arm", load_front_arm_svg("arm", custom_arm_r=ARM_BENT_PHONE_ARM))
    txt = replace_char_div(txt, "s3-champ", load_front_arm_svg("champ", prop_arm_l=PROP_COFFEE_MUG))

    # Replace Scene 3 character animations with clean natural poses
    old_anim_pat = re.compile(r'// Character working animations in Scene 3.*?window\.__timelines\["scene-3"\] = tl;', re.DOTALL)
    new_anim = '''// Character working animations in Scene 3
    // Tuk (COO): holding clipboard IN FRONT of her & tapping/checking items
    tl.fromTo("#tuk-arm-l", { rotation: -22, svgOrigin: "0 0" }, { rotation: -30, svgOrigin: "0 0", duration: 0.75, repeat: 10, yoyo: true, ease: "sine.inOut" }, 0.2);
    tl.fromTo("#tuk-arm-r", { rotation: 24, svgOrigin: "0 0" }, { rotation: 42, svgOrigin: "0 0", duration: 0.55, repeat: 13, yoyo: true, ease: "sine.inOut" }, 0.3);
    tl.fromTo("#tuk-head", { rotation: -3, svgOrigin: "0 90" }, { rotation: 4, svgOrigin: "0 90", duration: 0.85, repeat: 9, yoyo: true, ease: "sine.inOut" }, 0.2);

    // Arm (CTO): phone pressed right against his right ear + pulsing call waves + thoughtful nod
    tl.fromTo("#arm-arm-r", { rotation: -3, svgOrigin: "0 0" }, { rotation: 4, svgOrigin: "0 0", duration: 0.75, repeat: 8, yoyo: true, ease: "sine.inOut" }, 2.2);
    tl.fromTo("#arm-call-wave", { opacity: 0.25 }, { opacity: 1, duration: 0.4, repeat: 16, yoyo: true, ease: "sine.inOut" }, 2.2);
    tl.fromTo("#arm-arm-l", { rotation: -8, svgOrigin: "0 0" }, { rotation: -24, svgOrigin: "0 0", duration: 0.65, repeat: 9, yoyo: true, ease: "sine.inOut" }, 2.3);
    tl.fromTo("#arm-head", { rotation: -4, svgOrigin: "0 90" }, { rotation: 5, svgOrigin: "0 90", duration: 0.6, repeat: 10, yoyo: true, ease: "sine.inOut" }, 2.2);

    // Champ (HOE): holding coffee mug IN FRONT + gesturing enthusiastically with right hand
    tl.fromTo("#champ-arm-l", { rotation: -18, svgOrigin: "0 0" }, { rotation: -28, svgOrigin: "0 0", duration: 0.8, repeat: 5, yoyo: true, ease: "sine.inOut" }, 5.1);
    tl.fromTo("#champ-arm-r", { rotation: -20, svgOrigin: "0 0" }, { rotation: -52, svgOrigin: "0 0", duration: 0.48, repeat: 8, yoyo: true, ease: "sine.inOut" }, 5.2);
    tl.fromTo("#champ-head", { rotation: -4, svgOrigin: "0 90" }, { rotation: 4, svgOrigin: "0 90", duration: 0.65, repeat: 6, yoyo: true, ease: "sine.inOut" }, 5.1);

    window.__timelines["scene-3"] = tl;'''
    txt, n = old_anim_pat.subn(new_anim, txt, count=1)
    assert n == 1, "Failed to update scene-3 anim"
    p.write_text(txt, encoding="utf-8")
    print("Fixed scene-3.html")


def fix_scene4():
    p = COMP_DIR / "scene-4.html"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace(".char-box {", ".char-box {\n      overflow: visible;")

    txt = replace_char_box_by_comment(txt, "PETCH", load_front_arm_svg("petch", prop_arm_l=PROP_TABLET_UI))
    txt = replace_char_box_by_comment(txt, "ART", load_front_arm_svg("art", prop_arm_l=PROP_LAPTOP))
    txt = replace_char_box_by_comment(txt, "PER", load_front_arm_svg("per"))
    txt = replace_char_box_by_comment(txt, "IS", load_front_arm_svg("is", prop_arm_r=PROP_QA_PHONE))
    txt = replace_char_box_by_comment(txt, "OWEN", load_front_arm_svg("owen", prop_arm_l=PROP_QA_CHECK))
    txt = replace_char_box_by_comment(txt, "GEORGE", load_front_arm_svg("george", prop_arm_l=PROP_DEVOPS_TAB))

    p.write_text(txt, encoding="utf-8")
    print("Fixed scene-4.html")


if __name__ == "__main__":
    fix_scene3()
    fix_scene4()
