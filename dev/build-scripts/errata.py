# Rules-review errata applied to the generated journal HTML.
# Each entry: (description, old, new). Every 'old' must match at least once (checked by apply_errata).
E = lambda s: f'<span class="rtwt-errata" title="Rules-review correction">{s}</span>'

INTERFERE = ('<aside class="rtwt-sidebar rtwt-errata-box"><h3>Errata: How the Agents Interfere</h3>'
 '<p><strong>Agents attack the motel\'s pattern, not the casters</strong> <em>(ruling)</em>. Each agent works on the Starlite itself from their spot: Lena on the door, Ruiz on the drain, Hale on the story, Cho on the odds. That is why none of them needs to reach through Room 0\'s walls, and why the Correspondence barrier rule (M20 p. 513) does not limit their interference.</p>'
 '<p><strong>Ruiz:</strong> each success bottles 1 point and advances the clock <strong>once</strong>. That advance <em>is</em> the clock\'s "+1 per point of Quintessence taken"; the two do not stack.</p>'
 '<p><strong>Hale:</strong> his counter-story needs no roll against the Mending. (The Willpower + 3 difficulty applies only if he aims <em>Condemned</em> at a particular mage.) His story protects the motel from the world but tells the ritual the place is a ruin, which is why it slows the Weaver. A Mind strand that <em>agrees</em> with his story instead of fighting it may convert his interference that turn into +1 success on the Curtain <em>(ruling)</em>.</p>'
 '<p><strong>Lena:</strong> in the Mending use the table (one strand unravels, or +1 difficulty against a lone mage). Her success-subtraction applies to Correspondence Effects and to coming back through Room 0\'s door.</p></aside>')

HR1 = ('<aside class="rtwt-sidebar rtwt-errata-box"><h3>Using House Rule One (Witnessed Paradox) Here</h3>'
 '<p>"The motel is the witness" is this adventure\'s ruling. In M20 a witness is a Sleeper who is physically present (pp. 531, 547). It sits alongside your table\'s <strong>Rule One: Witnessed Paradox</strong>:</p>'
 '<ul><li><strong>Awakened onlookers roll as normal.</strong> Cabal-mates and agents who see a vulgar Effect that earns Paradox make their Rule One roll.</li>'
 '<li><strong>The Mending is a ritual,</strong> so Rule One rolls once, when it ends.</li>'
 '<li><strong>The motel itself never rolls.</strong> It reacts through the Register instead.</li></ul></aside>')

HR2 = ('<aside class="rtwt-sidebar rtwt-errata-box"><h3>Using House Rule Two (The Tarot Lifepath) Here</h3>'
 '<p>The Lifepath can produce Arete 3 and Sphere 3 characters, above this adventure\'s Mage Made Easy cap of 2. Pick one:</p>'
 '<ul><li><strong>Keep the reading.</strong> For each Arete-3 character, add +2 to the Mending target. If any are present, give Lena Data 3 (see Scaling).</li>'
 '<li><strong>Cap it for this one-shot.</strong> Lifepath results above 2 drop to 2 for this adventure only.</li></ul>'
 '<p>Either way, the Lifepath\'s trump draws can pick each player\'s dream card (Hermit, Luna, Chariot, Tower).</p></aside>')

ERRATA = [
 ('Unbelief quotation', '“things that cannot be must be hidden” (M20 p. 553)', E('what cannot be must be disguised or hidden (M20 p. 553)')),
 ('Unbelief as invisibility is a ruling', 'That is now part of what the place <em>is</em>.', 'That is now part of what the place <em>is</em> ' + E('(ruling)') + '.'),
 ('On-site antagonists', 'Capping the antagonists as well', E('Capping the on-site antagonists as well')),
 ('Paradox Realm escape page', 'always has a way out that needs no magick (M20 p. 552)', 'always has a way out that needs no magick ' + E('(M20 p. 553)')),
 ('Pocket-world escape page', 'escape that needs no magick (M20 p. 552)', 'escape that needs no magick ' + E('(M20 p. 553)')),
 ('Extra damage page', 'on the attack roll (M20 p. 413)', 'on the attack roll ' + E('(M20 p. 412)')),
 ('Kinetic Redirect page and vulgarity', '(M20 pp. 514– <em>Stress Analysis</em> 515). (Matter 1', E('(M20 pp. 515–516). At the Starlite a visible deflection is overt: treat it as vulgar (+1 Register mark).') + ' <em>Stress Analysis</em> (Matter 1'),
 ('Transmute Minor Forces page', 'Transmute Minor Forces, p. 515', 'Transmute Minor Forces, ' + E('p. 516')),
 ('Concealment added to the M20 list', '<strong>fuel, concealment, a portal, and an earthly anchor</strong> (M20 p. 111)', '<strong>fuel, a portal, and an earthly anchor</strong> (M20 p. 111), ' + E('plus <strong>concealment</strong>, which this adventure adds (ruling)')),
 ('Concealment in Appendix Two', 'The Mending\'s four Needs restored exactly those things:', 'The Mending\'s four Needs restored those things, ' + E('plus the concealment this adventure adds') + ':'),
 ('Common Effects pages', 'common Effects are listed on p. 509', 'common Effects are listed on ' + E('pp. 508–509')),
 ('Horizon Realm Spheres', 'five Spheres at 5', E('six Spheres at 5 (Correspondence, Forces, Life, Matter, Prime and Spirit, plus Entropy 3, Mind 3 and Time 4)')),
 ('Spent Tass', 'Spent, it is just a quarter (<em>How Do You DO That?</em> p. 44)', E('Spent, it crumbles to nothing, because spent Tass ceases to exist') + ' (<em>How Do You DO That?</em> p. 44)'),
 ('Horizon drift page', 'lost to the Horizon (M20 p. 112)', 'lost to the Horizon ' + E('(M20 p. 111)')),
 ('Talisman page', '(<em>Book of Secrets</em> pp. 143–146; M20 p. 328)', '(<em>Book of Secrets</em> ' + E('p. 148') + '; M20 p. 328)'),
 ('Sources cited', '<em>The Book of Secrets:</em> pp. 62–64, 143–146.', '<em>The Book of Secrets:</em> pp. 62–64, 143–146, ' + E('148') + '.'),
 ('Key tracing page', 'keyholder (M20 p. 513)', 'keyholder ' + E('(M20 p. 504)')),
 ('Camcorder needs Forces 2', 'or Forces 1 for a moment\'s charge', 'or ' + E('Forces 2') + ' for a moment\'s charge'),
 ('Tass needs Prime 1', '<strong>Prime 1 or Matter 1:</strong>', '<strong>' + E('Prime 1 (or Spirit 1)') + ':</strong>'),
 ('A Second Door needs Correspondence 4', 'Small Sanctuary tier, and a character with Correspondence 3', 'Small Sanctuary tier, and a character with ' + E('Correspondence 4 (a permanent gate takes 10+ successes, M20 p. 513)')),
 ('Pacification spray reading', 'Each success also removes two dice from the target\'s pools for one turn (M20 p. 453).', E('Removes two dice from the target\'s pools for one turn per success (M20 p. 453).')),
 ('Roadside-board count (Intro)', 'Hers is one of seven names on the roadside board', 'Hers is one of ' + E('seven posters') + ' on the roadside board'),
 ('Roadside-board count (What Lingers)', 'Seven people have vanished at the crossroads since 1968', E('Six people have vanished at the crossroads since 1968 (seven posters, eight names)')),
 ('Roadside-board count (Hook 13)', 'the seven names on the roadside board are its guests', E('the six people on the roadside board who vanished after 1968') + ' are its guests'),
 ('Unit numbering', 'guest units numbered 1 to 10', E('units numbered 1 to 10 (the office is unit 1)')),
 ('Roleplaying XP award', '<li><strong>Heroism (1):</strong>', '<li>' + E('<strong>Roleplaying (1):</strong> good, in-character roleplaying.') + '</li><li><strong>Heroism (1):</strong>'),
 ('Per-session XP maximum', 'and up to 4 at most', E('and up to 5 at most')),
 ('Sanctum XP cost', '<td>Background*</td><td>current rating × 3</td>', '<td>Background*</td><td>current rating × 3 ' + E('(Sanctum costs double, M20 pp. 324, 336)') + '</td>'),
 ('Diner outside the Sanctum', 'Sanctum +1, to •••, at 2 dots per dot', E('Arcane +1 through the Chantry pool; the diner is a Chantry facility, not Sanctum space (the Sanctum is capped at 500 sq ft, M20 p. 324)')),
 ('Penthouse is an exception', '<strong>Room 12, the Penthouse</strong>', '<strong>Room 12, the Penthouse</strong><br>' + E('<em>(ruling: an exception to the Rank 2 Limits sidebar)</em>')),
 ('Wellspring is an exception', '<td><strong>Wake the Wellspring</strong></td>', '<td><strong>Wake the Wellspring</strong><br>' + E('<em>(ruling: an exception to the Rank 2 Limits sidebar)</em>') + '</td>'),
 ('Odds table is optimistic', '(<em>designer\'s estimate</em>, not a rule).', '(<em>designer\'s estimate</em>, not a rule). ' + E('An independent re-simulation came out lower for small circles (a lone mage about 60–75%, two mages about 85–94%), so treat the table as optimistic for one or two mages.')),
 ('Ruiz uses Prime', '<strong>Spheres:</strong> Life ••, Primal Utility (Prime) •, Matter •', '<strong>Spheres:</strong> Life ••, ' + E('Prime •') + ', Matter •'),
 ('Draw Sample difficulty and clock', '<em>Draw Sample</em> (Primal Utility 1, difficulty 5): she absorbs Quintessence from the Node; each success drains 1 point and advances the clock by one segment', '<em>Draw Sample</em> ' + E('(Prime 1, difficulty 4)') + ': she absorbs Quintessence from the Node; each success drains 1 point and advances the clock by one segment ' + E('(this is the clock\'s Quintessence cost; it does not stack)')),
 ('Technocratic Sphere names', ' and Primal Utility for Prime (M20 p. 526).', E('. Dr. Ruiz is a Progenitor, so she uses plain Prime; Primal Utility is the Syndicate\'s version (M20 p. 526). Data normally needs the target to be on the grid (M20 p. 524); here the agents\' survey gear and the motel\'s switchboard count as technology on both ends of the link (ruling, after M20 p. 525).')),
 ('Condemned roll', 'so it is mostly a story he tells the world, not a weapon', 'so it is mostly a story he tells the world, not a weapon. ' + E('Against the Mending it needs no roll; the Willpower + 3 difficulty applies only when he aims it at one mage')),
 ('Witness is a ruling (Ch. 2)', 'Vulgar and witnessed:', 'Vulgar and witnessed ' + E('(ruling: M20 counts only Sleepers who are present, pp. 531, 547)') + ':'),
 ('Witness is a ruling (Ch. 4)', '<strong>The motel is the witness.</strong>', '<strong>The motel is the witness</strong> ' + E('(ruling)') + '.'),
 ('Interference explanation (Ch. 3)', '<strong>How the agents interfere from outside:</strong> each agent interferes', '<strong>How the agents interfere from outside:</strong> ' + E('they attack the motel\'s pattern, not the casters, so the barrier rule above does not apply to them (ruling).') + ' Each agent interferes'),
 ('Interference sidebar (Ch. 4)', '<h3>Agent Interference</h3>', '<h3>Agent Interference</h3>' + INTERFERE),
]
# page-level additions: (journal name prefix, page name prefix, html appended)
APPEND = [
 ('02 ·', 'The Witness', HR1),
 ('00 ·', 'About This Adventure', HR2),
]

def apply_errata(journals):
    used = {d: 0 for d, _, _ in ERRATA}
    for j in journals:
        if j['name'].startswith('Rules Review'): continue
        for p in j['pages']:
            c = (p.get('text') or {}).get('content')
            if not c: continue
            for d, old, new in ERRATA:
                if old in c:
                    used[d] += c.count(old); c = c.replace(old, new)
            for jn, pn, extra in APPEND:
                if j['name'].startswith(jn) and p['name'].startswith(pn):
                    c += extra; used.setdefault('append:' + pn, 0); used['append:' + pn] += 1
            p['text']['content'] = c
    missing = [d for d, n in used.items() if n == 0]
    return used, missing

ERRATA_PAGE = '<h2>Rules-Review Corrections Applied</h2><p>These corrections from the rules review were applied to the journals, character sheets and items. Corrected text is <span class="rtwt-errata">highlighted like this</span>; hover for a note. The original adventure files are unchanged.</p><ul>' + ''.join(f'<li>{d}</li>' for d, _, _ in ERRATA) + '<li>House Rule One sidebar (The Witness page)</li><li>House Rule Two sidebar (About This Adventure page)</li><li>Agent sheets: Ruiz uses plain Prime and Draw Sample is difficulty 4; Kinetic Redirect is vulgar at the Starlite; Condemned needs no roll against the Mending; pacification spray wording.</li></ul>'
