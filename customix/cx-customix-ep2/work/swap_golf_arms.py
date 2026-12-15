import re
from pathlib import Path

p = Path(r"d:\Story Plan\cx-customix-ep2\work\episode2-hyperframes\compositions\scene-1.html")
txt = p.read_text(encoding="utf-8")
pat_r = re.compile(r'(<g transform="translate\(68, -22\)">\s*<g id="golf-arm-r">.*?</g>\s*</g>)', re.DOTALL)
pat_l = re.compile(r'(<g transform="translate\(-68, -22\)">\s*<g id="golf-arm-l">.*?</g>\s*</g>)', re.DOTALL)
mr, ml = pat_r.search(txt), pat_l.search(txt)
assert mr and ml and mr.start() < ml.start()
new_txt = txt[:mr.start()] + ml.group(1) + txt[mr.end():ml.start()] + mr.group(1) + txt[ml.end():]
p.write_text(new_txt, encoding="utf-8")
print("Restored scene-1 Golf arms: arm-l behind, arm-r in front")
