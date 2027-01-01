"""Regenerate the illustrative dataset and figure. All inputs are synthetic."""
import csv
from timing import compare

rows = []
for i in range(120):
    a = (i + 1) * 100_000_000
    gap = ((i * 37) % 21 - 6) * 250_000
    if i % 15 == 0:
        gap = -8_000_000
    if i % 19 == 0:
        gap = 12_000_000
    for source, stamp in [("A", a), ("B", a + gap)]:
        if (source == "A" and i in [10,55]) or (source == "B" and i in [7,44,77]):
            continue
        rows.append(dict(source=source, event_id=f"e{i:03}", received_ns=stamp))
        if source == "A" and i % 17 == 0:
            rows.append(dict(source=source, event_id=f"e{i:03}", received_ns=stamp+20000000))
with open("example.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=rows[0])
    w.writeheader()
    w.writerows(rows)

m, gaps = compare(rows)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 320" font-family="Arial,sans-serif">',
       '<rect width="900" height="320" rx="14" fill="#102239"/>']
def label(x,y,value,size=15,color="#d9e6f1"):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}">{value}</text>')
label(34,39,"Paired arrival times",24)
label(619,38,"SYNTHETIC   /   115 PAIRS",15,"#8ddcd8")
label(34,69,"Events sorted by arrival difference (B − A), milliseconds")
for v in [-8,0,4,8,12]:
    y=189-v*8
    label(30,y+5,v)
    svg.append(f'<path d="M60 {y}H864" stroke="#435975"/>')
for i,g in enumerate(gaps):
    color="#ffb078" if g<0 else "#57d3c9" if g>0 else "#eee"
    svg.append(f'<rect x="{61+7*i}" y="{min(189,189-8*g)}" width="5" height="{max(2,abs(g*8))}" fill="{color}"/>')
label(35,294,f'B earlier   {m["b_first"]}',17,"#ffb078")
label(224,294,f'Ties   {m["ties"]}',17)
label(363,294,f'A earlier   {m["a_first"]}',17,"#57d3c9")
label(659,294,f'Median   {m["median_ms"]} ms',17)
with open("timing.svg","w",encoding="utf-8") as f:
    f.write("\n".join(svg+["</svg>"]))
