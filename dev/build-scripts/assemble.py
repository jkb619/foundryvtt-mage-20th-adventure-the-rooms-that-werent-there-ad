import json,re,sys
B=json.load(open(sys.argv[1],encoding='utf-8'))
B=[b for b in B if b['page']>=5]
FOOT=re.compile(r"^(A Mage: The Ascension Adventure \d+|\d+|The Rooms That Weren't There|\d+ The Rooms That Weren't There)$")
B=[b for b in B if not (b['k']=='line' and b['style']=='small' and FOOT.match(b['raw'].strip()))]

B=[b for b in B if not (b['k']=='line' and b['raw'].strip() in ('·','· ·','•'))] if False else B
out=[]  # blocks: {'k':'h1'..,'t'} {'k':'p','style','t','bullet'} {'k':'table'}
HEAD=('chapter','h1','h2','h3')
cur=None
def flush():
    global cur
    if cur: out.append(cur); cur=None
pending_bullet=False
prev=None
for b in B:
    if b['k']=='table':
        flush(); out.append({'k':'table','rows':b['rows'],'page':b['page']}); prev=None; continue
    st=b['style']; t=b['t'].strip(); raw=b['raw'].strip()
    if st=='caption':
        flush(); out.append({'k':'caption','t':raw,'page':b['page']}); prev=None; continue
    if st=='inherit':
        if cur and cur['k']=='p':
            cur['t']+=' '+t; continue
        st='p'
    if raw in ('•','·'):
        pending_bullet=True; continue
    if st in HEAD:
        if cur and cur['k']==st and prev is not None and prev['page']==b['page'] and abs(b['top']-prev['top'])<40:
            cur['t']+=' '+t; prev=b; continue
        flush(); cur={'k':st,'t':t,'page':b['page']}; prev=b; continue
    if st=='small': st='p'
    bullet=False
    if raw.startswith('•') or pending_bullet:
        bullet=True; t=re.sub(r'^•\s*','',t); pending_bullet=False
    newp=True
    if cur and cur['k']=='p' and cur['style']==st and prev is not None and not bullet:
        samecol = prev['page']==b['page'] and prev['col']==b['col']
        if samecol:
            gap=b['top']-prev['top']
            if st=='stat':
                newp = bool(re.match(r'^(<strong>)?[A-Z][A-Za-z\- ]{1,20}:',t)) or gap>16 or gap<0
            else:
                lim = 16 if cur.get('bullet') else 5
                newp = gap>17 or gap<0 or (b['x0']>prev['x0']+lim)
        else:
            newp = (b['x0']>prev['x0']+(16 if cur.get('bullet') else 5) and b['col']==prev['col'])
            # page/col flow: continue unless indented relative to typical margin
            if not newp and t[:1].isupper() and cur['t'].rstrip().endswith(('.', ':', '”','?','!')) and st!='box':
                newp=False
    if newp:
        flush(); cur={'k':'p','style':st,'t':t,'bullet':bullet,'page':b['page']}
    else:
        if cur['t'].endswith('-') and t[:1].islower(): cur['t']=cur['t'][:-1]+t
        else: cur['t']+=' '+t
    prev=b
flush()
json.dump(out,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(out))
