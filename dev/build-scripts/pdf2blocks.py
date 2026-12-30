import sys,pdfplumber,json,re,html
pdf=pdfplumber.open(sys.argv[1]); OUT=[]
GUT=303
def esc(s): return html.escape(s,quote=False)
def wfmt(w):
    f=w['fontname']; t=esc(w['text'])
    if 'Bold' in f: t='<strong>'+t+'</strong>'
    if 'Italic' in f: t='<em>'+t+'</em>'
    return t
def joinwords(ws):
    s=' '.join(wfmt(w) for w in ws)
    s=s.replace('</strong> <strong>',' ').replace('</em> <em>',' ')
    return s
def style(w):
    f=w['fontname'].split('+')[-1]; sz=round(w['size'],1)
    if f.startswith('Abbess'):
        if sz>=30: return 'chapter'
        if sz>=24: return 'h1'
        if sz>=18: return 'h2'
        if sz>=16: return 'h3'
        return 'small'
    if f.startswith('FuturaPT'): return 'box'
    if f.startswith('Noto') or f.startswith('Arial'): return 'inherit'
    if f.startswith('Goudy') and sz<=9: return 'caption'
    if f.startswith('Goudy') and sz<10.5: return 'stat'
    return 'p'
for pn,p in enumerate(pdf.pages):
    words=p.extract_words(extra_attrs=['fontname','size'],x_tolerance=1.5,keep_blank_chars=False)
    words=[w for w in words if w['top']<725]
    # tables
    tabs=p.find_tables()
    clusters=[]
    for t in tabs:
        x0,top,x1,bot=t.bbox
        for c in clusters:
            if abs(c['x0']-x0)<4 and abs(c['x1']-x1)<4 and top-c['bot']<60:
                c['bands'].append(t); c['bot']=bot; break
        else: clusters.append({'x0':x0,'x1':x1,'top':top,'bot':bot,'bands':[t]})
    tblocks=[]; used=set()
    for c in clusters:
        # column boundaries from widest-row band
        best=max(c['bands'],key=lambda t:len(t.rows[0].cells) if t.rows else 0)
        cols=sorted(set(round(cell[0]) for r in best.rows for cell in r.cells if cell))
        cols=[x for i,x in enumerate(cols) if i==0 or x-cols[i-1]>3]
        segs=[]
        bands=sorted(c['bands'],key=lambda t:t.bbox[1])
        prevbot=None
        for t in bands:
            for r in t.rows:
                if prevbot is not None and r.bbox[1]-prevbot>4: segs.append((prevbot,r.bbox[1]))
                segs.append((r.bbox[1],r.bbox[3])); prevbot=r.bbox[3]
        # trailing unshaded row
        below=[w for w in words if w['top']>=prevbot-1 and c['x0']-2<=w['x0']<=c['x1'] and w['top']<prevbot+60]
        below.sort(key=lambda w:w['top'])
        end=prevbot; last=prevbot
        for w in below:
            if w['top']-last>9 and w['top']>prevbot+3: break
            last=max(last,w['bottom']); end=last
        if end-prevbot>4: segs.append((prevbot,end+1))
        rows=[]
        for (a,b) in segs:
            ws=[w for w in words if a-1<=(w['top']+w['bottom'])/2<=b+1 and c['x0']-2<=w['x0']<=c['x1']+2]
            if not ws: continue
            cells=[[] for _ in cols]
            for w in ws:
                ci=max(i for i,x in enumerate(cols) if w['x0']>=x-3) if any(w['x0']>=x-3 for x in cols) else 0
                cells[ci].append(w); used.add(id(w))
            row=[]
            for cl in cells:
                cl.sort(key=lambda w:(round(w['top']/3),w['x0']))
                row.append(joinwords(cl))
            rows.append(row)
        if rows:
            side='F' if (c['x1']-c['x0'])>300 else ('L' if c['x0']<GUT else 'R')
            tblocks.append({'k':'table','rows':rows,'top':c['top'],'col':side,'page':pn+1})
    rest=[w for w in words if id(w) not in used]
    # cluster into lines by top tolerance
    rest.sort(key=lambda w:(w['top'],w['x0']))
    lines=[]
    for w in rest:
        for l in lines:
            if abs(l['top']-w['top'])<3.2 and (w['size']>12)==(l['ws'][0]['size']>12): l['ws'].append(w); break
        else: lines.append({'top':w['top'],'ws':[w]})
    segs=[]
    for l in lines:
        ws=sorted(l['ws'],key=lambda w:w['x0'])
        # split by gutter unless contiguous
        groups=[[ws[0]]]
        for w in ws[1:]:
            g=groups[-1][-1]
            if w['x0']-g['x1']>9 and g['x1']<GUT+6 and w['x0']>GUT-8: groups.append([w])
            else: groups[-1].append(w)
        for g in groups:
            x0=g[0]['x0']; x1=g[-1]['x1']
            col='F' if (x0<GUT-10 and x1>GUT+12) else ('L' if x0<GUT else 'R')
            segs.append({'col':col,'top':min(w['top'] for w in g),'x0':x0,'ws':g})
    # merge bullet glyph segs with following seg on same row
    items=[]
    for s in segs:
        txt=' '.join(w['text'] for w in s['ws'])
        s['t']=txt; s['style']=style(max(s['ws'],key=lambda w:len(w['text'])))
        items.append(s)
    # merge heading segments into groups
    heads=[s for s in items if s['style'] in ('chapter','h1')]
    heads.sort(key=lambda s:s['top'])
    groups=[]
    for h in heads:
        if groups and groups[-1][-1]['style']==h['style'] and h['top']-groups[-1][-1]['top']<34: groups[-1].append(h)
        else: groups.append([h])
    for g in groups:
        if len(g)<2: continue
        cols=set(x['col'] for x in g)
        Ls=[x['top'] for x in g if x['col']=='L']; Rs=[x['top'] for x in g if x['col']=='R']
        side_by_side=any(abs(a-b)<4 for a in Ls for b in Rs)
        Lx1=[x['ws'][-1]['x1'] for x in g if x['col']=='L']; Rx0=[x['x0'] for x in g if x['col']=='R']
        if Ls and Rs and not (min(Lx1)>GUT-45 and max(Rx0)<GUT+45): side_by_side=True
        if (len(cols)>1 or 'F' in cols) and not side_by_side:
            first=g[0]
            ws=[]
            for x in sorted(g,key=lambda x:(round(x['top']/3),x['x0'])): ws+=x['ws']
            first['ws']=ws; first['col']='F'; first['t']=' '.join(w['text'] for w in ws)
            for x in g[1:]: items.remove(x)
    items+= [dict(t,ws=[],x0=0) for t in tblocks]
    items.sort(key=lambda s:s['top'])
    bands=[];cur=[]
    for s in items:
        if s['col']=='F':
            if cur: bands.append(cur); cur=[]
            bands.append([s])
        else: cur.append(s)
    if cur: bands.append(cur)
    for b in bands:
        b.sort(key=lambda s:({'F':0,'L':1,'R':2}[s['col']],s['top'],s['x0']))
        for s in b:
            s['page']=pn+1
            if s.get('k')=='table': OUT.append({'k':'table','rows':s['rows'],'page':pn+1}); continue
            OUT.append({'k':'line','style':s['style'],'t':joinwords(s['ws']),'raw':s['t'],'x0':round(s['x0'],1),'top':round(s['top'],1),'col':s['col'],'page':pn+1})
json.dump(OUT,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False)
print(len(OUT))
