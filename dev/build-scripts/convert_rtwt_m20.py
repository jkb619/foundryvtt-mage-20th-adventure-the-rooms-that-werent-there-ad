"""Convert The Rooms That Weren't There (WoD20 packs) into mta20-system packs, keeping every document id."""
import json, glob, os, re, copy, shutil

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.normpath(os.path.join(_HERE, '..', '..'))  # the module repo
# Working folder for intermediate files (set RTWT_WORK to override).
S = os.environ.get('RTWT_WORK', os.path.join(_REPO, 'dev', 'work'))
U = S + '/rtwt_unpacked'
OUT = S + '/src_rtwt_m20'
shutil.rmtree(OUT, ignore_errors=True)
SPH = ['correspondence', 'entropy', 'forces', 'life', 'matter', 'mind', 'prime', 'spirit', 'time']
ATTRS = ['strength', 'dexterity', 'stamina', 'charisma', 'manipulation', 'appearance', 'perception', 'intelligence', 'wits']
ABIL = {
    'talent': ['alertness', 'art', 'athletics', 'awareness', 'brawl', 'empathy', 'expression', 'intimidation', 'leadership', 'streetwise', 'subterfuge'],
    'skill': ['craft', 'drive', 'etiquette', 'firearms', 'martialarts', 'meditation', 'melee', 'research', 'stealth', 'survival', 'technology'],
    'knowledge': ['academics', 'computer', 'cosmology', 'enigmas', 'esoterica', 'investigation', 'law', 'medicine', 'occult', 'politics', 'science']}
ALL = [a for v in ABIL.values() for a in v]
DEVICES = ('device', 'transit', 'sampler', 'bio-scanner')
WARN = []

def stats(st):
    st = dict(st or {}); st.update({'systemId': 'mta20', 'systemVersion': '1.0.0'}); return st

def g(d, *path, default=0):
    for p in path:
        if not isinstance(d, dict) or p not in d: return default
        d = d[p]
    return d

def conv_item(it):
    s = it.get('system', {}); t = it['type']; name = it['name']; desc = s.get('description', '') or ''
    base = {'description': desc, 'source': ''}
    if t == 'Rote':
        nt = 'rote'
        sysd = {**base, 'spheres': {k: int(s.get(k, 0) or 0) for k in SPH}, 'style': 'coincidental', 'faction': '', 'practice': '', 'instruments': '',
                'successes': '', 'roll': {'attribute': '', 'ability': ''}}
    elif t in ('Ranged Weapon', 'Melee Weapon'):
        nt = 'weapon'; melee = t == 'Melee Weapon'
        clip = g(s, 'clip', 'max'); ammo = g(s, 'clip', 'value')
        sysd = {**base, 'kind': 'melee' if melee else 'ranged', 'attribute': g(s, 'attack', 'attribute', default='dexterity') or 'dexterity',
                'ability': g(s, 'attack', 'ability', default='melee' if melee else 'firearms') or ('melee' if melee else 'firearms'),
                'difficulty': int(s.get('difficulty', 6) or 6),
                'damage': {'base': int(g(s, 'damage', 'bonus') or 0), 'strength': g(s, 'damage', 'attribute', default='') == 'strength', 'type': g(s, 'damage', 'type', default='lethal') or 'lethal'},
                'range': int(s.get('range', 0) or 0), 'rate': int(s.get('rate', 1) or 1), 'clip': int(clip or 0), 'ammo': int(ammo or 0),
                'conceal': str(s.get('conceal', '') or ''), 'equipped': True}
    elif t == 'Armor':
        nt = 'armor'
        sysd = {**base, 'rating': int(max(g(s, 'soak', 'bashing'), g(s, 'soak', 'lethal')) or 0), 'penalty': int(s.get('dexpenalty', 0) or 0), 'equipped': True}
    elif t == 'Feature':
        ft = s.get('type', '')
        nt = 'flaw' if 'flaw' in ft else 'merit' if 'merit' in ft else 'background'
        v = int(s.get('value', 0) or 0)
        sysd = {**base, 'value': v, 'max': 5} if nt == 'background' else {**base, 'value': v, 'cost': '', 'category': 'other'}
    elif t == 'Power':
        nt = 'power'; sysd = {**base, 'kind': 'charm' if 'charm' in s.get('type', '') else 'power', 'value': int(s.get('value', 0) or 0), 'cost': '', 'pool': '', 'difficulty': 6}
    elif t == 'Trait':
        nt = 'ability'
        tt = s.get('type', '')
        grp = 'knowledge' if 'knowledge' in tt else 'talent' if 'talent' in tt else 'skill'
        sysd = {**base, 'group': grp, 'value': int(s.get('value', 0) or 0), 'spec': s.get('speciality', '') or ''}
        name = s.get('label') or name
    elif t == 'Item':
        if any(k in name.lower() for k in DEVICES):
            nt = 'wonder'
            sysd = {**base, 'kind': 'device', 'rating': 1, 'arete': 0, 'spheres': {k: 0 for k in SPH}, 'quintessence': {'value': 0, 'max': 0},
                    'backgroundCost': 0, 'technocratic': True, 'convention': '', 'vulgar': False}
        else:
            nt = 'gear'; sysd = {**base, 'quantity': 1}
    else:
        WARN.append(f'unhandled item type {t}: {name}'); return None
    img = it.get('img') or ''
    if img.startswith('systems/worldofdarkness'): img = f'systems/mta20/assets/icons/{nt}.svg'
    out = {k: copy.deepcopy(it[k]) for k in ('_id', 'folder', 'sort', 'ownership', 'flags') if k in it}
    out.update({'name': name, 'type': nt, 'img': img, 'system': sysd, 'effects': [], '_stats': stats(it.get('_stats'))})
    return out

def conv_actor(a):
    s = a['system']; t = a['type']
    items = [x for x in (conv_item(i) for i in a.get('items', [])) if x]
    bio_parts = []
    for k, label in (('appearance', 'Appearance'), ('background', None), ('roleplaytip', 'Roleplaying')):
        v = s.get(k, '') or ''
        if v.strip(): bio_parts.append((f'<h3>{label}</h3>' if label else '') + v)
    bio = ''.join(bio_parts); notes = s.get('notes', '') or ''
    tok = copy.deepcopy(a.get('prototypeToken', {}))
    if t == 'Creature':
        adv = s['advantages']
        wp, rage, gn = (int(g(adv, k, 'permanent')) for k in ('willpower', 'rage', 'gnosis'))
        ess = int(g(adv, 'essence', 'temporary')); emax = max(ess, int(g(adv, 'essence', 'max') or 0)) if ess else 0
        sysd = {'identity': {'concept': s.get('concept', '') or '', 'affiliation': s.get('affiliation', '') or '', 'sect': s.get('sect', '') or ''},
                'willpower': {'value': wp, 'max': wp}, 'rage': {'value': rage, 'max': rage}, 'gnosis': {'value': gn, 'max': gn},
                'essence': {'value': ess, 'max': emax}, 'soak': {'bonus': 0}, 'initiativeBonus': 0, 'biography': bio, 'notes': notes}
        nt = 'spirit'; tok.update({'bar1': {'attribute': 'essence'}, 'bar2': {'attribute': 'willpower'}})
    else:
        nt = 'mage' if t == 'Mage' else 'mortal'
        abil = {k: {'value': 0, 'spec': ''} for k in ALL}
        for k, v in (s.get('abilities') or {}).items():
            val = int(v.get('value', 0) or 0)
            if k in abil: abil[k] = {'value': val, 'spec': v.get('speciality', '') or ''}
            elif val > 0:
                grp = {'talent': 'talent', 'skill': 'skill', 'knowledge': 'knowledge'}.get(v.get('type'), 'skill')
                items.append({'_id': re.sub(r'[^A-Za-z0-9]', '', (a['_id'] + k))[:16].ljust(16, '0'), 'name': k.title(), 'type': 'ability',
                              'img': 'systems/mta20/assets/icons/ability.svg', 'system': {'description': '', 'source': '', 'group': grp, 'value': val, 'spec': v.get('speciality', '') or ''},
                              'effects': [], 'folder': None, 'sort': 0, 'ownership': {'default': 0}, 'flags': {}, '_stats': stats(a.get('_stats'))})
        wp = int(g(s, 'advantages', 'willpower', 'permanent'))
        total = int(g(s, 'traits', 'health', 'totalhealthlevels', 'value') or 7)
        ident = {k: s.get(k, '') or '' for k in ('player', 'concept', 'nature', 'demeanor', 'essence', 'affiliation', 'sect')} | {'chronicle': '', 'rank': ''}
        ident['affiliation'] = {'wod.bio.mage.technocracy': 'Technocratic Union', 'wod.bio.mage.tradition': 'Traditions'}.get(ident['affiliation'], ident['affiliation'])
        if ident['affiliation'].startswith('wod.'): ident['affiliation'] = ''
        ident['sect'] = ident['sect'] or (s.get('custom') or {}).get('sect', '') or ''
        sysd = {'identity': ident,
                'attributes': {k: {'value': int(g(s, 'attributes', k, 'value') or 1), 'spec': g(s, 'attributes', k, 'speciality', default='') or ''} for k in ATTRS},
                'abilities': abil,
                'health': {'bashing': 0, 'lethal': 0, 'aggravated': 0, 'extra': max(0, total - 7), 'value': total, 'max': total},
                'willpower': {'value': wp, 'max': wp}, 'experience': {'total': 0, 'spent': 0, 'log': ''},
                'soak': {'lethal': False, 'aggravated': False, 'bonus': 0}, 'biography': bio, 'notes': notes}
        if total < 7: WARN.append(f'{a["name"]} has {total} health levels; M20 sheet keeps 7')
        if nt == 'mage':
            sp = s.get('spheres') or {}
            sysd.update({'arete': int(g(s, 'advantages', 'arete', 'permanent') or 1),
                         'spheres': {k: {'value': int(g(sp, k, 'value')), 'spec': g(sp, k, 'speciality', default='') or ''} for k in SPH},
                         'wheel': {'quintessence': int(max(g(s, 'quintessence', 'temporary'), g(s, 'quintessence', 'permanent'))),
                                   'paradox': int(max(g(s, 'paradox', 'temporary'), g(s, 'paradox', 'permanent'))), 'permanent': 0},
                         'focus': {k: (s.get('focus') or {}).get(k, '') or '' for k in ('paradigm', 'practice', 'instruments')},
                         'resonance': [], 'technocratic': any(g(sp, k, 'istechnocracy', default=False) for k in SPH)})
        else:
            sysd.update({'faith': int(g(s, 'advantages', 'faith', 'temporary') or 0), 'quintessence': 0})
        tok.update({'bar1': {'attribute': 'health'}, 'bar2': {'attribute': 'willpower'}})
    out = {k: copy.deepcopy(a[k]) for k in ('_id', 'name', 'img', 'folder', 'sort', 'ownership', 'flags') if k in a}
    out.update({'type': nt, 'system': sysd, 'items': items, 'effects': [], 'prototypeToken': tok, '_stats': stats(a.get('_stats'))})
    return out

def load_dir(d): return [json.load(open(f, encoding='utf-8')) for f in sorted(glob.glob(f'{U}/{d}/*.json'))]

def strip_keys(doc):
    doc.pop('_key', None)
    for sub in ('items', 'effects', 'pages', 'results'):
        for e in doc.get(sub, []) or []: strip_keys(e)
    return doc

HIER = {'actors': ['items', 'effects'], 'items': ['effects']}
def keyify(doc, coll, pc=None, pid=None):
    doc['_key'] = f'!{coll}!{doc["_id"]}' if pc is None else f'!{pc}.{coll}!{pid}.{doc["_id"]}'
    for sub in HIER.get(coll, []):
        for e in doc.get(sub, []) or []: keyify(e, sub, coll if pc is None else f'{pc}.{coll}', doc['_id'] if pid is None else f'{pid}.{doc["_id"]}')

def write(pack, docs):
    d = f'{OUT}/{pack}'; os.makedirs(d, exist_ok=True)
    for doc in docs:
        json.dump(doc, open(f'{d}/{re.sub(r"[^A-Za-z0-9]+", "_", doc["name"])[:50]}_{doc["_id"]}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def convert_pack(src, dst, coll):
    docs = []
    for doc in load_dir(src):
        doc = strip_keys(doc)
        if 'type' not in doc or doc.get('_key', '').startswith('!folders') or doc.get('type') in ('Actor', 'Item') and 'system' not in doc:
            # folder document
            doc['_key'] = f'!folders!{doc["_id"]}'; doc['_stats'] = stats(doc.get('_stats')); docs.append(doc); continue
        c = conv_actor(doc) if coll == 'actors' else conv_item(doc)
        if c: keyify(c, coll); docs.append(c)
    write(dst, docs); return docs

acts = convert_pack('rtwt-actors', 'rtwt-m20-actors', 'actors')
its = convert_pack('rtwt-items', 'rtwt-m20-items', 'items')

# Adventure: same journals, scenes, tables, macros and folders; converted actors and items.
adv = strip_keys(load_dir('rtwt-adventure')[0])
adv['actors'] = [conv_actor(strip_keys(a)) for a in adv['actors']]
adv['items'] = [x for x in (conv_item(strip_keys(i)) for i in adv['items']) if x]
adv['_stats'] = stats(adv.get('_stats'))
adv['name'] = adv['name']
adv['description'] = (adv.get('description') or '') + '<p><em>Converted for the Mage: The Ascension (M20) system.</em></p>'
def key_adv(doc):
    aid = doc['_id']; doc['_key'] = f'!adventures!{aid}'
    for coll in ('actors', 'items', 'journal', 'scenes', 'tables', 'macros', 'cards', 'playlists', 'combats', 'folders'):
        for e in doc.get(coll, []) or []:
            keyify_adv(e, coll, aid)
SUB = {'actors': ['items', 'effects'], 'items': ['effects'], 'journal': ['pages', 'categories'], 'tables': ['results'],
       'scenes': ['levels', 'drawings', 'tokens', 'lights', 'notes', 'sounds', 'templates', 'tiles', 'walls', 'regions']}
def keyify_adv(doc, coll, pid, pc='adventures'):
    doc['_key'] = f'!{pc}.{coll}!{pid}.{doc["_id"]}'
    for sub in SUB.get(coll, []):
        for e in doc.get(sub, []) or []: keyify_adv(e, sub, f'{pid}.{doc["_id"]}', f'{pc}.{coll}')
key_adv(adv)
write('rtwt-m20-adventure', [adv])
print('actors', sum(1 for a in acts if 'system' in a), 'items', sum(1 for i in its if 'system' in i), 'adventure actors/items', len(adv['actors']), len(adv['items']))
from collections import Counter
print(Counter(a['type'] for a in adv['actors']), Counter(i['type'] for i in adv['items']))
print('WARN', WARN)
