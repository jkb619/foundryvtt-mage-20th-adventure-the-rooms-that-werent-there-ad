import json, re, html, difflib, sys, os
# analyze.py is loaded from <RTWT_WORK>/docx, as before (RTWT_WORK defaults to dev/work in the repo).
sys.path.insert(0, os.path.join(os.environ.get('RTWT_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'dev', 'work')), 'docx'))
import analyze
from analyze import docx_paras, pdf_paras, S

def plain(h): return html.unescape(re.sub(r'<[^>]+>', '', h))
def nchars(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-').replace('−', '-')
    return [(c, i) for i, c in enumerate(s.lower()) if c.isalnum()]

tree, D = docx_paras(S + '/docx/orig/word/document.xml')
P = pdf_paras()
# build pdf stream
stream = ''; owner = []  # per normalized char -> (pdf para idx, original char idx)
ptext = []
for j, p in enumerate(P):
    t = plain(p['html']); ptext.append(t)
    for c, i in nchars(t):
        stream += c; owner.append((j, i))
covered = [False] * len(stream)
dres = []
pos_hint = 0
for k, d in enumerate(D):
    n = ''.join(c for c, _ in nchars(d['text']))
    if len(n) < 4: dres.append(None); continue
    at = stream.find(n, max(0, pos_hint - 3000))
    if at < 0: at = stream.find(n)
    if at >= 0:
        for x in range(at, at + len(n)): covered[x] = True
        dres.append(at); pos_hint = at + len(n)
    else:
        dres.append(-1)
# uncovered runs
runs = []; x = 0
while x < len(stream):
    if not covered[x]:
        y = x
        while y < len(stream) and not covered[y]: y += 1
        if y - x >= 12: runs.append((x, y))
        x = y
    else: x += 1
out = []
for a, b in runs:
    j0, i0 = owner[a]; j1, i1 = owner[b - 1]
    txt = ptext[j0][i0:i1 + 1] if j0 == j1 else ptext[j0][i0:] + ' ⏎ ' + ptext[j1][:i1 + 1]
    # find preceding docx para that is covered right before a
    prev = None
    for k, at in enumerate(dres):
        if at is not None and at >= 0 and at < a: prev = k
    out.append({'a': a, 'pdf_para': j0, 'page': P[j0]['page'], 'kind': P[j0]['k'], 'after_docx': prev, 'after_text': D[prev]['text'][-80:] if prev is not None else '', 'text': txt})
json.dump(out, open(S + '/docx/uncovered.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
miss = [(k, D[k]) for k, at in enumerate(dres) if at == -1]
json.dump([{'k': k, 'style': d['style'], 'ctx': d['ctx'], 'text': d['text']} for k, d in miss], open(S + '/docx/docx_notfound.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('uncovered runs', len(out), 'chars', sum(b - a for a, b in runs), 'docx not found', len(miss))
