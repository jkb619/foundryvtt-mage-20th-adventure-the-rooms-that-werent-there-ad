import sys,pdfplumber,json,re
pdf=pdfplumber.open(sys.argv[1]); out=[]
for pn,p in enumerate(pdf.pages):
    words=p.extract_words(extra_attrs=['fontname','size'],keep_blank_chars=False,use_text_flow=False,x_tolerance=1.5)
    lines={}
    for w in words:
        if w['top']>745: continue  # footer
        col = 'F' if (w['x0']<312 and w['x1']>325) else ('L' if w['x0']<312 else 'R')
        key=(col,round(w['top']/2))
        lines.setdefault(key,[]).append(w)
    L=[]
    for (col,t),ws in lines.items():
        ws.sort(key=lambda w:w['x0'])
        txt=' '.join(w['text'] for w in ws)
        L.append({'col':col,'top':min(w['top'] for w in ws),'x0':ws[0]['x0'],'x1':ws[-1]['x1'],'font':ws[0]['fontname'].split('+')[-1],'size':round(ws[0]['size'],1),'t':txt,'page':pn+1})
    # merge col 'F' lines that are actually in one column? keep
    L.sort(key=lambda l:(l['top']))
    # bands split by F lines
    bands=[];cur=[]
    for l in L:
        if l['col']=='F':
            if cur: bands.append(cur); cur=[]
            bands.append([l])
        else: cur.append(l)
    if cur: bands.append(cur)
    for b in bands:
        b.sort(key=lambda l:({'F':0,'L':1,'R':2}[l['col']],l['top']))
        out.extend(b)
json.dump(out,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False)
print(len(out))
