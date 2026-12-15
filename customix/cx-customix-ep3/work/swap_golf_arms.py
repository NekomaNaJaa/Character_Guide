import re
from pathlib import Path

COMP_DIR = Path(r"d:\Story Plan\cx-customix-ep3\work\episode3-hyperframes\compositions")

# For scenes where Golf walks left -> right: put golf-arm-l in front (after head) and golf-arm-r behind (before torso)
pat_l = re.compile(r'(<g transform="translate\(-68, -22\)">\s*<g id="golf-arm-l">.*?</g>\s*</g>)', re.DOTALL)
pat_r = re.compile(r'(<g transform="translate\(68, -22\)">\s*<g id="golf-arm-r">.*?</g>\s*</g>(?:\s*</g>)?)', re.DOTALL)

# Better: match exact <g transform="translate(68, -22)">...</g> with nested <g> support for scene-1's held paper
def find_group(txt: str, start_marker: str) -> tuple[int, int, str]:
    idx = txt.find(start_marker)
    assert idx != -1, f"Marker not found: {start_marker}"
    depth = 0
    i = idx
    while i < len(txt):
        if txt.startswith("<g", i) and (txt[i+2] in " >\n\r\t"):
            depth += 1
            i += 2
        elif txt.startswith("</g>", i):
            depth -= 1
            i += 4
            if depth == 0:
                return idx, i, txt[idx:i]
        else:
            i += 1
    raise RuntimeError(f"Unclosed group for {start_marker}")


for fname in ["scene-1.html", "scene-2.html", "scene-3.html", "scene-5.html"]:
    p = COMP_DIR / fname
    txt = p.read_text(encoding="utf-8")
    l_start, l_end, l_grp = find_group(txt, '<g transform="translate(-68, -22)">')
    r_start, r_end, r_grp = find_group(txt, '<g transform="translate(68, -22)">')
    assert l_start < r_start, f"Expected arm-l before arm-r in {fname}"
    new_txt = txt[:l_start] + r_grp + txt[l_end:r_start] + l_grp + txt[r_end:]
    p.write_text(new_txt, encoding="utf-8")
    print(f"Swapped Golf arms in {fname}: arm-l in front, arm-r in back")
