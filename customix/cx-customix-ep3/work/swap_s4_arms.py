from pathlib import Path

p = Path(r"d:\Story Plan\cx-customix-ep3\work\episode3-hyperframes\compositions\scene-4.html")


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


txt = p.read_text(encoding="utf-8")
l_s, l_e, l_g = find_group(txt, '<g transform="translate(-68, -22)">')
r_s, r_e, r_g = find_group(txt, '<g transform="translate(68, -22)">')
assert "golf-arm-l" in l_g and "golf-arm-r" in r_g and l_s < r_s
p.write_text(txt[:l_s] + r_g + txt[l_e:r_s] + l_g + txt[r_e:], encoding="utf-8")
print("Swapped Golf arms in scene-4.html: arm-l in front, arm-r in back")
