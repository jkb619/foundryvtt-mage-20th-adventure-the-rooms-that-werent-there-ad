import json, re, difflib, os
from lxml import etree
_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.normpath(os.path.join(_HERE, '..', '..', '..'))  # the module repo
# Working folder for intermediate files (set RTWT_WORK to override).
S = os.environ.get('RTWT_WORK', os.path.join(_REPO, 'dev', 'work'))
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W, 'mc': 'http://schemas.openxmlformats.org/markup-compatibility/2006'}
def q(t): return '{%s}%s' % (W, t)

def norm(s):
    s = re.sub(r'<[^>]+>', '', s)
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-').replace('−', '-')
    return re.sub(r'[^a-z0-9]', '', s.lower())

def docx_paras(path):
    tree = etree.parse(path)
    body = tree.getroot().find(q('body'))
    out = []
    for p in body.iter(q('p')):
        # skip paragraphs inside mc:Fallback
        anc = p.getparent(); fb = False; ctx = 'body'
        while anc is not None:
            if anc.tag == '{%s}Fallback' % NS['mc']: fb = True; break
            if anc.tag == q('txbxContent'): ctx = 'txbx'
            elif anc.tag == q('tc') and ctx == 'body': ctx = 'table'
            anc = anc.getparent()
        if fb: continue
        # direct text of this paragraph only (exclude nested txbx paragraphs)
        txt = ''
        for t in p.iter(q('t')):
            a = t.getparent(); inner = False
            while a is not None and a is not p:
                if a.tag == q('txbxContent'): inner = True; break
                a = a.getparent()
            if not inner: txt += t.text or ''
        st = p.find('w:pPr/w:pStyle', NS)
        out.append({'el': p, 'text': txt, 'n': norm(txt), 'style': st.get(q('val')) if st is not None else 'none', 'ctx': ctx})
    return tree, out

def pdf_paras():
    A = json.load(open(S + '/build/assembled.json', encoding='utf-8'))
    out = []
    for i, b in enumerate(A):
        if b['k'] == 'table':
            for r in b['rows']:
                for c in r:
                    for part in c.split('<br>'):
                        if norm(part): out.append({'k': 'cell', 'html': part, 'n': norm(part), 'page': b['page'], 'src': i})
        elif b['k'] in ('caption',): out.append({'k': 'caption', 'html': b['t'], 'n': norm(b['t']), 'page': b['page'], 'src': i})
        else:
            out.append({'k': b['k'], 'style': b.get('style'), 'bullet': b.get('bullet'), 'html': b['t'], 'n': norm(b['t']), 'page': b['page'], 'src': i})
    return out

if __name__ == '__main__':
    tree, D = docx_paras(S + '/docx/orig/word/document.xml')
    Pp = pdf_paras()
    D = [d for d in D if d['n']]
    print('docx paras', len(D), 'pdf paras', len(Pp))
    pdf_all = ''.join(p['n'] for p in Pp); docx_all = ''.join(d['n'] for d in D)
    exact = sum(1 for d in D if d['n'] in pdf_all)
    print('docx paras whose text appears verbatim in pdf:', exact)
    pm = sum(1 for p in Pp if p['n'] in docx_all)
    print('pdf paras whose text appears verbatim in docx:', pm)
    miss = [p for p in Pp if p['n'] not in docx_all]
    from collections import Counter
    print(Counter(p['page'] for p in miss))
    json.dump([{'page': p['page'], 'k': p['k'], 't': re.sub(r'<[^>]+>', '', p['html'])} for p in miss], open(S + '/docx/pdf_missing.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    dm = [d for d in D if d['n'] not in pdf_all]
    json.dump([{'style': d['style'], 'ctx': d['ctx'], 't': d['text']} for d in dm], open(S + '/docx/docx_missing.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('docx-only paras', len(dm))
