import re, json, sys, html
src=sys.argv[1]; out=sys.argv[2]
d=open(src,encoding='utf-8').read()
d=re.sub(r'<mc:Fallback>.*?</mc:Fallback>','',d,flags=re.S)
body=d[d.find('<w:body>')+8:d.rfind('</w:body>')]
def runs_text(x):
    # keep bold/italic
    outp=[]
    for r in re.findall(r'<w:r[ >].*?</w:r>',x,flags=re.S):
        if '<w:drawing' in r and '<w:t' not in r: continue
        t=''.join(re.findall(r'<w:t(?: [^>]*)?>(.*?)</w:t>',r,flags=re.S))
        t=t.replace('</w:t>','')
        if '<w:tab/>' in r and not t: t=' '
        if not t: continue
        b=re.search(r'<w:b(?: w:val="(?:1|true)")?/>',r) is not None
        i=re.search(r'<w:i(?: w:val="(?:1|true)")?/>',r) is not None
        outp.append((t,b,i))
    # merge
    s=''
    for t,b,i in outp:
        tt=t
        if b: tt='<strong>'+tt+'</strong>'
        if i: tt='<em>'+tt+'</em>'
        s+=tt
    s=s.replace('</strong><strong>','').replace('</em><em>','')
    return s
def plain(s): return re.sub(r'<[^>]+>','',s)
blocks=[]
def para(p):
    # textboxes
    for tb in re.findall(r'<w:txbxContent>(.*?)</w:txbxContent>',p,flags=re.S):
        for q in re.findall(r'<w:p[ >].*?</w:p>',tb,flags=re.S):
            para(q)
    p2=re.sub(r'<w:txbxContent>.*?</w:txbxContent>','',p,flags=re.S)
    m=re.search(r'<w:pStyle w:val="([^"]+)"',p2); st=m.group(1) if m else 'none'
    imgs=re.findall(r'r:embed="(rId\d+)"',p2)
    for im in imgs: blocks.append({'k':'img','rid':im})
    t=runs_text(p2).strip()
    if t: blocks.append({'k':st,'t':t})
pos=0
for m in re.finditer(r'<w:tbl>.*?</w:tbl>|<w:p[ >].*?</w:p>',body,flags=re.S):
    x=m.group(0)
    if x.startswith('<w:tbl>'):
        rows=[]
        for tr in re.findall(r'<w:tr[ >].*?</w:tr>',x,flags=re.S):
            cells=[]
            for tc in re.findall(r'<w:tc>.*?</w:tc>',tr,flags=re.S):
                ps=[runs_text(q).strip() for q in re.findall(r'<w:p[ >].*?</w:p>',tc,flags=re.S)]
                cells.append('<br>'.join([q for q in ps if q]))
            rows.append(cells)
        blocks.append({'k':'table','rows':rows})
    else:
        para(x)
json.dump(blocks,open(out,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(blocks))
