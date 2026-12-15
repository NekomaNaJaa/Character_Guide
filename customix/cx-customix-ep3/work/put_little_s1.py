import re
from pathlib import Path

SCENE1 = Path(r"d:\Story Plan\cx-customix-ep3\work\episode3-hyperframes\compositions\scene-1.html")
LITTLE = Path(r"d:\Story Plan\characters\little.svg")

txt = SCENE1.read_text(encoding="utf-8")
little_raw = LITTLE.read_text(encoding="utf-8")

# Adjust wrapper class & size in CSS so Little matches Golf's scale (0.94 of 360x648 -> 340x612)
txt = txt.replace(
    """.shopkeeper-wrap {
      position: absolute;
      left: 385px;
      top: 740px;
      width: 310px;
      height: 500px;
    }""",
    """.shopkeeper-wrap {
      position: absolute;
      left: 370px;
      top: 760px;
      width: 340px;
      height: 612px;
    }""",
    1,
)

# Inject #s1-owner-paper into Little's left-side hand (little-arm-l, facing Golf on the left!)
paper_group = """        <g id="s1-owner-paper" transform="translate(-18, 92) rotate(-10)">
          <rect x="-34" y="-42" width="68" height="84" rx="8" fill="#fef3c7" stroke="#0f172a" stroke-width="6" />
          <line x1="-20" y1="-16" x2="20" y2="-16" stroke="#92400e" stroke-width="5" />
          <line x1="-20" y1="6" x2="16" y2="6" stroke="#92400e" stroke-width="5" />
        </g>"""

little_raw = little_raw.replace(
    '<g id="little-arm-l">',
    '<g id="little-arm-l">\n' + paper_group,
    1,
)

# Make Little's SVG use id="s1-owner" class="shopkeeper-wrap"
little_raw = re.sub(
    r'<svg\s+viewBox="([^"]+)"[^>]*>',
    r'<svg id="s1-owner" class="shopkeeper-wrap" style="overflow:visible;" viewBox="\1" xmlns="http://www.w3.org/2000/svg">',
    little_raw,
    count=1,
)

# Replace old silhouette #s1-owner SVG
pat_owner = re.compile(r'<svg id="s1-owner" class="shopkeeper-wrap"[^>]*>.*?</svg>', re.DOTALL)
assert pat_owner.search(txt), "Could not find #s1-owner SVG in scene-1.html"
txt = pat_owner.sub(little_raw, txt, count=1)

SCENE1.write_text(txt, encoding="utf-8")
print("Replaced #s1-owner silhouette with Little holding paper in scene-1.html!")
