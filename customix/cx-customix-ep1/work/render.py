from html import escape
from pathlib import Path
pages = []
for n, block in enumerate(Path('work/storyboard.txt').read_text().strip().split('\n\n'), 1):
    heading, *lines = block.splitlines()
    title, length = heading.split('|')
    rows, notes = [], []
    for line in lines:
        fields = [escape(x) for x in line.split('|')]
        if line.startswith('!'):
            notes.append(f'<p><b>{fields[0][1:]}</b> {fields[1]}</p>')
        else:
            rows.append('<tr>' + ''.join(f'<td>{value}</td>' for value in fields) + '</tr>')
    pages.append(f'''<section><header><span>Customix</span><span>สตอรีบอร์ดแอนิเมชัน</span></header>
    <div class="meta">ตอนที่ {n} / 3 &nbsp; • &nbsp; ประมาณ {length} วินาที</div>
    <h1>{escape(title)}</h1><table><colgroup><col style="width:10%"><col style="width:32%"><col style="width:58%"></colgroup>
    <thead><tr><th>วินาที</th><th>ภาพแอนิเมชัน</th><th>บทพูดคุณกอล์ฟ</th></tr></thead>
    <tbody>{''.join(rows)}</tbody></table><aside>{''.join(notes)}</aside>
    <footer><a href="https://customix.co/">customix.co</a><span>{n} / 3</span></footer></section>''')
Path('work/storyboard.html').write_text('''<!doctype html><html lang="th"><meta charset="utf-8"><title>สตอรีบอร์ดแอนิเมชัน Customix</title><style>
@page{size:A4;margin:15mm 15mm 13mm}*{box-sizing:border-box}body{margin:0;font:11.2pt/1.46 "Sukhumvit Set","Thonburi",sans-serif;color:#192a37}
section{break-after:page;min-height:267mm;display:flex;flex-direction:column}section:last-child{break-after:auto}
header,footer{display:flex;justify-content:space-between;color:#315565}header{align-items:center;border-bottom:2px solid #176d78;padding-bottom:8px;font-size:11pt}
header span:first-child{font-size:21pt;font-weight:700;color:#123f4a}.meta{margin-top:18px;color:#176d78;font-weight:bold}h1{font-size:25pt;line-height:1.15;margin:6px 0 18px}
table{width:100%;border-collapse:collapse;table-layout:fixed}th{text-align:left;color:white;background:#164652;padding:8px 10px}
td{vertical-align:top;padding:10px;border-bottom:1px solid #d6e2e4;overflow-wrap:break-word}td:first-child{color:#17616c;font-weight:bold;white-space:nowrap}
tr:nth-child(even){background:#f0f6f6}aside{margin-top:14px;padding:3px 13px;background:#edf5f4;border-left:3px solid #237d81}aside p{margin:7px 0}
footer{margin-top:auto;padding-top:12px;font-size:10pt}a{color:inherit}tr{break-inside:avoid}
</style><body>''' + ''.join(pages) + '</body></html>')
