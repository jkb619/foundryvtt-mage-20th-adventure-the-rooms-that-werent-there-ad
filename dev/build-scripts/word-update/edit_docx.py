import copy, re, os, sys, html, json, shutil
from lxml import etree
from PIL import Image
_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.normpath(os.path.join(_HERE, '..', '..', '..'))  # the module repo
# Working folder for intermediate files (set RTWT_WORK to override).
S = os.environ.get('RTWT_WORK', os.path.join(_REPO, 'dev', 'work'))
SRC = S + '/docx/orig'
OUT = S + '/docx/work'
shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(SRC, OUT)
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
def q(t): return '{%s}%s' % (W, t)
MC_FB = '{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback'
tree = etree.parse(OUT + '/word/document.xml')
root = tree.getroot(); body = root.find(q('body'))
LOG = []

# ------------------------------------------------------------------ helpers
def ptext(p):
    out = ''
    for t in p.iter(q('t')):
        a = t.getparent(); inner = False
        while a is not None and a is not p:
            if a.tag in (q('txbxContent'), MC_FB): inner = True; break
            a = a.getparent()
        if not inner: out += t.text or ''
    return out
def pstyle(p):
    s = p.find(q('pPr') + '/' + q('pStyle')); return s.get(q('val')) if s is not None else None
def in_fallback(el):
    a = el.getparent()
    while a is not None:
        if a.tag == MC_FB: return True
        a = a.getparent()
    return False
def all_paras():
    return [p for p in body.iter(q('p')) if not in_fallback(p)]
def N(s):
    s = html.unescape(re.sub(r'<[^>]+>', '', s))
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-').replace('−', '-').replace('•', '')
    return re.sub(r'[^a-z0-9]', '', s.lower())
TOC_END = None
def find(sub, style=None, ctx=None, nth=0, after=None, starts=False):
    n = N(sub); hits = []
    for p in all_paras():
        t = N(ptext(p))
        if (t.startswith(n) if starts else n in t) and t:
            if style and pstyle(p) != style: continue
            if pstyle(p) in ('NoSpacing', '3nonindex') and not style: continue  # skip TOC entries
            hits.append(p)
    if after is not None:
        allp = all_paras(); ia = allp.index(after); hits = [h for h in hits if allp.index(h) > ia]
    if len(hits) <= nth: raise Exception(f'not found: {sub!r} (hits={len(hits)})')
    return hits[nth]
def top_level(el):
    """the body-level ancestor (p or tbl) of el"""
    while el.getparent() is not body: el = el.getparent()
    return el

def is_prefix_run(r):
    rs = r.find(q('rPr') + '/' + q('rStyle'))
    if rs is not None and rs.get(q('val')) == 'Dots': return True
    if r.find(q('tab')) is not None and r.find(q('t')) is None: return True
    t = r.find(q('t'))
    if t is not None and (t.text or '') in ('•', '\uf0b7'): return True
    return False

def base_rpr(p):
    for r in p.findall(q('r')):
        if is_prefix_run(r) or r.find(q('t')) is None: continue
        rp = r.find(q('rPr'))
        rp = copy.deepcopy(rp) if rp is not None else etree.SubElement(etree.Element(q('dummy')), q('rPr'))
        for tag in ('b', 'bCs', 'i', 'iCs'):
            for e in rp.findall(q(tag)): rp.remove(e)
        return rp
    return etree.Element(q('rPr'))

def html_segments(h):
    """-> list of (text, bold, italic)"""
    segs = []; b = i = 0
    for tok in re.split(r'(</?strong>|</?em>|</?b>|</?i>)', h):
        if tok in ('<strong>', '<b>'): b += 1
        elif tok in ('</strong>', '</b>'): b -= 1
        elif tok in ('<em>', '<i>'): i += 1
        elif tok in ('</em>', '</i>'): i -= 1
        elif tok:
            t = html.unescape(re.sub(r'<[^>]+>', '', tok))
            if t: segs.append((t, b > 0, i > 0))
    return segs

def set_html(p, h, rpr=None):
    rpr = rpr if rpr is not None else base_rpr(p)
    keep = []
    for r in list(p):
        if r.tag == q('pPr'): continue
        if r.tag == q('r') and is_prefix_run(r) and not keep_done(keep, r): keep.append(r); continue
        p.remove(r)
    for t, b, i in html_segments(h):
        r = etree.SubElement(p, q('r'))
        rp = copy.deepcopy(rpr)
        if i: rp.insert(0, etree.Element(q('i')))
        if b: rp.insert(0, etree.Element(q('b')))
        r.append(rp)
        te = etree.SubElement(r, q('t')); te.text = t; te.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    return p
def keep_done(keep, r):
    # only keep leading prefix runs (bullet + tab), i.e. while no text run yet
    return False

def clone(tpl, h):
    p = copy.deepcopy(tpl); rpr = base_rpr(tpl); set_html(p, h, rpr); return p
def ins_after(ref, *els):
    for e in els: ref.addnext(e); ref = e
    return ref
def ins_before(ref, *els):
    for e in els: ref.addprevious(e)
    return els[-1]

# ------------------------------------------------------------------ templates
T = {}
T['h1'] = copy.deepcopy(find('Finding the Starlite', style='1'))
T['h2'] = copy.deepcopy(find('The Night Clerk', style='2'))
T['first'] = copy.deepcopy(find('The Starlite hides from anyone', style='nnoindent'))
T['n'] = copy.deepcopy(find('The Work half-succeeded', style='n'))
T['bullet'] = copy.deepcopy(find('Card-bearers at 11:00', style='nbullet'))
T['ra'] = copy.deepcopy(find('A console television on a wheeled stand', style='ReadAloud'))
T['raspace'] = copy.deepcopy(find('A console television on a wheeled stand', style='ReadAloud').getprevious())
T['img'] = copy.deepcopy(find('The Night Clerk, still on shift', style='ImageCaption').getprevious())
T['cap'] = copy.deepcopy(find('The Night Clerk, still on shift', style='ImageCaption'))
ho_tbl = top_level(find('Handout: The Postcard Rack', style='sidebar1'))
T['tbl'] = copy.deepcopy(ho_tbl)
T['sb_title'] = copy.deepcopy(find('Handout: The Postcard Rack', style='sidebar1'))
T['sb_bullet'] = copy.deepcopy(find('Greetings from Thunder Flats', style='sbbullet'))
T['sb_text'] = copy.deepcopy(find('Sheriff R. J. Kemper said', style='sidebar2'))

def mk_table(title, items):
    """items: list of (kind, html) kind in bullet/text"""
    t = copy.deepcopy(T['tbl']); tc = t.find('.//' + q('tc'))
    for cs in t.iter(q('cantSplit')): cs.getparent().remove(cs)
    for p in tc.findall(q('p')): tc.remove(p)
    tc.append(clone(T['sb_title'], title))
    for kind, h in items:
        tc.append(clone(T['sb_bullet'] if kind == 'bullet' else T['sb_text'], h))
    return t

# images
rels_path = OUT + '/word/_rels/document.xml.rels'
rels = etree.parse(rels_path); rroot = rels.getroot()
def new_rid():
    ids = [int(re.sub(r'\D', '', r.get('Id')) or 0) for r in rroot]
    return 'rId%d' % (max(ids) + 1)
docpr_next = [max(int(e.get('id')) for e in root.iter('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr')) + 1]
def add_image(src_png, caption):
    im = Image.open(src_png).convert('RGB')
    name = 'rtwt_' + re.sub(r'[^a-z0-9]+', '_', caption.lower()).strip('_')[:30] + '.jpg'
    im.save(OUT + '/word/media/' + name, 'JPEG', quality=88)
    rid = new_rid()
    rel = etree.SubElement(rroot, '{http://schemas.openxmlformats.org/package/2006/relationships}Relationship')
    rel.set('Id', rid); rel.set('Type', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image'); rel.set('Target', 'media/' + name)
    p = copy.deepcopy(T['img'])
    for b in p.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}blip'): b.set('{%s}embed' % R_NS, rid)
    cx = 3019425; cy = int(cx * im.height / im.width)
    for e in p.iter('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent'): e.set('cx', str(cx)); e.set('cy', str(cy))
    for e in p.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}ext'): e.set('cx', str(cx)); e.set('cy', str(cy))
    for e in p.iter('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr'): e.set('id', str(docpr_next[0])); e.set('name', 'Picture %d' % docpr_next[0]); docpr_next[0] += 1
    for e in p.iter('{http://schemas.openxmlformats.org/drawingml/2006/picture}cNvPr'): e.set('id', str(docpr_next[0])); docpr_next[0] += 1
    return [p, clone(T['cap'], caption)]

def build(blocks, prev=None):
    """blocks: list of tuples -> list of elements"""
    els = []
    for b in blocks:
        k = b[0]
        if k == 'h1': els.append(clone(T['h1'], b[1])); prev = 'h'
        elif k == 'h2': els.append(clone(T['h2'], b[1])); prev = 'h'
        elif k == 'p': els.append(clone(T['first'] if prev in ('h', 'img', 'ra', 'tbl', None) else T['n'], b[1])); prev = 'p'
        elif k == 'b': els.append(clone(T['bullet'], b[1])); prev = 'b'
        elif k == 'ra': els += [copy.deepcopy(T['raspace']), clone(T['ra'], b[1]), copy.deepcopy(T['raspace'])]; prev = 'ra'
        elif k == 'img': els += add_image(b[1], b[2]); prev = 'img'
        elif k == 'tbl': els.append(mk_table(b[1], b[2])); prev = 'tbl'
    return els

PV = S + '/art/pv/'
exec(open(S + '/docx/newcontent.py', encoding='utf-8').read())   # defines RUIN, HOUSE, HOOK13, etc.

# ------------------------------------------------------------------ 1. parity: changed paragraphs
def rewrite(sub, h, style=None):
    p = find(sub, style=style, starts=True); set_html(p, h); LOG.append('rewrite: ' + sub[:50]); return p
for sub, h in REWRITES: rewrite(sub, h)
rewrite('Mile 31 is a crossroads in the middle of nothing', MILE31, style='ReadAloud')

# new paragraphs after existing ones
for after_sub, blocks in AFTER:
    ref = top_level(find(after_sub, starts=True))
    ins_after(ref, *build(blocks, prev='p')); LOG.append('insert after: ' + after_sub[:50])
for before_sub, style, blocks in BEFORE:
    ref = top_level(find(before_sub, style=style, starts=True))
    ins_before(ref, *build(blocks, prev='p' if style == 'n' else None)); LOG.append('insert before: ' + before_sub[:50])

# bullets inside sidebar tables
for after_sub, h in SB_AFTER:
    ref = find(after_sub, starts=True)
    ref.addnext(clone(ref, h)); LOG.append('sidebar bullet after: ' + after_sub[:40])

# table row: Read the Roadside Board after Good Questions
row = find('Good Questions', style='TableText')
while row.tag != q('tr'): row = row.getparent()
newrow = copy.deepcopy(row)
cells = newrow.findall(q('tc'))
vals = ['Read the Roadside Board', "The cabal ties a missing-persons poster to something inside the motel (Danny's jacket, the couple in Room 7's mirror, Della's window) and acts on it", '1', 'Cabal']
for c, v in zip(cells, vals):
    ps = c.findall(q('p'))
    for extra in ps[1:]: c.remove(extra)
    set_html(ps[0], v)
row.addnext(newrow); LOG.append('awards row added')

# scene table cell
rewrite('Ring the bell, search the office, compare cards, leave', 'Ring the bell, search the office, compare cards, read the roadside board, explore the ruin or the house on the hill, leave')

# big sections
ins_before(top_level(find('The Witness: How the Motel Pushes Back', style='1')), *build(RUIN)); LOG.append('Ruin by the Road section')
# House on the Hill: after the "If the Characters" sidebar that holds "try every room"
ref = top_level(find('try every room'))
ins_after(ref, *build(HOUSE)); LOG.append('House on the Hill section')
# Hook 13 after Hook 12's sphere focus
ref = top_level(find('Sphere focus: Correspondence (locate), Prime (the sister Node)'))
ins_after(ref, *build(HOOK13)); LOG.append('Hook 13')

# ------------------------------------------------------------------ 2. rules-review corrections
def replace_in_para(p, old, new):
    runs = [r for r in p.findall(q('r')) if r.find(q('t')) is not None and not is_prefix_run(r)]
    full = ''.join(''.join(t.text or '' for t in r.findall(q('t'))) for r in runs)
    i = full.find(old)
    if i < 0: return False
    # map char offsets to runs
    pos = 0; start_run = None
    for r in runs:
        ts = r.findall(q('t')); txt = ''.join(t.text or '' for t in ts)
        a, b = pos, pos + len(txt)
        s, e = max(a, i), min(b, i + len(old))
        if s < e or (len(old) == 0 and a <= i <= b):
            loc_s, loc_e = s - a, e - a
            newtxt = txt[:loc_s] + (new if start_run is None else '') + txt[loc_e:]
            if start_run is None: start_run = r
            for t in ts[1:]: r.remove(t)
            ts[0].text = newtxt; ts[0].set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        pos = b
    return True
missing = []
for d, old, new in DOCX_ERRATA:
    n = 0
    for p in all_paras():
        if d in ('Penthouse is an exception', 'Wellspring is an exception') and (pstyle(p) != 'TableText' or n): continue
        if old in ptext(p):
            if replace_in_para(p, old, new): n += 1
    if n == 0: missing.append(d)
    else: LOG.append(f'errata ({n}): {d}')
# structural errata
heroism = find('Heroism (1)')
ins_after(heroism, clone(heroism, '<strong>Roleplaying (1):</strong> good, in-character roleplaying.')) if False else heroism.addprevious(clone(heroism, '<strong>Roleplaying (1):</strong> good, in-character roleplaying.'))
LOG.append('Roleplaying award')
bg = find('Background*', style='TableText')
tr = bg
while tr.tag != q('tr'): tr = tr.getparent()
cell2 = tr.findall(q('tc'))[1].find(q('p'))
set_html(cell2, 'current rating × 3 (Sanctum costs double, M20 pp. 324, 336)')
ins_after(top_level(find('Agent Interference', style='2')), mk_table(*INTERFERE_TBL)); LOG.append('Interference sidebar')
ins_after(top_level(find('The Register cools.')), mk_table(*HR1_TBL)); LOG.append('House Rule One sidebar')
ra_after_reading = top_level(find('Read-aloud text looks like this'))
nxt = ra_after_reading.getnext()
ins_after(nxt if nxt is not None and pstyle(nxt) == 'ReadAloudSpacer' else ra_after_reading, mk_table(*HR2_TBL)); LOG.append('House Rule Two sidebar')

# ------------------------------------------------------------------ 3. table of contents
HP = {}
if os.path.exists(S + '/docx/headings.txt'):
    for line in open(S + '/docx/headings.txt', encoding='utf-8-sig'):
        parts = line.rstrip('\n').split('\t')
        if len(parts) == 3: HP.setdefault(N(parts[2]), parts[1])
def toc_paras():
    out = []
    for p in all_paras():
        if pstyle(p) in ('NoSpacing', '3nonindex') and p.find('.//' + q('tab')) is not None and _re_toc.search(ptext(p)): out.append(p)
    return out
import re as _re2
_re_toc = _re2.compile(r'\d+$')
def toc_entry_after(title_sub, new_title):
    for p in toc_paras():
        if N(ptext(p)).startswith(N(title_sub)):
            np_ = copy.deepcopy(p); ts = np_.findall('.//' + q('t')); ts[0].text = new_title; ts[-1].text = '0'
            p.addnext(np_); return
toc_entry_after('Finding the Starlite', 'The Ruin by the Road')
toc_entry_after('The Nine Doors', 'The House on the Hill')
fixed = 0
for p in toc_paras():
    ts = p.findall('.//' + q('t'))
    title = ''.join(t.text or '' for t in ts[:-1])
    key = N(title)
    pg = HP.get(key)
    if pg is None:
        for k, v in HP.items():
            if k.replace('chapter', '').replace('appendix', '') and k.startswith(key[:25]): pg = v; break
    if pg is not None and ts[-1].text != pg: ts[-1].text = pg; fixed += 1
LOG.append(f'TOC: {fixed} page numbers updated, 2 entries added' if HP else 'TOC: no headings.txt yet')

# layout fixes for Word: chapter tarot frames push text below; headings keep their lines together
xml = etree.tostring(tree, xml_declaration=True, encoding='UTF-8', standalone=True).decode('utf-8')
import re as _r
def _fix_anchor(m):
    a = m.group(0)
    if 'r:embed="rId28"' in a: a = a.replace('distL="0"', 'distL="640080"', 1)
    return a
xml = _r.sub(r'<wp:anchor .*?</wp:anchor>', _fix_anchor, xml, flags=_r.S)
open(OUT + '/word/document.xml', 'w', encoding='utf-8').write(xml)
st = open(OUT + '/word/styles.xml', encoding='utf-8').read()
st = st.replace('w:styleId="1"><w:name w:val="1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:link w:val="1Car"/><w:qFormat/><w:rsid w:val="006C6E8F"/><w:pPr><w:widowControl w:val="0"/>',
                'w:styleId="1"><w:name w:val="1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:link w:val="1Car"/><w:qFormat/><w:rsid w:val="006C6E8F"/><w:pPr><w:keepNext/><w:keepLines/>')
open(OUT + '/word/styles.xml', 'w', encoding='utf-8').write(st)
LOG.append('layout fixes: tarot frames get a wider left margin; heading style keepLines')
rels.write(rels_path, xml_declaration=True, encoding='UTF-8', standalone=True)
ct = open(OUT + '/[Content_Types].xml', encoding='utf-8').read()
if 'Extension="jpg"' not in ct:
    ct = ct.replace('<Default ', '<Default Extension="jpg" ContentType="image/jpeg"/><Default ', 1)
    open(OUT + '/[Content_Types].xml', 'w', encoding='utf-8').write(ct)
print('\n'.join(LOG)); print('MISSING ERRATA:', missing)
