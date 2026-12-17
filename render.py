style=['icu-labs', 'Droplet Scientific', 'Blood test records in four-hour intervals', 'Questions for a hospital data team', [0, 1, 2, 3, 4, 5], 'Hours after entry', 'The denominator changes as people leave intensive care. The two test columns overlap.', '#175567', 5]
import json, csv, html
from pathlib import Path
from html import escape as e
a=json.loads(Path('analysis.json').read_text())
with open('data.csv',newline='',encoding='utf-8') as f:
    headers,*records=list(csv.reader(f))
slug,company,heading,act,cols,search,caption,accent,metric=style
sources=a['source']
def anchor(label,url):
    return f'<a href="{e(url)}">{e(str(label))}</a>'
def cell(s):
    if s.isdecimal() and len(s)<7:return f'{int(s):,}'
    return s
def row(i,r):
    url=r[headers.index('Source URL')] if 'Source URL' in headers else sources[0][1]
    vals=[]
    for j,k in enumerate(cols):
        text=cell(r[k]) if j else r[k]
        if j==0 and 'Sheet column' not in headers and not r[0].startswith('GB-') and r[0]!=r[k]:text+=' · '+r[0]
        val=anchor(text,url) if (j==0 and 'Notice IDs' not in headers) or headers[k]=='Notice IDs' else e(text)
        css=' class="measure"' if k==metric else ''
        vals.append(f'<td{css}>{val}</td>')
    key=e(' '.join(x for x in r if not x.startswith('http')).lower())
    return f'<tr data-find="{key}"><td>{i}</td>'+''.join(vals)+'</tr>'
body=''.join(row(i,r) for i,r in enumerate(records,1))
th=''.join('<th scope="col">'+e(headers[x])+'</th>' for x in cols)
refs=' · '.join(anchor(n,u) for n,u in sources)
todo=''.join(f'<li>{e(q)}</li>' for q in a['actions'])
date='16 December 2026'
by='Prepared for '+company+' by Rounak Das, '+date
title=e(a['headline'])
css="""
*{box-sizing:border-box}body{font:17px/1.5 Georgia,serif;color:#232323;background:#fff;margin:0}main{max-width:1070px;padding:36px 32px 62px;margin:auto}header{border-top:4px solid var(--ink)}h1,h2{line-height:1.12;text-wrap:balance;font-weight:normal}h1{font-size:clamp(31px,4.4vw,52px);letter-spacing:-.032em;margin:22px 0 15px}h2{font-size:28px;margin:34px 0 12px;color:var(--ink)}.by{font-size:16px;color:#555;border-bottom:1px solid #ccc;padding-bottom:16px}.intro{font-size:21px;line-height:1.5;max-width:870px}ol{margin:12px 0;padding-left:26px;max-width:900px}li{padding:4px 0 5px 6px}li::marker,.measure{color:var(--ink);font-weight:bold}p{max-width:860px;margin:13px 0}a{color:var(--ink);text-decoration-thickness:1px;text-underline-offset:3px}.table{overflow:auto;max-height:68vh;border-top:2px solid var(--ink);border-bottom:1px solid #777}table{border-collapse:separate;border-spacing:0;width:100%;font-size:15px;line-height:1.35;font-variant-numeric:tabular-nums}th,td{text-align:right;vertical-align:top;border-bottom:1px solid #ddd;padding:12px 9px}th{background:#f7f7f7;position:sticky;top:0;font-size:14px;vertical-align:bottom}th:nth-child(2),td:nth-child(2){text-align:left;min-width:190px;max-width:350px}td:first-child{color:#666;width:36px}tr:hover td{background:#f6f6f6}form{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin:16px 0}input{color:#222;font:inherit;max-width:100%;width:300px;border:1px solid #aaa;padding:6px 10px}label,output,footer,.sub{color:#545454;font-size:15px}footer{margin-top:32px;padding-top:16px;border-top:1px solid #ccc}p,li,td{overflow-wrap:anywhere}td:not(:nth-child(2)),th:not(:nth-child(2)){min-width:65px}td:first-child,th:first-child{min-width:30px}
@media(max-width:620px){main{padding:18px 16px 36px}body{font-size:16px}.intro{font-size:18px}h2{font-size:24px}th,td{padding:10px 6px}td:nth-child(2),th:nth-child(2){min-width:150px}.table{margin-right:-10px}}
@media print{.table{max-height:none;overflow:visible}form{display:none}tr{break-inside:avoid}table{font-size:9pt}a{color:#111}}
"""
script="""const q=document.querySelector('input'), rows=[...document.querySelectorAll('tbody tr')];q.addEventListener('input',()=>{let n=0;const term=q.value.trim().toLowerCase();for(const r of rows){r.hidden=!r.dataset.find.includes(term);if(!r.hidden)n++}document.querySelector('output').textContent=n+' of '+rows.length+' rows'});"""
page=f'''<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>:root{{--ink:{accent}}}{css}</style></head><body><main><header><h1>{title}</h1><p class="by">{e(by)}</p></header>
<p class="intro">{e(a['summary'])}</p><h2>{e(act)}</h2><ol>{todo}</ol><h2>{e(heading)}</h2><p class="sub">{e(caption)} {e(a['sort'])}</p>
<form onsubmit="return false"><label for="q">Find</label><input id="q" type="search" placeholder="{e(search)}"><output>{len(records)} of {len(records)} rows</output></form><div class="table" role="region" tabindex="0" aria-label="{e(heading)}"><table><thead><tr><th scope="col">No.</th>{th}</tr></thead><tbody>{body}</tbody></table></div>
<p><a download href="data.csv">Download the cleaned CSV</a> · <a href="quality-report.txt">Quality report and ten sampled rows</a></p>
<h2>How the figures were calculated</h2><p>{e(a['method'])}</p><p>{e(a['scope'])}</p><p class="sub">Sources checked on {date}. {refs}</p>
<footer>Rounak Das is a second-year medical student at the University of Nottingham. He prepared this independent analysis from public records.</footer></main><script>{script}</script></body></html>'''
Path('index.html').write_text(page)
mdrefs='\n'.join('- ['+n+']('+url+')' for n,url in sources)
readme=f"""# {a['headline']}

{by}

{a['summary']}

## Data and checks

Pulled on {date}.

{mdrefs}

{a['method']}

{a['sort']}

{a['scope']}

## Reproduce the analysis

Use Python 3.12 and curl. In a new virtual environment run the following commands in this directory.

```sh
python -m pip install openpyxl==3.1.5
python analyse.py
python render.py
```

The first command installs the spreadsheet reader used for workbook sources. The analysis downloads public data into a local .cache directory. Use a fresh directory to check for source revisions. It writes data.csv, analysis.json and quality-report.txt, including ten rows sampled with seed 161226. The second script builds index.html. Open it directly in a browser. Data are embedded in the page and search works locally.

The published text reflects the dated extract. Check the findings, order and suggested follow-up questions before using a later release. Original data rights remain with the respective publishers.
"""
if slug=='lab-units':
    readme=readme.replace('openpyxl==3.1.5','pandas==2.2.3').replace('spreadsheet reader used for workbook sources','data reader for the CDC transport file')
else:
    readme=readme.replace('python -m pip install openpyxl==3.1.5\n','').replace('The first command installs the spreadsheet reader used for workbook sources. ','')
Path('README.md').write_text(readme)
