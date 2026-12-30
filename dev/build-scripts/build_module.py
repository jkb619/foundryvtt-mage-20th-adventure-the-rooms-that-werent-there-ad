import json, re, os, sys, hashlib, copy, html, shutil

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.normpath(os.path.join(_HERE, '..', '..'))  # the module repo
# Working folder for intermediate files (set RTWT_WORK to override).
S = os.environ.get('RTWT_WORK', os.path.join(_REPO, 'dev', 'work'))
# Foundry user-data folder (set FOUNDRY_DATA to override).
_FOUNDRY = os.environ.get('FOUNDRY_DATA', os.path.join(os.environ.get('LOCALAPPDATA', ''), 'FoundryVTT', 'Data'))
M = os.path.join(_FOUNDRY, 'modules', 'rooms-that-werent-there')
SYS = os.path.join(_FOUNDRY, 'systems', 'worldofdarkness')
MOD = 'rooms-that-werent-there'
SRC = S + '/src'
P = f'modules/{MOD}/assets'
SYSVER = '7.6.0'
NOW = 1797379200000
shutil.rmtree(SRC, ignore_errors=True)

B62 = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
def ID(*parts):
    h = int(hashlib.sha1(('rtwt|' + '|'.join(parts)).encode()).hexdigest(), 16)
    s = ''
    for _ in range(16): s += B62[h % 62]; h //= 62
    return s

STATS = {'coreVersion': '14.367', 'systemId': 'worldofdarkness', 'systemVersion': SYSVER, 'createdTime': NOW, 'modifiedTime': NOW, 'lastModifiedBy': None, 'compendiumSource': None, 'duplicateSource': None}
def uuid(pack, typ, i): return f'Compendium.{MOD}.{pack}.{typ}.{i}'

TPL = json.load(open(SYS + '/template.json', encoding='utf-8'))
def deep_merge(a, b):
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict): deep_merge(a[k], v)
        else: a[k] = copy.deepcopy(v)
    return a
def actor_system(typ):
    t = TPL['Actor'][typ]; out = {}
    for tn in t.get('templates', []): deep_merge(out, TPL['Actor']['templates'][tn])
    for k, v in t.items():
        if k != 'templates': deep_merge(out, {k: v})
    return out
def item_system(typ):
    t = TPL['Item'][typ]; out = {}
    for tn in t.get('templates', []): deep_merge(out, TPL['Item']['templates'][tn])
    for k, v in t.items():
        if k != 'templates': deep_merge(out, {k: v})
    return out

MAGE_AB = {
 'talents': ['alertness', 'art', 'athletics', 'awareness', 'brawl', 'empathy', 'expression', 'intimidation', 'leadership', 'streetwise', 'subterfuge'],
 'skills': ['craft', 'drive', 'etiquette', 'firearms', 'martialarts', 'meditation', 'melee', 'research', 'stealth', 'survival', 'technology'],
 'knowledges': ['academics', 'computer', 'cosmology', 'enigmas', 'esoterica', 'investigation', 'law', 'medicine', 'occult', 'politics', 'science']}
MAGE_VISIBLE = set(sum(MAGE_AB.values(), []))

# --------------------------------------------------------------------------- items
def base_item(name, typ, img, system, desc='', folder=None, iid=None):
    sysd = item_system(typ) if typ in TPL['Item'] else {}
    deep_merge(sysd, system)
    sysd.setdefault('settings', {}); sysd['settings'].update({'iscreated': True, 'version': SYSVER})
    if 'description' in sysd or desc: sysd['description'] = desc
    return {'_id': iid or ID('item', typ, name), 'name': name, 'type': typ, 'img': img, 'system': sysd, 'effects': [], 'folder': folder,
            'sort': 0, 'ownership': {'default': 0}, 'flags': {}, '_stats': dict(STATS)}

ICON = {'gun': 'icons/svg/target.svg', 'spray': 'icons/svg/poison.svg', 'needle': 'icons/svg/blood.svg', 'armor': 'icons/svg/shield.svg',
        'device': 'icons/svg/lightning.svg', 'rote': 'icons/svg/aura.svg', 'bg': 'icons/svg/house.svg', 'flaw': 'icons/svg/skull.svg',
        'charm': 'icons/svg/sun.svg', 'card': f'{P}/art/card-back.webp', 'ability': 'icons/svg/book.svg'}

def ranged(name, bonus, dtype, rng, rate, clip, desc, burst=False, ability='firearms'):
    return base_item(name, 'Ranged Weapon', ICON['gun'] if 'Biggs' in name else ICON['spray'] if 'spray' in name.lower() else ICON['gun'], {
        'attack': {'attribute': 'dexterity', 'ability': ability, 'accuracy': 0, 'isrollable': True},
        'damage': {'attribute': '', 'bonus': bonus, 'type': dtype, 'isrollable': True},
        'difficulty': 6, 'range': rng, 'rate': rate, 'clip': {'value': clip, 'max': clip},
        'mode': {'hasreload': clip > 1, 'hasburst': burst, 'hasfullauto': False, 'hasspray': False},
        'isweapon': True, 'isequipped': True, 'era': 'wod.era.modern'}, desc)

W_R = ranged('Biggs X-5 Model R Protector (stun rounds)', 4, 'bashing', 40, 4, 12,
    '<p>A revolver that can chamber any ammunition at the touch of a button (M20 p. 452). Stun-round damage (4 bashing) is the adventure\'s ruling. Carried by Lena Voss and Marcus Hale.</p><p><strong>At the Starlite:</strong> its laser sight (M20 p. 453) is overt hypertech: <strong>+1 Register mark</strong> each time it is used.</p><p>Dexterity + Firearms: difficulty 6 within 40 yards, 8 out to 80, 4 within two yards.</p>')
W_A = ranged('Biggs X-5 Model A Protector (lethal rounds)', 5, 'lethal', 40, 4, 13,
    '<p>Can fire three-round bursts (M20 p. 452). Carried by Derek Cho and drawn <strong>only at AFET 4</strong>, never within 10 yards of Room 0 or the pool.</p><p><strong>At the Starlite:</strong> every lethal round fired on the grounds counts as damage to the motel (+1 Register mark) and advances the containment clock if fired near the pool or Room 0.</p>', burst=True)
W_T = ranged('Taser', 5, 'bashing', 5, 1, 1,
    '<p>No extra damage for successes (M20 p. 453). Carried by Lena Voss. A target who takes damage equal to or greater than their Stamina in one hit is stunned (M20 p. 417).</p><p><strong>At the Starlite:</strong> too modern for the motel: <strong>+1 Register mark</strong> per use.</p>')
W_S = ranged('Pacification spray', 5, 'bashing', 3, 1, 5,
    '<p>Removes two dice from the target\'s pools for one turn per success (M20 p. 453). Carried by Marcus Hale and Elena Ruiz.</p><p><strong>At the Starlite:</strong> looks like any aerosol can; <strong>no Register mark</strong>.</p>')
W_I = base_item('Sedative injector (Device)', 'Melee Weapon', ICON['needle'], {
        'attack': {'attribute': 'dexterity', 'ability': 'medicine', 'accuracy': 0, 'isrollable': True},
        'damage': {'attribute': '', 'bonus': 0, 'type': 'bashing', 'isrollable': False}, 'difficulty': 6, 'isweapon': True, 'isequipped': True},
    '<p>Dexterity + Medicine, difficulty 6, touch. Three doses. A struck target makes a Stamina roll (difficulty 7) or loses their next action. Carried by Elena Ruiz.</p><p><strong>At the Starlite:</strong> a syringe is period-plausible; no Register mark.</p>')
ARMOR = base_item('Reinforced field clothing (armor 1)', 'Armor', ICON['armor'], {'soak': {'bashing': 1, 'lethal': 1, 'aggravated': 0}, 'isequipped': True},
    '<p>Reinforced work clothes, coveralls or a very good suit under a county high-visibility vest. Armor 1 (M20 p. 447).</p>')

def device(name, desc, img=ICON['device']):
    return base_item(name, 'Item', img, {'ismagical': True, 'isequipped': True}, desc)
D_TRANSIT = device("Surveyor's transit and steel tape (Lena's Device)", "<p>Lena Voss's metric-field Device, dressed as period survey gear so her Procedures stay coincidental at the Starlite. Focus for <em>Spatial Damping</em> and <em>Stress Analysis</em>.</p><p>Her tape never gives the same number twice along the breezeway.</p>")
D_SAMPLER = device('Sampler case (asbestos air-sampling pump)', "<p>Elena Ruiz's Device: it bottles drawn Quintessence, which her own Primal Utility 1 cannot do. Disguised as an asbestos air-sampling pump.</p><p><strong>If its disguise is damaged, or Ruiz switches it to full draw,</strong> it glows and whines like nothing from 1968: overt hypertech, one Register mark, and the motel reacts against her.</p>")
D_BIOSCAN = device('Bio-scanner', '<p>Elena Ruiz\'s handheld focus for <em>Bio-Scan</em> (Life 1).</p>')
D_RADIO = device('Van radio patched to the Director', '<p>Mundane tech, no Sphere needed. Marcus Hale holds out the handset or turns up the van speaker to open Director Calder Voss\'s channel. The jukebox plays loudest over its speaker.</p>', 'icons/svg/sound.svg')
D_CLIP = device('Clipboard of county property records', '<p>Derek Cho has already looked up who owns the land at Mile 31. The county assessor has the lot at nine hundred dollars. Cho thinks the assessor is wrong.</p>', 'icons/svg/book.svg')
D_DEVICE = device('Containment Device', '<p>Deployed at the pool drain when the containment clock reaches 6. The most vulgar thing that happens all night. When it switches on, the Node is seized; the motel\'s last act is to slam every door at once.</p>')

def rote(name, spheres, diff, desc, tech=False):
    sysd = {'type': 'wod.types.rote', 'isrollable': True, 'difficulty': diff}
    for k in ['correspondence', 'entropy', 'forces', 'life', 'matter', 'mind', 'prime', 'spirit', 'time']: sysd[k] = spheres.get(k, 0)
    return base_item(name, 'Rote', ICON['rote'], sysd, desc)

R = {
 'spatial': rote('Spatial Damping (Procedure)', {'correspondence': 2}, 5, '<p><strong>Data 2, difficulty 5.</strong> Coincidental here because Lena works it through a surveyor\'s transit and a steel tape. She thickens space around Room 0\'s door; each success subtracts one success from a Correspondence Effect within 20 feet (Thicken Space, M20 p. 513).</p><p><strong>Against the Mending:</strong> one strand unravels (−1 from the track) each turn she succeeds; against a lone mage, +1 difficulty to the Weaver instead.</p><p><strong>Coming back into Room 0 through her damping:</strong> Perception + Awareness or Arete (difficulty 6), needing one success after hers are subtracted. Correspondence 1 gives −2.</p>'),
 'kinetic': rote('Kinetic Redirect (Procedure)', {'forces': 2}, 5, '<p><strong>Forces 2, difficulty 5.</strong> Two successes deflect one ranged attack. <strong>At the Starlite</strong> a visible deflection could not happen in a 1968 motel: treat it as vulgar (+1 Register mark).</p>'),
 'stress': rote('Stress Analysis (Procedure)', {'matter': 1}, 4, '<p><strong>Matter 1, difficulty 4.</strong> She reads walls and doors and finds where the motel is anchored, and reads the pegboard to find Room 0\'s door.</p>'),
 'readroom': rote('Read the Room (Procedure)', {'mind': 1}, 4, '<p><strong>Mind 1, difficulty 4.</strong> Hale senses emotions and surface intentions.</p>'),
 'condemned': rote('Condemned (Procedure)', {'mind': 2}, 0, '<p><strong>Mind 2, Create Impressions.</strong> He keeps narrating the motel as a ruin: "structure unsafe, roof compromised, no occupancy since 1971." If he aims it at one mage, the difficulty is their Willpower + 3, so it is mostly a story he tells the world, not a weapon.</p><p><strong>Against the Mending:</strong> no roll; the Weaver\'s difficulty rises by +1 every turn he is active.</p>'),
 'locate': rote('Locate Anomaly (Procedure)', {'correspondence': 1}, 4, '<p><strong>Data 1, difficulty 4.</strong> He senses spatial warps nearby.</p>'),
 'bioscan': rote('Bio-Scan (Procedure)', {'life': 1}, 4, '<p><strong>Life 1, difficulty 4.</strong> She reads a target\'s health and physical state.</p>'),
 'draw': rote('Draw Sample (Procedure)', {'prime': 1}, 4, '<p><strong>Prime 1, difficulty 4</strong> (rules-review correction: Ruiz is a Progenitor and uses plain Prime; Rank 1 coincidental is difficulty 4). She absorbs Quintessence from the Node at the pool drain; each success drains 1 point and advances the containment clock by one segment. That advance is the clock\'s Quintessence cost; it does not stack. Her sampler case bottles it.</p>'),
 'metabolic': rote('Metabolic Ease (Procedure)', {'life': 2}, 5, '<p><strong>Life 2, difficulty 5.</strong> She heals or steadies herself.</p>'),
 'nudge': rote('Probability Nudge (Procedure)', {'entropy': 2}, 5, '<p><strong>Entropy 2, Control Probability, difficulty 5.</strong> +1 difficulty to one character\'s roll each turn (usually the Weaver\'s), worked through Room 0\'s window from the walkway.</p>'),
 'bluff': rote('Bluff Read (Procedure)', {'mind': 1}, 4, '<p><strong>Mind 1, difficulty 4.</strong> He discerns truth from lies.</p>'),
 'weak': rote('Spot Weakness (Procedure)', {'entropy': 1}, 4, '<p><strong>Entropy 1, difficulty 4.</strong> He finds the flaw in an Effect or an argument and gains +1 success on his next Social roll against that character.</p>'),
}

def card(name, slug, desc, img=None):
    return base_item(name, 'Item', img or f'{P}/art/card-back.webp', {'ismagical': True}, desc, iid=ID('card', slug))
CARDS = [
 card('IX The Hermit (Starlite card)', 'hermit', '<p><em>A figure resonant with you walks a night highway holding up a lantern. Far down the road, a small sign glows.</em></p><p><strong>Points to:</strong> the Light (Prime, Time). A dreamer who works this Need gains −1 difficulty (Appropriate Resonance).</p><p>On the back: the Starlite logo and, in blue ballpoint, <em>Mile 31 · Tonight · Check-in 11:00</em>. Holds about 1 point of Tass; spending it means the card no longer opens doors.</p>', f'{P}/art/tarot-ix-hermit.webp'),
 card('XVIII Luna (Starlite card)', 'luna', '<p><em>A full moon over a motel court, a curtain half drawn across a lit window, and two beasts howling at either side of a dry pool.</em></p><p><strong>Points to:</strong> the Curtain (Mind, Forces).</p><p>On the back: the Starlite logo and <em>Mile 31 · Tonight · Check-in 11:00</em>. About 1 point of Tass.</p>', f'{P}/art/tarot-xviii-luna.webp'),
 card('VII The Chariot (Starlite card)', 'chariot', '<p><em>A figure resonant with you drives a convertible drawn by two sphinxes toward a row of doors standing open in an empty field.</em></p><p><strong>Points to:</strong> the Door (Correspondence, Spirit).</p><p>On the back: the Starlite logo and <em>Mile 31 · Tonight · Check-in 11:00</em>. About 1 point of Tass.</p>', f'{P}/art/tarot-vii-chariot.webp'),
 card('XVI The Tower (Starlite card)', 'tower', '<p><em>A tall structure split by light, figures falling from it, and a hairline crack running out of the picture and across the border.</em></p><p><strong>Points to:</strong> the Slab (Matter, Entropy, Life).</p><p>On the back: the Starlite logo and <em>Mile 31 · Tonight · Check-in 11:00</em>. About 1 point of Tass.</p>', f'{P}/art/tarot-xvi-tower.webp'),
 card('0 The Faerie (Starlite card, key to Room 0)', 'faerie', '<p>Harlan Teague\'s own card, labeled "H.T. — Mgr." in the cashbox. <strong>Only the Faerie opens Room 0 the first time.</strong> After that, the door answers to any Starlite card held by someone the motel has accepted as a guest.</p><p>Harlan gave it to Danny Rourke on Christmas Eve, 1968. Danny holds it in Room 9 and hands it to anyone who frees him, or who sits with him for a turn and listens. <em>The card is never withheld.</em></p><p><strong>Storyteller holds this card</strong> until Danny hands it over.</p>', f'{P}/art/tarot-0-faerie.webp'),
 card('Ace of Questing (hook 1, the office)', 'ace', '<p>Hook 1 on the pegboard: the desk, "where every journey checks in." If the Mending collapses, the Clerk\'s last act leaves the Ace of Questing as a little Tass.</p>'),
]
PEG = [(2, 'Forces', 'the Lightning', 'Thunder Flats', 'Curtain'), (3, 'Prime', 'the Well', 'Glory Falls', 'Light'), (4, 'Time', 'the Clock', 'Old Christmas', 'Light'),
       (5, 'Correspondence', 'the Window', 'Everywhere-by-the-Sea', 'Door'), (6, 'Life', 'the Garden', 'The Green Country', 'Slab'), (7, 'Mind', 'the Mirror', "Lover's Lookout", 'Curtain'),
       (8, 'Matter', 'the Forge', 'Iron Mountain', 'Slab'), (9, 'Spirit', 'the Road', "Hitchhiker's Rest", 'Door'), (10, 'Entropy', 'the Hand', "Lucky Jack's", 'Slab')]
NUMW = {2: 'Two', 3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six', 7: 'Seven', 8: 'Eight', 9: 'Nine', 10: 'Ten'}
for n, sph, nick, pc, need in PEG:
    CARDS.append(card(f'{NUMW[n]} of Questing (key to Room {n})', f'q{n}', f'<p>Hangs on hook {n} of the pegboard in a clear diamond-shaped key fob. Opens Room {n}, {nick} ({sph}): the pocket world on the postcard <em>{pc}</em>.</p><p><strong>Use as a focus:</strong> −1 difficulty for {sph} Effects in its own room, and in the Mending when plugged into jack {n} (only for {sph}). A freed Room {n} banks 1 success on the <strong>{need}</strong> at the start of the Mending.</p><p><strong>Cards left on the pegboard are a liability:</strong> an agent holding one can open Room 0 once it has been opened.</p>'))

BGS = [
 ('Chantry: The Starlite (Secure Squat)', 'wod.types.background', 2, '<p>A legacy pool of 10 points, plus any Chantry dots the characters contribute. Ruling: Harlan\'s surviving investment counts as 10 pool points, the bottom of the Secure Squat tier (10–20 points) (M20 pp. 308–309).</p>'),
 ('Node (the crossroads)', 'wod.types.background', 2, '<p>"A small trickle of metaphysical energy." In this fading-magick chronicle it produces 1 Quintessence per dot per week: 1 point absorbed by sitting at the switchboard, and 1 point of Tass as a 1968 quarter in the jukebox coin return. Resonance: <strong>Welcoming ●● (Odd)</strong>.</p>'),
 ('Sanctum (the office and Room 0)', 'wod.types.background', 2, '<p>A small stock of goods; ritual difficulties −1; Arcane 2 for anyone inside; motel-flavored magick is coincidental; rival paradigms are vulgar (M20 pp. 323–324).</p>'),
 ('Library (Harlan\'s ledger and deck)', 'wod.types.background', 2, '<p>Harlan\'s ledger, his card notes, and a shoebox of guest letters. Pools with the characters\' own Library ratings (M20 p. 318).</p>'),
 ('Mentor (shared): the Night Clerk', 'wod.types.background', 1, '<p>The Night Clerk if he chose to stay; otherwise the register itself, which answers questions in a stranger\'s handwriting. "An unreliable or inexperienced mentor" while the Node is weak. Rises to ●● at Node 3.</p>'),
 ('Arcane (granted by the Sanctum)', 'wod.types.background', 2, '<p>Hides the office and anyone inside it, on top of the motel\'s own invisibility.</p>'),
 ('Enemy: Director Calder Voss', 'wod.types.flaw', 0, '<p>A shared Enemy imposed by the story (Book of Secrets p. 62; M20 p. 647). Worth no points. From the night the Node is secured, he is a lasting bureaucratic opponent: "Noted. The variables remain. We will adjust."</p>'),
]
BG_ITEMS = [base_item(n, 'Feature', ICON['flaw'] if 'flaw' in t else ICON['bg'], {'type': t, 'value': v, 'level': str(v)}, d) for n, t, v, d in BGS]

CHARMS = [('Airt Sense', 'The Clerk always knows the way around his own grounds.'), ('Appear', 'At the desk only. Ring the bell and somebody always is behind it.'),
          ('Insight', 'He reads what a guest needs.'), ('Mind Speech', 'As lines in the register, in a hand nobody recognizes.'), ('Peek', 'He sees the physical world from the edge of the Umbra.'),
          ('Re-form', 'He goes to static at the edges, and comes back.')]
CHARM_ITEMS = [base_item(n, 'Power', ICON['charm'], {'type': 'wod.types.charm', 'game': 'mage'}, f'<p>{d} (Charms, M20 pp. 490–494.)</p>') for n, d in CHARMS]

def trait(name, typ, val):
    return base_item(name, 'Trait', ICON['ability'], {'label': name, 'type': typ, 'value': val, 'max': 5}, '', iid=ID('trait', name))

# --------------------------------------------------------------------------- actors
def make_actor(name, typ, img, token, bio, attrs=None, abil=None, spheres=None, arete=0, wp=0, extra=None, items=(), folder=None,
               disposition=-1, tech=False, sec_abil=(), splat=None, actor_link=False, health=7):
    sysd = actor_system(typ)
    s = sysd['settings']
    s.update({'iscreated': True, 'isupdated': True, 'version': SYSVER, 'era': 'wod.era.modern', 'variant': 'general', 'haswillpower': True, 'usesplatfont': True})
    s['soak']['bashing']['isrollable'] = True
    for k, a in sysd.get('attributes', {}).items():
        a['isvisible'] = k not in ('composure', 'resolve')
    for k, v in (attrs or {}).items():
        sysd['attributes'][k]['value'] = v; sysd['attributes'][k]['total'] = v
    vis = MAGE_VISIBLE if typ == 'Mage' else MAGE_VISIBLE
    for k, a in sysd.get('abilities', {}).items():
        a['isvisible'] = k in vis
    if typ == 'Mage':
        sysd['abilities']['technology']['type'] = 'skill'; sysd['abilities']['research']['type'] = 'skill'
    for k, v in (abil or {}).items():
        spec = ''
        if isinstance(v, tuple): v, spec = v
        sysd['abilities'][k]['value'] = v; sysd['abilities'][k]['isvisible'] = True; sysd['abilities'][k]['speciality'] = spec
    sysd['advantages']['willpower'].update({'permanent': wp, 'temporary': wp, 'roll': wp})
    if typ == 'Mage':
        sysd['advantages']['arete'].update({'permanent': arete, 'roll': arete})
        for k, v in (spheres or {}).items(): sysd['spheres'][k]['value'] = v
        if tech:
            for k, lab in [('correspondence', 'wod.spheres.data'), ('prime', 'wod.spheres.primal')]:
                if tech is not True and k not in tech: continue
                sysd['spheres'][k]['istechnocracy'] = True; sysd['spheres'][k]['label'] = lab
    sysd['traits']['health']['totalhealthlevels'] = {'value': health, 'max': health}
    for k, v in bio.items():
        if k in ('nature', 'demeanor', 'concept', 'affiliation', 'sect', 'essence', 'player', 'derangement'): sysd[k] = v
    sysd['appearance'] = bio.get('appearance', ''); sysd['background'] = bio.get('background', ''); sysd['notes'] = bio.get('notes', ''); sysd['roleplaytip'] = bio.get('roleplaytip', '')
    if bio.get('custom_sect'): sysd.setdefault('custom', {})['sect'] = bio['custom_sect']
    if bio.get('focus'): sysd['focus'] = bio['focus']
    if extra: deep_merge(sysd, extra)
    aid = ID('actor', name)
    its = []
    for it in list(items) + [trait(n, t, v) for n, t, v in sec_abil]:
        it = copy.deepcopy(it); it['_id'] = ID('emb', aid, it['_id']); it['folder'] = None; its.append(it)
    return {'_id': aid, 'name': name, 'type': typ, 'img': img, 'system': sysd, 'items': its, 'effects': [], 'folder': folder, 'sort': 0,
            'ownership': {'default': 0}, 'flags': {}, '_stats': dict(STATS),
            'prototypeToken': {'name': name, 'displayName': 20, 'actorLink': actor_link, 'width': 1, 'height': 1, 'texture': {'src': token},
                               'disposition': disposition, 'displayBars': 20, 'sight': {'enabled': True, 'range': 0}, 'lockRotation': True}}

T = f'{P}/tokens'; A_ = f'{P}/art'
FOLD = {}
def folder(name, typ, parent=None, color=None, sort=0):
    fid = ID('folder', typ, name)
    FOLD[(typ, name)] = {'_id': fid, 'name': name, 'type': typ, 'folder': parent, 'sorting': 'm', 'sort': sort, 'color': color, 'flags': {}, 'description': '', '_stats': dict(STATS)}
    return fid

fa_pc = folder('Pregenerated Cabal', 'Actor', sort=100, color='#268c8a')
fa_ag = folder('The Amalgam', 'Actor', sort=200, color='#3c3c46')
fa_st = folder('The Starlite', 'Actor', sort=300, color='#c4302c')
fa_gu = folder('The Twelve Guests', 'Actor', fa_st, sort=310)

TECH_NOTE = '<p><em>Technocratic names:</em> Enlightenment = Arete; Data = Correspondence (M20 pp. 173, 524–525). Data normally needs targets on the grid; here the agents\' survey gear and the motel\'s switchboard count as technology on both ends (ruling). Dr. Ruiz uses plain Prime; Primal Utility is the Syndicate\'s Sphere (M20 p. 526). Inside Room 0 and the guest rooms, all Procedures suffer +1 difficulty for Opposed Resonance. Health: Bruised, Hurt −1, Injured −1, Wounded −2, Mauled −2, Crippled −5, Incapacitated.</p><p><strong>At the Starlite</strong> the agents dress every Procedure as surveying, sampling and paperwork, which keeps them coincidental. Overt hypertech (laser sights, weapon lights, a drone, a glowing sampler, the containment Device) is a vulgar act on the grounds: +1 Register mark and the motel reacts against that agent.</p>'

def agent_bio(role, dispo, motive, stands, opposes, offramp, sample, extra=''):
    return f'<p><strong>{role}</strong></p><p><strong>Disposition:</strong> {dispo}</p><p><strong>Motivation:</strong> {motive}</p><p><strong>Stands:</strong> {stands}</p><p><strong>Opposes the Mending:</strong> {opposes}</p><p><strong>Off-ramp (withdraws if…):</strong> {offramp}</p><p><strong>Sample line:</strong> "{sample}"</p>{extra}{TECH_NOTE}'

ACTORS = []
ACTORS.append(make_actor('Agent Lena Voss', 'Mage', f'{A_}/lena-voss.webp', f'{T}/lena-voss.webp',
    {'concept': 'Statistician and Spatial Analyst', 'affiliation': 'wod.bio.mage.technocracy', 'custom_sect': 'Iteration X', 'sect': 'Iteration X',
     'notes': agent_bio('Iteration X — Statistician and Spatial Analyst', 'cool, clipped, impatient with the unmeasurable. She treats the motel as a malfunctioning system and is personally offended that its rooms don\'t add up.',
        'map the geometry, contain it, and extract clean data. She disables rather than kills.', 'in the office, within 20 feet of Room 0\'s door.',
        'one strand unravels (−1) each turn she succeeds; against a lone mage, +1 difficulty.', 'give her a clean measurement she can report, and she files the anomaly as "closed." The motel\'s real floor plan, drawn by someone who knows, will do it. She also withdraws after taking 3 or more health levels, or after the motel evicts her twice.',
        'Ten doors on the outside. Twelve guests. Thirty-one rooms by my count. Explain that.',
        '<p><strong>The Voss connection:</strong> Lena is Director Calder Voss\'s niece, and this is her first field command under his eye. Characters who learn it (Hale lets it slip; Cho sells it) gain leverage: she wants a clean report more than she wants a win.</p>')},
    {'strength': 2, 'dexterity': 3, 'stamina': 3, 'charisma': 2, 'manipulation': 2, 'appearance': 2, 'perception': 4, 'intelligence': 4, 'wits': 3},
    {'alertness': 3, 'awareness': 1, 'computer': 3, 'firearms': 2, 'investigation': 2, 'martialarts': 2, 'science': (3, 'Physics'), 'stealth': 1, 'technology': 3},
    {'correspondence': 2, 'forces': 2, 'matter': 1}, 2, 6, items=[W_R, W_T, ARMOR, D_TRANSIT, R['spatial'], R['kinetic'], R['stress']], folder=fa_ag, tech=True))
ACTORS.append(make_actor('Agent Marcus Hale', 'Mage', f'{A_}/marcus-hale.webp', f'{T}/marcus-hale.webp',
    {'concept': 'Narrative Specialist (Watchers)', 'affiliation': 'wod.bio.mage.technocracy', 'custom_sect': 'New World Order', 'sect': 'New World Order',
     'notes': agent_bio('New World Order — Narrative Specialist (Watchers)', 'professionally calm, almost paternal; narrates quietly into his radio.', 'keep the condemnation story clean and keep the Starlite out of the records for good.',
        'at the roadside sign, with the van radio.', 'his counter-narrative adds +1 difficulty to the Weaver each turn he is active (no roll). A Mind strand that agrees with his story may turn that into +1 success on the Curtain instead (ruling).',
        'hand him a better story than "condemned." If the characters give him a version he can file ("historic structure, survey complete, nothing to report"), he takes it. Memory work happens later, off-screen, by the Director\'s people.',
        "Nobody's in trouble. It's an old building. Let's all step out to the road.",
        '<p><strong>Hale and the motel.</strong> Hale\'s story is the one thing at the Starlite that works <em>with</em> the motel\'s reality: to the world it really is a ruin. Clever players can point this out to him.</p><p><strong>The board in the file.</strong> Hale\'s copy of the 1969 field file holds a photograph of every poster on the roadside board. The Technocracy doesn\'t know where any of those people went either. A character who brings up the board in a parley with Hale gains −1 difficulty on that social roll (ruling).</p>')},
    {'strength': 2, 'dexterity': 2, 'stamina': 2, 'charisma': 4, 'manipulation': 4, 'appearance': 3, 'perception': 3, 'intelligence': 3, 'wits': 4},
    {'alertness': 2, 'awareness': 1, 'empathy': 3, 'expression': 3, 'firearms': 2, 'intimidation': 2, 'leadership': 2, 'subterfuge': 4},
    {'mind': 2, 'correspondence': 1}, 2, 7, items=[W_R, W_S, ARMOR, D_RADIO, R['readroom'], R['condemned'], R['locate']], folder=fa_ag, tech=True,
    sec_abil=[('Media', 'wod.types.knowledgesecondability', 3)]))
ACTORS.append(make_actor('Dr. Elena Ruiz', 'Mage', f'{A_}/elena-ruiz.webp', f'{T}/elena-ruiz.webp',
    {'concept': 'Pattern Sampler', 'affiliation': 'wod.bio.mage.technocracy', 'custom_sect': 'Progenitors', 'sect': 'Progenitors',
     'notes': agent_bio('Progenitor — Pattern Sampler', 'clinically curious and polite; addresses the Clerk, the pool and the guests as specimens.', 'obtain a clean sample of the Node\'s Quintessence.',
        'at the dry pool, sampler on the drain.', 'each turn she succeeds, she bottles a point and the containment clock advances one segment (once; it does not stack with the Quintessence clock cost).',
        'let her take one vial. She withdraws, satisfied. It is a real moral cost: the Node loses 1 Quintessence for good, and the Progenitors now have a sample.',
        "Fascinating. The water's been gone for fifty years and the drain is still wet.")},
    {'strength': 2, 'dexterity': 3, 'stamina': 3, 'charisma': 2, 'manipulation': 3, 'appearance': 2, 'perception': 3, 'intelligence': 4, 'wits': 3},
    {'alertness': 2, 'awareness': 2, 'esoterica': (1, 'Quintessence'), 'firearms': 1, 'medicine': 3, 'science': (4, 'Biology'), 'technology': 2},
    {'life': 2, 'prime': 1, 'matter': 1}, 2, 6, items=[W_S, W_I, ARMOR, D_SAMPLER, D_BIOSCAN, R['bioscan'], R['draw'], R['metabolic']], folder=fa_ag, tech=False))
ACTORS.append(make_actor('Agent Derek Cho', 'Mage', f'{A_}/derek-cho.webp', f'{T}/derek-cho.webp',
    {'concept': 'Resource Evaluator', 'affiliation': 'wod.bio.mage.technocracy', 'custom_sect': 'Syndicate', 'sect': 'Syndicate',
     'notes': agent_bio('Syndicate — Resource Evaluator', 'pragmatic, slightly amused, always calculating cost. He has a clipboard of property records and has clearly already looked up who owns the land.',
        'determine whether the Node has usable value. He prefers a quick deal or a withdrawal.', "on the courtyard walkway by the ice machine, watching through Room 0's window.",
        "his nudge adds +1 difficulty to one caster's roll.", 'a deal: a future favor, a promise of first refusal, or the location of a "less valuable" Node. He will also recruit any character who seems open to it. He is the only agent who will pay the Clerk $8 for a room, which removes one Register mark and amuses him enormously.',
        'The county assessor has this lot at nine hundred dollars. I think the county assessor is wrong.')},
    {'strength': 2, 'dexterity': 2, 'stamina': 2, 'charisma': 3, 'manipulation': 4, 'appearance': 3, 'perception': 3, 'intelligence': 3, 'wits': 4},
    {'alertness': 2, 'awareness': 1, 'computer': 2, 'etiquette': 2, 'firearms': 2, 'investigation': 2, 'subterfuge': 3},
    {'entropy': 2, 'mind': 1}, 2, 6, items=[W_A, ARMOR, D_CLIP, R['nudge'], R['bluff'], R['weak']], folder=fa_ag, tech=True,
    sec_abil=[('Finance', 'wod.types.knowledgesecondability', 4)]))
ACTORS.append(make_actor('Director Calder Voss', 'Mage', f'{A_}/calder-voss.webp', f'{T}/calder-voss.webp',
    {'concept': 'Director, New World Order (voice on the channel)', 'affiliation': 'wod.bio.mage.technocracy', 'custom_sect': 'New World Order', 'sect': 'New World Order',
     'notes': '<p><strong>Present only as a voice.</strong> Enlightenment 5, but he cannot act directly tonight. The adventure gives no other traits; this sheet records only what the book states.</p><p><strong>What he can do:</strong> set the amalgam\'s Rules of Engagement (AFET 2 on arrival; AFET 3 when a character injures an agent or the clock reaches 4; AFET 4 only if an agent is killed or a character uses vulgar attack magick on an agent). At clock 4 he authorizes a sweeper team, which arrives at 6. He can offer a deal: walk away and he forgets their names. Played well, the jukebox drowns him out whenever he talks too long.</p><blockquote class="rtwt-readaloud"><p>"Agent Hale\'s channel is open. I am Director Calder Voss. You are on an unregistered Node flagged for containment. Identify yourselves and step out to the road."</p></blockquote><p>If the Node is secured, his last line is: <em>"Noted. The variables remain. We will adjust."</em> From then on he is a shared Enemy.</p>'},
    {}, {}, {}, 5, 0, folder=fa_ag, tech=True))

PREG = [
 ('Hermit — Overnight Long-Haul Trucker', 'pregen-hermit', 'IX The Hermit', 'Hollow One-leaning (Orphan)', 'The Light (Prime, Time)',
  {'strength': 3, 'dexterity': 2, 'stamina': 3, 'charisma': 2, 'manipulation': 2, 'appearance': 2, 'perception': 3, 'intelligence': 2, 'wits': 3},
  {'alertness': 2, 'awareness': 2, 'streetwise': 2, 'empathy': 1, 'brawl': 2, 'drive': 3, 'survival': 2, 'technology': 1, 'meditation': 1, 'firearms': 1, 'craft': 1, 'investigation': 1, 'occult': 1, 'academics': 1, 'esoterica': 1, 'enigmas': 1},
  {'prime': 2, 'time': 1}, {'paradigm': 'Everything flows; the road keeps time if you listen.', 'practice': 'Hypertech-free road lore (Hollow One eclecticism)', 'instruments': 'Thermos, CB radio, a road atlas'}, 'Caregiver', 'Loner'),
 ('Luna — Ghost-Tour Guide', 'pregen-luna', 'XVIII Luna', 'Cult of Ecstasy-leaning', 'The Curtain (Mind, Forces)',
  {'strength': 2, 'dexterity': 2, 'stamina': 2, 'charisma': 3, 'manipulation': 3, 'appearance': 3, 'perception': 3, 'intelligence': 2, 'wits': 2},
  {'expression': 3, 'empathy': 2, 'subterfuge': 2, 'awareness': 2, 'alertness': 1, 'stealth': 1, 'etiquette': 2, 'drive': 1, 'meditation': 1, 'occult': 3, 'enigmas': 1, 'academics': 1, 'investigation': 1},
  {'mind': 2, 'forces': 1}, {'paradigm': 'Reality is a story told in the dark; the right telling changes it.', 'practice': 'Crazy wisdom / storytelling', 'instruments': 'Lantern, patter, a deck of her own'}, 'Visionary', 'Performer'),
 ('Chariot — Vintage-Car Mechanic', 'pregen-chariot', 'VII The Chariot', 'Son of Ether-leaning', 'The Door (Correspondence, Spirit)',
  {'strength': 3, 'dexterity': 3, 'stamina': 2, 'charisma': 2, 'manipulation': 2, 'appearance': 2, 'perception': 3, 'intelligence': 3, 'wits': 2},
  {'alertness': 2, 'athletics': 1, 'brawl': 1, 'streetwise': 1, 'craft': (3, 'Auto Repair'), 'drive': 3, 'technology': 2, 'science': 2, 'academics': 1, 'computer': 1, 'esoterica': 1, 'awareness': 1, 'investigation': 1},
  {'correspondence': 2, 'spirit': 1}, {'paradigm': 'Every road connects; the Ether carries the signal.', 'practice': 'Weird Science / mechanics', 'instruments': 'Wrenches, road maps, a 1966 Mustang'}, 'Architect', 'Maverick'),
 ('Tower — Demolition-Crew Foreman', 'pregen-tower', 'XVI The Tower', 'Verbena-leaning', 'The Slab (Matter, Entropy, Life)',
  {'strength': 3, 'dexterity': 2, 'stamina': 3, 'charisma': 2, 'manipulation': 1, 'appearance': 2, 'perception': 2, 'intelligence': 3, 'wits': 3},
  {'leadership': 2, 'intimidation': 1, 'athletics': 2, 'alertness': 1, 'awareness': 1, 'craft': (3, 'Construction'), 'survival': 2, 'drive': 1, 'technology': 1, 'science': 2, 'medicine': 1, 'occult': 1, 'investigation': 1},
  {'matter': 2, 'life': 1}, {'paradigm': 'Everything is alive and everything settles; you build with the land, not against it.', 'practice': 'Witchcraft / building lore', 'instruments': 'Hard hat, plumb bob, seeds in a pocket'}, 'Builder', 'Director'),
]
for name, tok, crd, aff, need, at, ab, sp, focus, nat, dem in PREG:
    cimg = [c for c in CARDS if c['name'].startswith(crd)][0]
    ACTORS.append(make_actor(name, 'Mage', cimg['img'], f'{T}/{tok}.webp',
        {'concept': name.split(' — ')[1], 'affiliation': 'wod.bio.mage.tradition', 'custom_sect': aff, 'nature': nat, 'demeanor': dem, 'essence': '', 'focus': focus,
         'notes': f'<p><strong>Quick-start concept</strong> from Appendix Three: Arete 2, one Sphere at Rank 2 and one at Rank 1, fits <strong>{crd}</strong>. Their card points to <strong>{need}</strong>: working that Need in the Mending gains −1 difficulty (Appropriate Resonance).</p><p><em>Module note:</em> the adventure lists only card, concept, affiliation, Spheres and focus. Attributes (7/5/3), Abilities and Willpower here were filled in by this module following M20 character creation and the Mage Made Easy caps. Adjust freely, and add Backgrounds (7 dots), Avatar and merits at the table.</p>'},
        at, ab, sp, 2, 5, items=[c for c in CARDS if c['name'].startswith(crd)], folder=fa_pc, disposition=1, actor_link=True,
        extra={'quintessence': {'permanent': 1, 'temporary': 1}}))

# Night Clerk and spirits (Creature/spirit)
def spirit(name, img, tok, wp, rage, gnosis, essence, notes, items=(), folder=fa_st, disposition=0):
    a = make_actor(name, 'Creature', img, tok, {'notes': notes}, {}, {}, None, 0, wp, items=items, folder=folder, disposition=disposition)
    s = a['system']; st = s['settings']
    st.update({'variant': 'spirit', 'hasrage': True, 'hasgnosis': True, 'hasessence': True})
    st['powers']['hascharms'] = True; st['powers']['haspowers'] = True
    st['soak']['lethal']['isrollable'] = True; st['soak']['aggravated']['isrollable'] = True
    s['advantages']['rage'].update({'permanent': rage, 'temporary': rage, 'roll': rage})
    s['advantages']['gnosis'].update({'permanent': gnosis, 'temporary': gnosis, 'roll': gnosis})
    s['advantages']['essence'].update({'temporary': essence, 'max': max(essence, 10)})
    return a
ACTORS.append(spirit('The Night Clerk (echo of Harlan Teague)', f'{A_}/night-clerk.webp', f'{T}/night-clerk.webp', 6, 1, 7, 15,
    '<p><strong>The echo of Harlan Teague, founder of the Starlite Motor Court.</strong> An older man in a short-sleeved white shirt, a thin black tie and a gray cardigan; at the edges he goes to static like a television between channels. He shuffles a deck without looking.</p><p><strong>Wants:</strong> to see the motel safe in the hands of someone who will keep the light on, and to let his twelve guests check out at last. <strong>Fears:</strong> that the motel becomes a government building. <strong>Won\'t:</strong> lie, leave the grounds, or open Room 0 himself (he does not know where the Faerie went). <strong>Motto:</strong> "Somebody\'s always on the road."</p><p><strong>A fading spirit.</strong> He cannot be harmed by ordinary means and never attacks anyone. He can grant up to <strong>three favors</strong>; the first is free and each later one advances the containment clock one segment: <em>Ring the bell</em> (+1 automatic success), <em>Your key, sir</em> (pull a card-bearer back into Room 0), <em>Wrong room</em> (an agent loses their next action), <em>Hold the board</em> (Weaver for a turn at 2 dice, difficulty 6, or a strand of a Sphere no one else has), <em>Open Room 0</em> (only if the Faerie is lost).</p><p>Traits after the adventure (genius loci): Willpower 6, Rage 1, Gnosis 7, Essence 15 (ruling; compare M20 p. 632).</p>',
    items=CHARM_ITEMS, disposition=1))
ACTORS.append(spirit('The Road Spirit (Room 9)', f'{T}/road-spirit.webp', f'{T}/road-spirit.webp', 4, 2, 5, 15,
    '<p>Something tall standing just behind Danny Rourke, made of headlights and dust, on the Penumbra road shoulder of Room 9. It has kept Danny company for fifty-eight years and won\'t let him go. Spirit bargains with it; Prime can offer it a point of Quintessence instead; Charisma + Etiquette offers it a ride. Freed, it lets them go with a wave of headlight.</p><p><em>Module note:</em> the adventure gives it no traits; these are placeholder values for a minor spirit. Later: Hook 9, The Road Spirit.</p>'))
ACTORS.append(make_actor('The Lodger in Room 11 (unstatted)', 'Creature', f'{T}/the-lodger.webp', f'{T}/the-lodger.webp',
    {'notes': '<p><strong>Storyteller only.</strong> Something besides the twelve guests lives in the Starlite\'s folds, and it takes in people who need a room. The book deliberately doesn\'t say what it is: a refuge with Della keeping the light on, a lodger from deeper in the Horizon or the Umbra wearing Della\'s shape at the window, or both. <strong>Tonight, nothing from Room 11 acts.</strong> It watches. See What Lingers, Hooks 8 and 13.</p>'}, folder=fa_st, disposition=0))

GUESTS = [
 ('Walter Pruitt', 'walter-pruitt', 2, 'TV repairman, Dayton, Ohio', 'Thunder Flats (Forces)', 'Intelligence + Technology', '"Huh. Thought I\'d never get that picture to hold."', {'technology': 3, 'craft': 2}),
 ('Agnes Lyle', 'agnes-lyle', 3, 'Choir director, Terre Haute', 'Glory Falls (Prime)', 'Charisma + Expression', 'Finishes the carol; the light drains away down the tub with a contented gurgle.', {'expression': 3}),
 ('E. Marsh', 'e-marsh', 4, 'The latecomer (11:58 pm)', 'Old Christmas (Time)', 'Wits + Empathy', 'Steps in, then turns, puzzled. If Marsh is a character\'s mentor, this is the moment for a scene.', {}),
 ('Lorraine Bell', 'lorraine-bell', 5, 'Saleswoman, Rand Postcard Co., Chicago', 'Everywhere-by-the-Sea (Correspondence)', 'Intelligence + Investigation', 'Climbs out of the Chicago window and is somehow in the office a moment later, signing out.', {'investigation': 2}),
 ('Ruth Calloway, R.N.', 'ruth-calloway', 6, 'Nurse, Gary, Indiana', 'The Green Country (Life)', 'Strength + Survival, or Intelligence + Medicine', '"Well. That\'s enough of that." If freed, she leaves a first-aid kit on the office counter (−1 difficulty to Medicine).', {'medicine': 3}),
 ('Gene and Patty Doyle', 'gene-patty-doyle', 7, 'Newlyweds ("Just Married!")', "Lover's Lookout (Mind)", 'Manipulation + Empathy, or getting them to hold hands', 'They turn around. Patty laughs first. They sign out on the same line.', {'empathy': 2}),
 ('Hollis Webb', 'hollis-webb', 8, 'Welder, Paducah', 'Iron Mountain (Matter)', 'Intelligence + Crafts', 'The lighter clicks and lights. "Well, I\'ll be."', {'craft': 3}),
 ('Danny Rourke', 'danny-rourke', 9, 'Hitchhiker, 19, Terre Haute (no car)', "Hitchhiker's Rest (Spirit)", 'Charisma + Etiquette (offer the road spirit a ride)', 'Holds out the card: 0, The Faerie. "Mr. Teague said give it to whoever came for it." If told about his mother\'s poster: "She put up a sign? Ma hated asking anybody for anything." (−1 Register mark)', {'streetwise': 2, 'survival': 2}),
 ('Brandt, Moretti and Fenner', 'midwest-salesmen', 10, 'Salesmen, Midwest Notions & Sundries', "Lucky Jack's (Entropy)", 'Wits + Gambling (or Subterfuge)', 'Lou Brandt tosses in his cards. "Fold. Christ, my feet hurt." The three file out together.', {'subterfuge': 2}),
]
for name, tok, room, who, place, mundane, freed, ab in GUESTS:
    items = [c for c in CARDS if c['name'].startswith('0 The Faerie')] if room == 9 else []
    ACTORS.append(make_actor(name, 'Mortal', f'{T}/{tok}.webp', f'{T}/{tok}.webp',
        {'concept': who, 'notes': f'<p><strong>Room {room}: {place}.</strong> One of the twelve guests of December 24, 1968, still caught in the moment the Great Work went wrong.</p><p><strong>Freeing the room:</strong> 3 successes; everyone rolls, +1 per extra distinct Sphere that turn, −1 for the room\'s own Sphere. Mundane route: <strong>{mundane}</strong>, 5 successes at difficulty 7.</p><p><strong>When freed:</strong> {freed} The guest walks to the office, signs out in the register\'s Out column, and fades. Remove one Register mark; bank 1 success on the room\'s Need at the start of the Mending (max +3 total).</p>'},
        {'strength': 2, 'dexterity': 2, 'stamina': 2, 'charisma': 2, 'manipulation': 2, 'appearance': 2, 'perception': 2, 'intelligence': 2, 'wits': 2},
        ab, None, 0, 3, items=items, folder=fa_gu, disposition=0))
ACTORS.append(make_actor('Harlan Teague (holding the board)', 'Mortal', f'{T}/harlan-at-the-board.webp', f'{T}/harlan-at-the-board.webp',
    {'notes': '<p>In the operator\'s chair in Room 0 sits a man with his hand on the switchboard and his head bowed, utterly still. He is not static. He is solid, and he has been holding the board for fifty-eight years. He cannot speak or move. Behind you, the Night Clerk says quietly, "Oh. There I am."</p><p>When the Mending is done, he lets go, and the Clerk and the man become one person for a moment before both fade. If it fails, Harlan simply keeps holding, for now.</p>'},
    folder=fa_st, disposition=0))
ACTORS.append(make_actor('NWO Sweeper (generic)', 'Mortal', f'{T}/nwo-sweeper.webp', f'{T}/nwo-sweeper.webp',
    {'notes': '<p>Authorized by Director Voss at containment clock 4; the team arrives at 6, when the Device deploys. <em>Module note:</em> the adventure gives no traits; these are generic values for an enhanced Technocratic operative (no Spheres). Use several.</p>'},
    {'strength': 3, 'dexterity': 3, 'stamina': 3, 'charisma': 2, 'manipulation': 2, 'appearance': 2, 'perception': 3, 'intelligence': 2, 'wits': 3},
    {'alertness': 2, 'athletics': 2, 'brawl': 2, 'firearms': 3, 'martialarts': 2, 'stealth': 2, 'intimidation': 2}, None, 0, 5, items=[W_R, W_T, ARMOR], folder=fa_ag))

# --------------------------------------------------------------------------- journals from PDF
AS = json.load(open(S + '/build/assembled.json', encoding='utf-8'))
def plain(s): return re.sub(r'<[^>]+>', '', s)
def fixtxt(s):
    s = s.replace(' ,', ',').replace(' .', '.').replace(' ;', ';').replace(' :', ':').replace('( ', '(').replace(' )', ')')
    s = s.replace('</em> <em>', ' ').replace('</strong> <strong>', ' ').replace('</em><em>', '').replace('</strong><strong>', '')
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(r'(\w)- (\w)', lambda m: m.group(1) + m.group(2) if m.group(2).islower() else m.group(0), s)
    for x, y in [('Everywhere-bythe-Sea', 'Everywhere-by-the-Sea'), ('abandonedplaces', 'abandoned-places'), ('Everywhere-by- the-Sea', 'Everywhere-by-the-Sea')]: s = s.replace(x, y)
    return s.strip()
HEAD_FIX = {'Running the': 'Running the Adventure', 'Clock': 'The Containment Clock', 'Expanding': 'Expanding the Space',
            'Room 5: Everywhere-by- the-Sea (Correspondence)': 'Room 5: Everywhere-by-the-Sea (Correspondence)'}
DROP_HEAD = {('h1', 'Adventure', 7), ('h1', 'the Space', 59)}
CAPIMG = {
 'The back of every Starlite card.': 'card-back.webp', 'The Starlite Motor Court, as the Awakened see it.': 'starlite-awakened.webp',
 'What a Sleeper sees at Mile 31.': 'sleeper-ruin.webp', 'The board at the edge of the lot.': 'roadside-board.webp', 'The camp nobody struck.': 'camp-nobody-struck.webp',
 "Two things don't belong.": 'ruined-office.webp', 'The Night Clerk, still on shift.': 'night-clerk.webp', 'Room 8, the Forge. Everything in it is made of the wrong thing.': 'room-door-forge.webp',
 'The Teague house.': 'teague-house.webp', "Della's unfinished reading.": 'dellas-reading.webp', "Mother's window.": 'mothers-window.webp',
 'What the county sees: a condemned motel, a survey crew, and a detour.': 'the-detour.webp', 'Agent Lena Voss': 'lena-voss.webp', 'Agent Marcus Hale': 'marcus-hale.webp',
 'Dr. Elena Ruiz and her sampler': 'elena-ruiz.webp', 'Agent Derek Cho': 'derek-cho.webp', 'Director Calder Voss, on the channel': 'calder-voss.webp'}
TAROT_H2 = {'The Hermit': 'tarot-ix-hermit.webp', 'XVIII Luna': 'tarot-xviii-luna.webp', 'XVI The Tower': 'tarot-xvi-tower.webp', '0 The Faerie': 'tarot-0-faerie.webp', 'The Card Back': 'card-back.webp'}

def fig(src, cap, cls='rtwt-figure'):
    return f'<figure class="{cls}"><img src="{P}/art/{src}"><figcaption>{html.escape(cap)}</figcaption></figure>'

def render(blocks):
    """blocks -> html string"""
    out = []; i = 0; ul = False; aside = None
    def close_ul():
        nonlocal ul
        if ul: out.append('</ul>'); ul = False
    def close_aside():
        nonlocal aside
        close_ul()
        if aside is not None: out.append('</aside>'); aside = None
    n = len(blocks)
    while i < n:
        b = blocks[i]; k = b['k']
        if k == 'table':
            close_aside(); rows = b['rows']
            if len(rows) == 1 and len(rows[0]) == 1:
                t = fixtxt(rows[0][0]); pt = plain(t)
                body = '<p>' + t.replace('<br>', '</p><p>') + '</p>'
                if re.fullmatch(r'\s*(<em>.*</em>)\s*', t, flags=re.S) or not re.sub(r'<em>.*?</em>', '', t).strip():
                    out.append(f'<blockquote class="rtwt-readaloud">{body}</blockquote>')
                else:
                    out.append(f'<aside class="rtwt-sidebar">{body}</aside>')
            else:
                h = ['<table class="rtwt-table"><thead><tr>' + ''.join(f'<th>{fixtxt(c)}</th>' for c in rows[0]) + '</tr></thead><tbody>']
                for r in rows[1:]: h.append('<tr>' + ''.join(f'<td>{fixtxt(c)}</td>' for c in r) + '</tr>')
                h.append('</tbody></table>'); out.append(''.join(h))
            i += 1; continue
        if k == 'caption':
            close_aside()
            cap = b['t'].strip()
            if cap in CAPIMG: out.append(fig(CAPIMG[cap], cap))
            i += 1; continue
        if k in ('h1', 'h2', 'h3', 'chapter'):
            close_aside()
            t = fixtxt(b['t']); t = HEAD_FIX.get(plain(t), t)
            if k == 'h3':
                # sidebar/handout title: following box paragraphs belong inside
                nxt = blocks[i + 1] if i + 1 < n else None
                cls = 'rtwt-handout' if plain(t).startswith('Handout') else 'rtwt-sidebar'
                if nxt and (nxt['k'] == 'p' and nxt.get('style') == 'box' or nxt['k'] == 'table'):
                    out.append(f'<aside class="{cls}"><h3>{t}</h3>'); aside = cls
                else:
                    out.append(f'<h3>{t}</h3>')
            else:
                tag = 'h2' if k == 'h1' else 'h3'
                out.append(f'<{tag}>{t}</{tag}>')
                if k == 'h2' and plain(t) in TAROT_H2: out.append(fig(TAROT_H2[plain(t)], plain(t), 'rtwt-figure rtwt-card'))
            i += 1; continue
        if k == 'p':
            t = fixtxt(b['t']); st = b.get('style')
            if aside is not None and st != 'box':
                close_aside()
            if b.get('bullet'):
                if not ul: out.append('<ul>'); ul = True
                out.append(f'<li>{t}</li>')
            else:
                close_ul()
                rest = re.sub(r'<em>.*?</em>', '', t).strip()
                if aside is not None: out.append(f'<p>{t}</p>')
                elif st == 'box' or (not rest and len(plain(t)) > 60):
                    if out and out[-1].endswith('</blockquote>') and out[-1].startswith('<blockquote class="rtwt-readaloud">'):
                        out[-1] = out[-1][:-len('</blockquote>')] + f'<p>{t}</p></blockquote>'
                    else: out.append(f'<blockquote class="rtwt-readaloud"><p>{t}</p></blockquote>')
                elif st == 'stat': out.append(f'<p class="rtwt-stat">{t}</p>')
                elif re.match(r'^<em>“.*”</em>$', t) or plain(t).startswith('— '): out.append(f'<p class="rtwt-epigraph">{t}</p>')
                else: out.append(f'<p>{t}</p>')
            i += 1; continue
        i += 1
    close_aside()
    return '\n'.join(out)

def page_range(a, b): return [x for x in AS if a <= x['page'] <= b]
def clean(blocks):
    out = []
    for x in blocks:
        if x['k'] == 'h1' and out and out[-1]['k'] == 'h1' and x['page'] == out[-1]['page']:
            out[-1] = dict(out[-1], t=out[-1]['t'] + ' ' + x['t']); continue
        if x['k'] == 'chapter': continue
        if x['k'] in ('h1', 'h2') and (x['k'], plain(x['t']).strip(), x['page']) in DROP_HEAD: continue
        out.append(x)
    return out

def split_pages(blocks, extra_split=None, opening='Opening'):
    pages = []; cur = {'name': opening, 'blocks': []}
    for x in blocks:
        t = HEAD_FIX.get(plain(fixtxt(x.get('t', ''))), plain(fixtxt(x.get('t', ''))))
        if x['k'] == 'h1' or (extra_split and x['k'] == 'h2' and extra_split(t)):
            if cur['blocks']: pages.append(cur)
            cur = {'name': t, 'blocks': [x]}
        else: cur['blocks'].append(x)
    if cur['blocks']: pages.append(cur)
    return pages

JOURNALS = []
fj_st = folder('Storyteller: The Rooms That Weren\'t There', 'JournalEntry', sort=100, color='#c4302c')
fj_ho = folder('Player Handouts', 'JournalEntry', sort=200, color='#268c8a')
fj_cards = folder('The Starlite Cards', 'JournalEntry', fj_ho, sort=210)
fj_ref = folder('Storyteller Reference', 'JournalEntry', fj_st, sort=900)

def jpage(name, content, sort, typ='text', src=None, caption=None, level=1, show_title=True):
    pid = ID('page', name, str(sort), content[:40] if content else (src or ''))
    p = {'_id': pid, 'name': name, 'type': typ, 'title': {'show': show_title, 'level': level}, 'sort': sort, 'ownership': {'default': -1}, 'flags': {}, '_stats': dict(STATS),
         'system': {}, 'image': {}, 'text': {'format': 1}, 'video': {'controls': True, 'volume': 0.5}, 'src': None}
    if typ == 'text': p['text'] = {'format': 1, 'content': content}
    if typ == 'image': p['src'] = src; p['image'] = {'caption': caption or ''}
    return p

def journal(name, pages, folder_id, sort=0, ownership=0, img=None):
    jid = ID('journal', name)
    ps = []
    for k, p in enumerate(pages):
        p = dict(p); p['sort'] = (k + 1) * 100000; p['_id'] = ID('page', jid, str(k), p['name']); ps.append(p)
    j = {'_id': jid, 'name': name, 'pages': ps, 'folder': folder_id, 'sort': sort, 'ownership': {'default': ownership}, 'flags': {}, '_stats': dict(STATS), 'categories': []}
    JOURNALS.append(j); return j

# Module guide page (written for this module)
GUIDE = f'''<figure class="rtwt-figure rtwt-cover"><img src="{P}/art/cover-title.webp"></figure>
<figure class="rtwt-figure"><img src="{P}/art/starlite-awakened.webp"><figcaption>The Starlite Motor Court, as the Awakened see it.</figcaption></figure>
<h2>Using This Module</h2>
<p>This module turns <em>The Rooms That Weren't There</em>, an introductory adventure for four newly Awakened mages (Arete 1–2), into a ready-to-run Foundry VTT game for the <strong>World of Darkness 20th edition</strong> system (Mage: The Ascension).</p>
<h3>Quick start</h3>
<ol><li>Open the compendium <strong>The Rooms That Weren't There: Adventure</strong> and click <em>Import Adventure</em>. Everything below arrives in your world with links intact.</li>
<li>Activate the scene <strong>The Ruin at Mile 31</strong> if your players arrive early, or <strong>The Starlite Motor Court</strong> once the card-bearers arrive at 11:00.</li>
<li>Give each player their card from <strong>Player Handouts › The Starlite Cards</strong> (right-click › Show Players), or drag the card item onto their character.</li>
<li>Track the <strong>Register</strong> (0–10) and the six-segment <strong>Containment Clock</strong> with the two macros in the Macros folder, or on paper.</li></ol>
<h3>What's inside</h3>
<ul><li><strong>Journals:</strong> the full adventure text, chapter by chapter, with read-aloud boxes, sidebars and every table; nine room pages; the Storyteller Hints; the Game After; awards; and a rules review against the M20 core and supplements.</li>
<li><strong>Handouts:</strong> the five tarot cards and the card back, the guest register, the Route 9 Courier clipping, the postcard rack (nine postcards), the ledger excerpt, the roadside board, the brochure rack and mailbox, Della's waiting book, and the eleven player visuals.</li>
<li><strong>Actors:</strong> the four Technocratic field agents with full stats, weapons and Procedures; Director Calder Voss; the Night Clerk (spirit) with Charms; the twelve guests; Harlan at the board; the road spirit; the Room 11 lodger; a generic sweeper; and four pregenerated mages built from the Quick-Start Concepts.</li>
<li><strong>Items:</strong> the Starlite keys (five trumps, the Ace and the nine Questing pips), agent weapons and armor, Devices, Procedures, and the Starlite's Chantry Backgrounds for after the adventure.</li>
<li><strong>Scenes:</strong> the Starlite at night with walls, locked guest doors, Room 0's window and neon lighting; the same lot as a daylight ruin; the Teague house (both floors and the fruit cellar); nine pocket-world postcard scenes; and theater-of-the-mind scenes.</li>
<li><strong>Roll tables:</strong> Register reactions, the Shifts room roll, the Mending's random Need, backlash at the Starlite, and the jukebox.</li></ul>
<h3>Art credits</h3>
<p>Cover, tarot cards, portraits and player visuals are the adventure's own preliminary digital renders, for home play only. Postcards, NPC tokens and battle maps were generated for this module.</p>
<p class="rtwt-small">A fan-made adventure for personal home play. Mage: The Ascension and the World of Darkness are trademarks of Paradox Interactive AB. Not for sale or distribution.</p>'''

SECTIONS = [
 ('Introduction', 5, 7, 'The Card Back', None),
 ('Chapter One: The Call', 8, 11, 'The Hermit', None),
 ('Chapter Two: The Office and the Nine Doors', 12, 30, 'XVIII Luna', lambda t: t.startswith('Room ') and ':' in t),
 ('Chapter Three: The Amalgam', 31, 39, 'XVI The Tower', lambda t: t.startswith('Agent ') or t.startswith('Dr. Elena')),
 ('Chapter Four: The Working in Room 0', 40, 47, '0 The Faerie', None),
 ('Appendix One: Storyteller Hints', 48, 55, 'Thinking Like a Mage', None),
 ('Appendix Two: The Game After', 56, 63, 'The Game After', lambda t: t == 'Plot Hooks'),
 ('Appendix Three: Handouts and References', 64, 67, 'References', None),
 ('Appendix Four: Experience Awards', 68, 70, 'Awards', None),
]
jl = []
for si, (title, a, b, opening, extra) in enumerate(SECTIONS):
    blocks = clean(page_range(a, b))
    pages = split_pages(blocks, extra, opening)
    for k in range(len(pages) - 1, 0, -1):
        if pages[k]['name'] == 'Is Closing In':
            pages[k - 1]['name'] = '3. An Agent Is Closing In'; pages[k - 1]['blocks'] += pages[k]['blocks'][1:]; del pages[k]
    jp = []
    if si == 0: jp.append(jpage('Using This Module', GUIDE, 0))
    for pg in pages:
        c = render(pg['blocks'])
        if pg['blocks'] and pg['blocks'][0]['k'] in ('h1',) and c.startswith('<h2>'):
            c = c.split('</h2>', 1)[1]
        jp.append(jpage(pg['name'], c, 0))
    jl.append(journal(f'{si:02d} · {title}' if si else '00 · Introduction', jp, fj_st, sort=(si + 1) * 1000))

# --------------------------------------------------------------------------- handouts
def find_handout(title_start):
    for idx, x in enumerate(AS):
        if x['k'] == 'h3' and plain(fixtxt(x['t'])).startswith(title_start):
            blk = [x]
            for y in AS[idx + 1:]:
                if y['k'] in ('h1', 'h2', 'h3', 'chapter'): break
                if y['k'] == 'p' and y.get('style') != 'box': break
                blk.append(y)
            return render(blk)
    return '<p>(handout text not found)</p>'
HO = [
 ('Handout: The Guest Register, December 24, 1968', 'Handout: The Register', None),
 ('Handout: The Route 9 Courier, January 3, 1969', 'Handout: The Route 9', None),
 ('Handout: Ledger Excerpt (back pages)', 'Handout: Ledger Excerpt', None),
 ('Handout: The Board at the Edge of the Lot', 'Handout: The Board at', 'roadside-board.webp'),
 ('Handout: The Brochure Rack and the Mailbox', 'Handout: The Brochure', 'ruined-office.webp'),
 ("Handout: Della's Waiting Book", "Handout: Della's Waiting", 'dellas-reading.webp'),
]
for k, (name, key, img) in enumerate(HO):
    pages = []
    if img: pages.append(jpage(name.replace('Handout: ', ''), '', 0, 'image', f'{P}/art/{img}', ''))
    pages.append(jpage(name.replace('Handout: ', ''), find_handout(key), 0))
    journal(name, pages, fj_ho, sort=(k + 1) * 100, ownership=2)
# photograph (described in clue 3)
journal('Handout: The Photograph Behind the Desk', [jpage('The Photograph', '<aside class="rtwt-handout"><h3>The Photograph</h3><p>In a dime-store frame on the wall behind the desk: a black-and-white snapshot of the Clerk, younger and solid, grinning in front of the brand-new sign in 1961. He is fanning out a deck of cards toward the camera. The backs show the star-and-keyhole logo.</p><p>Under the photo, in ballpoint: <em>"First deck back from Mercer Printing. They work!"</em></p></aside>', 0)], fj_ho, sort=700, ownership=2)
# postcard rack with images
pc_pages = [jpage('The Postcard Rack', find_handout('Handout: The Postcard'), 0)]
for n, sph, nick, pc, need in PEG:
    slug = {2: 'room-2-thunder-flats', 3: 'room-3-glory-falls', 4: 'room-4-old-christmas', 5: 'room-5-everywhere-by-the-sea', 6: 'room-6-the-green-country', 7: 'room-7-lovers-lookout', 8: 'room-8-iron-mountain', 9: 'room-9-hitchhikers-rest', 10: 'room-10-lucky-jacks'}[n]
    pc_pages.append(jpage(f'({n}) {pc}', '', 0, 'image', f'{P}/postcards/{slug}.webp', f'Door number {n} in the corner. "Somebody\'s always on the road."'))
journal('Handout: The Postcard Rack', pc_pages, fj_ho, sort=800, ownership=2)
# tarot cards
CARD_DESC = {c['name']: c['system']['description'] for c in CARDS}
for k, (nm, img) in enumerate([('IX The Hermit', 'tarot-ix-hermit.webp'), ('XVIII Luna', 'tarot-xviii-luna.webp'), ('VII The Chariot', 'tarot-vii-chariot.webp'), ('XVI The Tower', 'tarot-xvi-tower.webp'), ('0 The Faerie (Storyteller holds)', 'tarot-0-faerie.webp'), ('Card Back (all players)', 'card-back.webp')]):
    cap = {0: 'A figure resonant with you walks a night highway holding up a lantern. Far down the road, a small sign glows.',
           1: 'A full moon over a motel court, a curtain half drawn across a lit window, and two beasts howling at either side of a dry pool.',
           2: 'A figure resonant with you drives a convertible drawn by two sphinxes toward a row of doors standing open in an empty field.',
           3: 'A tall structure split by light, figures falling from it, and a hairline crack running out of the picture and across the border.',
           4: 'Possibility; the first step on the road; the leap before the looking.',
           5: 'A four-pointed star over a keyhole, and the words STARLITE MOTOR COURT. Across the logo, in blue ballpoint: Mile 31 · Tonight · Check-in 11:00'}[k]
    journal(f'Card: {nm}', [jpage(nm, '', 0, 'image', f'{P}/art/{img}', cap)], fj_cards, sort=(k + 1) * 100, ownership=2 if k != 4 else 0)
# player visuals
PV = [('The back of every Starlite card.', 'card-back.webp'), ('What a Sleeper sees at Mile 31.', 'sleeper-ruin.webp'), ('The board at the edge of the lot.', 'roadside-board.webp'),
      ("Two things don't belong.", 'ruined-office.webp'), ('The camp nobody struck.', 'camp-nobody-struck.webp'), ('The Teague house.', 'teague-house.webp'),
      ("Della's unfinished reading.", 'dellas-reading.webp'), ("Mother's window.", 'mothers-window.webp'), ('The Starlite Motor Court, as the Awakened see it.', 'starlite-awakened.webp'),
      ('The Night Clerk, still on shift.', 'night-clerk.webp'), ('Room 8, the Forge. Everything in it is made of the wrong thing.', 'room-door-forge.webp'),
      ('What the county sees: a condemned motel, a survey crew, and a detour.', 'the-detour.webp')]
journal('Player Visuals', [jpage(f'{i + 1}. {c.rstrip(".")}', '', 0, 'image', f'{P}/art/{f}', c) for i, (c, f) in enumerate(PV)], fj_ho, sort=50, ownership=2)

# rules review (from the review report)
# Folder with the author's source files (set RTWT_SOURCE to override).
rr_path = os.path.join(os.environ.get('RTWT_SOURCE', os.path.join(_REPO, '..', 'Fading Sanctuary')), 'Rules_Review_The_Rooms_That_Werent_There.md')
def md2html(md):
    out = []; inlist = False; intable = False
    for line in md.splitlines():
        l = line.rstrip()
        if l.startswith('|'):
            cells = [c.strip() for c in l.strip('|').split('|')]
            if all(re.fullmatch(r':?-{2,}:?', c) for c in cells if c): continue
            if not intable: out.append('<table class="rtwt-table"><tbody>'); intable = True
            out.append('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in cells) + '</tr>'); continue
        if intable: out.append('</tbody></table>'); intable = False
        m = re.match(r'^(#{1,4})\s+(.*)', l)
        if m:
            if inlist: out.append('</ul>'); inlist = False
            lv = min(len(m.group(1)) + 1, 4); out.append(f'<h{lv}>{inline(m.group(2))}</h{lv}>'); continue
        m = re.match(r'^\s*(?:[-*]|\d+\.)\s+(.*)', l)
        if m:
            if not inlist: out.append('<ul>'); inlist = True
            out.append(f'<li>{inline(m.group(1))}</li>'); continue
        if inlist and not l.strip(): out.append('</ul>'); inlist = False; continue
        if l.strip(): out.append(f'<p>{inline(l)}</p>')
    if inlist: out.append('</ul>')
    if intable: out.append('</tbody></table>')
    return '\n'.join(out)
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s); s = re.sub(r'(?<!\*)\*(?!\*)(.+?)\*', r'<em>\1</em>', s); s = re.sub(r'`(.+?)`', r'<code>\1</code>', s)
    return s
if os.path.exists(rr_path):
    md = open(rr_path, encoding='utf-8').read()
    journal('Rules Review: Alignment with M20', [jpage('Rules Review', md2html(md), 0)], fj_ref, sort=100)

# quick reference journal: cast with links (filled after IDs known)
def actor_link(a): return f'@UUID[Actor.{a["_id"]}]{{{a["name"]}}}'
cast = '<h2>The Amalgam</h2><ul>' + ''.join(f'<li>{actor_link(a)}</li>' for a in ACTORS if a['folder'] == fa_ag) + '</ul>'
cast += '<h2>The Starlite</h2><ul>' + ''.join(f'<li>{actor_link(a)}</li>' for a in ACTORS if a['folder'] in (fa_st, fa_gu)) + '</ul>'
cast += '<h2>Pregenerated Cabal</h2><ul>' + ''.join(f'<li>{actor_link(a)}</li>' for a in ACTORS if a['folder'] == fa_pc) + '</ul>'
journal('Cast of Characters', [jpage('Cast of Characters', cast, 0)], fj_ref, sort=50)

# --------------------------------------------------------------------------- roll tables
TABLES = []
fr = folder('The Starlite', 'RollTable', sort=100, color='#c4302c')
def table(name, formula, results, desc=''):
    tid = ID('table', name); rs = []
    for k, (lo, hi, text) in enumerate(results):
        rs.append({'_id': ID('tres', tid, str(k)), 'type': 'text', 'name': text if len(text) < 60 else text[:57] + '…', 'description': text, 'img': 'icons/svg/d10-grey.svg', 'weight': 1, 'range': [lo, hi], 'drawn': False, 'flags': {}, '_stats': dict(STATS)})
    TABLES.append({'_id': tid, 'name': name, 'img': 'icons/svg/d10-grey.svg', 'description': desc, 'results': rs, 'formula': formula, 'replacement': True, 'displayRoll': True, 'folder': fr, 'sort': len(TABLES) * 100, 'ownership': {'default': 0}, 'flags': {}, '_stats': dict(STATS)})
table('Register: Shifts (which room opens?)', '1d10', [(1, 1, '1: the office'), (2, 2, 'Room 2: Thunder Flats'), (3, 3, 'Room 3: Glory Falls'), (4, 4, 'Room 4: Old Christmas'), (5, 5, 'Room 5: Everywhere-by-the-Sea'), (6, 6, 'Room 6: The Green Country'), (7, 7, "Room 7: Lover's Lookout"), (8, 8, 'Room 8: Iron Mountain'), (9, 9, "Room 9: Hitchhiker's Rest"), (10, 10, '0: a blank wall. The Clerk apologizes for the mix-up.')],
      '<p>At Register 5–6 the next door the offender opens leads to a different room than its number says.</p>')
table('Register Reactions (draw by current marks)', '1d10', [
 (1, 2, 'Takes notice: the lights flicker and the jukebox skips to a different song. The offender\'s next vulgar Effect suffers +1 difficulty.'),
 (3, 4, 'Objects: the nearest door to the offender slams and locks; they lose their next action. A card plus Arete (diff 6), or Matter 2/Entropy 2, opens it.'),
 (5, 6, 'Shifts: rooms swap places. The next door the offender opens leads to a different room (roll Register: Shifts).'),
 (7, 8, 'Evicts: the offender is put out on the road shoulder and must search for the motel again (a card-bearer needs two turns). Clock +1.'),
 (9, 10, 'No Vacancy: VACANCY flips to NO. Every door locks; each new mark advances the clock. At 10 everyone outside Room 0 is ejected; clock +2.')],
 '<p>Not random: use the result that matches the Register\'s current marks when an act pushes it over a threshold. Apply it to whoever caused the mark. Add a mark for each vulgar Effect, overt post-1968 tech, botch, or damage; remove one per act of hospitality or repair (once per character per scene). It cools by 1 per quiet scene (three turns during the Mending).</p>')
table('Mending: Shifted success (random Need)', '1d4', [(1, 1, 'The Light'), (2, 2, 'The Curtain'), (3, 3, 'The Door'), (4, 4, 'The Slab')], '<p>Register 5–6 during the Mending: the switchboard\'s labels swap; the offender\'s next success lands on a random Need.</p>')
table('Backlash at the Starlite', '1d3', [(1, 1, '1–5 points: bashing damage as the switchboard shocks the caster, or a Paradox Flaw such as every radio near them playing 1968 for a day.'), (2, 2, '6–10 points: the Need they were mending loses 2 successes, and the motel adds a Register mark.'), (3, 3, "11+ points: the motel evicts the caster. The nearest door opens onto their own Paradox Realm; they're out of the Mending until they find its non-magickal exit.")], '<p>Choose by the size of the backlash (ruling).</p>')
table('The Jukebox (1968)', '1d5', [(1, 1, 'Hey Jude'), (2, 2, 'Mrs. Robinson'), (3, 3, 'Hello, I Love You'), (4, 4, "Jumpin' Jack Flash"), (5, 5, 'The Weight')], '<p>Plays on its own; loudest outside Room 9. Feeding it a quarter removes one Register mark.</p>')

# --------------------------------------------------------------------------- macros
MACROS = []
fm = folder('The Starlite', 'Macro', sort=100, color='#c4302c')
def macro(name, cmd, img):
    MACROS.append({'_id': ID('macro', name), 'name': name, 'type': 'script', 'img': img, 'command': cmd, 'scope': 'global', 'folder': fm, 'sort': len(MACROS) * 100, 'ownership': {'default': 0}, 'flags': {}, '_stats': dict(STATS), 'author': None})
TRACK = r'''// %(title)s tracker. Stores its value on this macro.
const key = "%(key)s", max = %(max)d, label = "%(title)s";
const cur = this.getFlag("world", key) ?? 0;
const show = async (v) => {
  const pips = Array.from({length: max}, (_, i) => i < v ? "■" : "□").join(" ");
  ChatMessage.create({speaker: {alias: "The Starlite"}, whisper: ChatMessage.getWhisperRecipients("GM"),
    content: `<h3>${label}: ${v} / ${max}</h3><p style="font-size:1.4em;letter-spacing:2px">${pips}</p>%(note)s`});
};
new foundry.applications.api.DialogV2({
  window: {title: label},
  content: `<p>Current ${label}: <strong>${cur}</strong> / ${max}</p>`,
  buttons: [
    {action: "dec", label: "−1", callback: async () => { const v = Math.max(0, cur - 1); await this.setFlag("world", key, v); show(v); }},
    {action: "inc", label: "+1", default: true, callback: async () => { const v = Math.min(max, cur + 1); await this.setFlag("world", key, v); show(v); }},
    {action: "reset", label: "Reset", callback: async () => { await this.setFlag("world", key, 0); show(0); }}
  ]
}).render({force: true});'''
macro('Register Track (0–10)', TRACK % {'title': 'The Register', 'key': 'register', 'max': 10, 'note': '<p><em>1–2 Notice · 3–4 Objects · 5–6 Shifts · 7–8 Evicts · 9–10 No Vacancy</em></p>'}, 'icons/svg/book.svg')
macro('Containment Clock (0–6)', TRACK % {'title': 'Containment Clock', 'key': 'clock', 'max': 6, 'note': '<p><em>3: Lena and Ruiz try Room 0 · 4: AFET 3, sweepers authorized · 6: the Device deploys, Node seized</em></p>'}, 'icons/svg/clockwork.svg')

# --------------------------------------------------------------------------- scenes
MAPS = json.load(open(S + '/build/maps.json'))
SCENES = []
fs = folder('The Rooms That Weren\'t There', 'Scene', sort=100, color='#c4302c')
fs_pw = folder('Pocket Worlds (the Nine Doors)', 'Scene', fs, sort=500)
fs_th = folder('Theater of the Mind', 'Scene', fs, sort=600)
def jl_by(name): return [j for j in JOURNALS if j['name'] == name][0]
def page_of(jname, pname):
    j = jl_by(jname)
    for p in j['pages']:
        if p['name'].startswith(pname): return j['_id'], p['_id']
    return j['_id'], None
CH2 = '02 · Chapter Two: The Office and the Nine Doors'; CH3 = '03 · Chapter Three: The Amalgam'; CH4 = '04 · Chapter Four: The Working in Room 0'

def scene(name, img, w, h, grid=100, gtype=1, walls=(), lights_=(), notes=(), darkness=0.0, sort=0, folder_id=fs, nav=True, global_light=True, thumb=None, journal_id=None):
    sid = ID('scene', name)
    ws = []
    for k, wl in enumerate(walls):
        d = {'_id': ID('wall', sid, str(k)), 'c': wl['c'], 'light': wl.get('light', 20), 'move': wl.get('move', 20), 'sight': wl.get('sight', 20), 'sound': wl.get('sound', 20),
             'dir': 0, 'door': wl.get('door', 0), 'ds': wl.get('ds', 0), 'flags': {}}
        ws.append(d)
    ls = []
    for k, l in enumerate(lights_):
        cfg = {'bright': l['bright'], 'dim': l['dim'], 'color': l['color'], 'alpha': l['alpha'], 'angle': 360}
        if l.get('anim'): cfg['animation'] = l['anim']
        ls.append({'_id': ID('light', sid, str(k)), 'x': l['x'], 'y': l['y'], 'config': cfg, 'walls': True, 'vision': False, 'hidden': False, 'flags': {}})
    ns = []
    for k, (x, y, text, jid, pid) in enumerate(notes):
        ns.append({'_id': ID('note', sid, str(k)), 'entryId': jid, 'pageId': pid, 'x': x, 'y': y, 'texture': {'src': 'icons/svg/book.svg', 'tint': '#ffd27a'}, 'iconSize': 48, 'text': text, 'fontSize': 32, 'textAnchor': 1, 'global': False, 'flags': {}})
    sc = {'_id': sid, 'name': name, 'active': False, 'navigation': nav, 'navOrder': sort, 'navName': '', 'background': {'src': img}, 'foreground': None, 'thumb': thumb,
          'width': w, 'height': h, 'padding': 0.1 if gtype else 0, 'initial': None, 'backgroundColor': '#000000',
          'grid': {'type': gtype, 'size': grid, 'style': 'solidLines', 'thickness': 1, 'color': '#000000', 'alpha': 0.15, 'distance': 5, 'units': 'ft'},
          'tokenVision': bool(gtype), 'environment': {'darknessLevel': darkness, 'globalLight': {'enabled': global_light}},
          'initialLevel': 'defaultLevel0000',
          'levels': [{'_id': 'defaultLevel0000', 'name': 'Level', 'elevation': {'bottom': 0, 'top': 20}, 'background': {'color': '#000000', 'src': img, 'tint': '#ffffff', 'alphaThreshold': 0.75},
                      'foreground': {'src': None, 'tint': '#ffffff', 'alphaThreshold': 0.75}, 'fog': {'src': None},
                      'textures': {'anchorX': 0.5, 'anchorY': 0.5, 'offsetX': 0, 'offsetY': 0, 'fit': 'fill', 'scaleX': 1, 'scaleY': 1, 'rotation': 0},
                      'visibility': {'levels': []}, 'sort': 0, 'flags': {}}],
          'drawings': [], 'tokens': [], 'lights': ls, 'notes': ns, 'sounds': [], 'templates': [], 'tiles': [], 'walls': ws, 'regions': [],
          'playlist': None, 'playlistSound': None, 'journal': journal_id, 'journalEntryPage': None, 'weather': '', 'folder': folder_id, 'sort': sort,
          'ownership': {'default': 0}, 'flags': {}, '_stats': dict(STATS)}
    SCENES.append(sc); return sc

G = 100
def N(x, y, text, jname, pname):
    jid, pid = page_of(jname, pname); return (x * G, y * G, text, jid, pid)
night_notes = [
 N(8.2, 8.0, 'The Office', CH2, 'The Witness'), N(12.2, 7.2, 'Room 0', CH4, 'Room 0'), N(11.5, 10.6, 'The Clues (desk, register, pegboard)', CH2, 'The Clues'),
 N(24.5, 17.5, 'Pool drain: where the Node wells up', CH3, 'The Motor Court'), N(7.5, 25.0, 'The roadside board', CH2, 'The Ruin by the Road'),
 N(37.5, 10.4, 'The camp nobody struck', CH2, 'The Ruin by the Road'), N(12, 21.8, 'Neon star and VACANCY sign', CH2, 'Finding the Starlite'),
 N(6.1, 1.2, 'Lane to the Teague house', CH2, 'The House on the Hill'), N(33, 25.3, 'The Detour (vans)', CH3, 'The Detour')]
for n, sph, nick, pc, need in PEG:
    x = 16 + (n - 2) * ROOMW if False else 16 + (n - 2) * ((35.0 - 16) / 9) + ((35.0 - 16) / 9) / 2
    night_notes.append(N(x, 8.2, f'Room {n}: {pc}', CH2, f'Room {n}:'))
m = MAPS['awake']
scene('The Starlite Motor Court (Night)', f'{P}/maps/{m["file"]}', m['w'], m['h'], walls=m['walls'], lights_=m['lights'], notes=night_notes, darkness=0.85, sort=200, global_light=False, journal_id=jl_by(CH2)['_id'])
m = MAPS['ruin']
scene('The Ruin at Mile 31 (Sleeper View)', f'{P}/maps/{m["file"]}', m['w'], m['h'], walls=[w for w in m['walls'] if not w.get('door')] , notes=[N(7.5, 25.0, 'The roadside board', CH2, 'The Ruin by the Road'), N(8.5, 9.5, 'The ruined office and Della\'s rack', CH2, 'The Ruin by the Road'), N(37.5, 10.4, 'The camp nobody struck', CH2, 'The Ruin by the Road')], darkness=0.55, sort=100, global_light=True)
m = MAPS['house']
scene('The Teague House', f'{P}/maps/{m["file"]}', m['w'], m['h'], walls=m['walls'], lights_=m['lights'], notes=[N(11.5, 6, "Della's unfinished reading", CH2, 'The House on the Hill'), N(30.5, 3.6, "Mother's window", CH2, 'The House on the Hill')], darkness=0.9, sort=300, global_light=False)
for k, (n, sph, nick, pc, need) in enumerate(PEG):
    slug = {2: 'room-2-thunder-flats', 3: 'room-3-glory-falls', 4: 'room-4-old-christmas', 5: 'room-5-everywhere-by-the-sea', 6: 'room-6-the-green-country', 7: 'room-7-lovers-lookout', 8: 'room-8-iron-mountain', 9: 'room-9-hitchhikers-rest', 10: 'room-10-lucky-jacks'}[n]
    jid, pid = page_of(CH2, f'Room {n}:')
    scene(f'Room {n}: {pc} ({sph})', f'{P}/postcards/{slug}.webp', 1500, 1000, gtype=0, folder_id=fs_pw, sort=1000 + k, nav=False, journal_id=jid, notes=[(750, 900, f'Room {n}: {nick}', jid, pid)])
for k, (nm, img, w, h) in enumerate([('Mile 31: What a Sleeper Sees', 'sleeper-ruin.webp', 1280, 720), ('The Starlite, as the Awakened See It', 'starlite-awakened.webp', 1200, 1600),
                                     ('The Detour', 'the-detour.webp', 1152, 864), ('The Night Clerk', 'night-clerk.webp', 1200, 1600), ('The Teague House on the Hill', 'teague-house.webp', 1200, 1600),
                                     ("Mother's Window", 'mothers-window.webp', 1200, 1600), ('The Camp Nobody Struck', 'camp-nobody-struck.webp', 1152, 864)]):
    from PIL import Image
    iw, ih = Image.open(f'{M}/assets/art/{img}').size
    scene(nm, f'{P}/art/{img}', iw, ih, gtype=0, folder_id=fs_th, sort=2000 + k, nav=False)

# --------------------------------------------------------------------------- errata
sys.path.insert(0, S + '/build')
from errata import apply_errata, ERRATA_PAGE
used, missing = apply_errata(JOURNALS)
print('errata applied', sum(used.values()), 'missing', missing)
journal('Errata: Rules-Review Corrections', [jpage('Corrections Applied', ERRATA_PAGE, 0)], fj_ref, sort=150)
# --------------------------------------------------------------------------- write sources
ITEMS = [W_R, W_A, W_T, W_S, W_I, ARMOR, D_TRANSIT, D_SAMPLER, D_BIOSCAN, D_RADIO, D_CLIP, D_DEVICE] + list(R.values()) + CARDS + BG_ITEMS + CHARM_ITEMS
fi_cards = folder('The Starlite Keys', 'Item', sort=100, color='#c4302c'); fi_gear = folder('Agent Gear and Devices', 'Item', sort=200, color='#3c3c46')
fi_proc = folder('Procedures', 'Item', sort=300); fi_bg = folder('The Starlite as a Chantry', 'Item', sort=400, color='#268c8a'); fi_ch = folder('Night Clerk Charms', 'Item', sort=500)
for it in ITEMS:
    it['folder'] = fi_cards if it in CARDS else fi_proc if it['type'] == 'Rote' else fi_bg if it in BG_ITEMS else fi_ch if it in CHARM_ITEMS else fi_gear

HIER = {'actors': ['items', 'effects'], 'items': ['effects'], 'journal': ['pages', 'categories'], 'tables': ['results'],
        'scenes': ['levels', 'drawings', 'tokens', 'lights', 'notes', 'sounds', 'templates', 'tiles', 'walls', 'regions']}
def keyify(doc, coll, prefix_coll=None, prefix_id=None):
    if prefix_coll is None: doc['_key'] = f'!{coll}!{doc["_id"]}'
    else: doc['_key'] = f'!{prefix_coll}.{coll}!{prefix_id}.{doc["_id"]}'
    for sub in HIER.get(coll, []):
        for e in doc.get(sub, []) or []:
            keyify(e, sub, coll if prefix_coll is None else f'{prefix_coll}.{coll}', doc['_id'] if prefix_id is None else f'{prefix_id}.{doc["_id"]}')
def write(packname, docs, coll, typ_folders):
    d = f'{SRC}/{packname}'; os.makedirs(d, exist_ok=True)
    for doc in docs:
        doc = copy.deepcopy(doc); keyify(doc, coll)
        fn = re.sub(r'[^A-Za-z0-9]+', '_', doc['name'])[:50] + '_' + doc['_id'] + '.json'
        json.dump(doc, open(f'{d}/{fn}', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for (t, n), f in FOLD.items():
        if t in typ_folders:
            f = copy.deepcopy(f); f['_key'] = f'!folders!{f["_id"]}'
            json.dump(f, open(f'{d}/folder_{f["_id"]}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

write('rtwt-actors', ACTORS, 'actors', ['Actor'])
write('rtwt-items', ITEMS, 'items', ['Item'])
write('rtwt-journals', JOURNALS, 'journal', ['JournalEntry'])
write('rtwt-scenes', SCENES, 'scenes', ['Scene'])
write('rtwt-tables', TABLES, 'tables', ['RollTable'])
write('rtwt-macros', MACROS, 'macros', ['Macro'])

# Adventure document (one-click import)
adv = {'_id': ID('adventure', 'main'), 'name': "The Rooms That Weren't There", 'img': f'{P}/art/starlite-awakened.webp',
       'caption': 'An introductory adventure for Mage: The Ascension 20th Anniversary Edition',
       'description': f'<p><img src="{P}/art/cover-title.webp"></p><p>Four strangers follow tarot dreams to the Starlite Motor Court, an abandoned 1960s roadside motel at Mile 31 of old State Route 9. Behind its doors, rooms open onto places that should not exist. A Technocratic amalgam arrives halfway through the night disguised as a county condemnation crew.</p><p>For four newly Awakened mages (Arete 1–2), one 3–4 hour session. Importing creates the journals, handouts, actors, items, scenes, roll tables and macros in their own folders.</p>',
       'actors': ACTORS, 'items': ITEMS, 'journal': JOURNALS, 'scenes': SCENES, 'tables': TABLES, 'macros': MACROS, 'cards': [], 'playlists': [], 'combats': [],
       'folders': list(FOLD.values()), 'sort': 0, 'flags': {}, '_stats': dict(STATS), 'folder': None}
d = f'{SRC}/rtwt-adventure'; os.makedirs(d, exist_ok=True)
adv2 = copy.deepcopy(adv); adv2['_key'] = f'!adventures!{adv2["_id"]}'
json.dump(adv2, open(f'{d}/The_Rooms_That_Werent_There_{adv2["_id"]}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('actors', len(ACTORS), 'items', len(ITEMS), 'journals', len(JOURNALS), 'pages', sum(len(j['pages']) for j in JOURNALS), 'scenes', len(SCENES), 'tables', len(TABLES), 'macros', len(MACROS))
