b=open('build_module.py',encoding='utf-8').read()
def rep(old,new):
    global b
    assert b.count(old)>=1, old[:70]
    b=b.replace(old,new)
rep("""        if tech:
            for k, lab in [('correspondence', 'wod.spheres.data'), ('prime', 'wod.spheres.primal')]:""","""        if tech:
            for k, lab in [('correspondence', 'wod.spheres.data'), ('prime', 'wod.spheres.primal')]:
                if tech is not True and k not in tech: continue""")
rep("""R['bioscan'], R['draw'], R['metabolic']], folder=fa_ag, tech=True))""","""R['bioscan'], R['draw'], R['metabolic']], folder=fa_ag, tech=False))""")
rep("""'draw': rote('Draw Sample (Procedure)', {'prime': 1}, 5, '<p><strong>Primal Utility 1, difficulty 5.</strong> She absorbs Quintessence from the Node at the pool drain; each success drains 1 point and advances the containment clock by one segment. Her sampler case bottles it.</p>'),""",
    """'draw': rote('Draw Sample (Procedure)', {'prime': 1}, 4, '<p><strong>Prime 1, difficulty 4</strong> (rules-review correction: Ruiz is a Progenitor and uses plain Prime; Rank 1 coincidental is difficulty 4). She absorbs Quintessence from the Node at the pool drain; each success drains 1 point and advances the containment clock by one segment. That advance is the clock\\'s Quintessence cost; it does not stack. Her sampler case bottles it.</p>'),""")
rep("""Two successes deflect one ranged attack.</p>'),""","""Two successes deflect one ranged attack. <strong>At the Starlite</strong> a visible deflection could not happen in a 1968 motel: treat it as vulgar (+1 Register mark).</p>'),""")
rep("""Against mages the difficulty is their Willpower + 3, so it is mostly a story he tells the world, not a weapon.</p><p><strong>Against the Mending:</strong> no roll;""","""If he aims it at one mage, the difficulty is their Willpower + 3, so it is mostly a story he tells the world, not a weapon.</p><p><strong>Against the Mending:</strong> no roll;""")
rep("""'<p>Each success also removes dice from the target\\'s pools for one turn (M20 p. 453; see the rules review in the Storyteller journal for the exact reading). Carried by Marcus Hale and Elena Ruiz.</p>""","""'<p>Removes two dice from the target\\'s pools for one turn per success (M20 p. 453). Carried by Marcus Hale and Elena Ruiz.</p>""")
rep("""TECH_NOTE = '<p><em>Technocratic names:</em> Enlightenment = Arete; Data = Correspondence; Primal Utility = Prime (M20 pp. 173, 524–526).""","""TECH_NOTE = '<p><em>Technocratic names:</em> Enlightenment = Arete; Data = Correspondence (M20 pp. 173, 524–525). Data normally needs targets on the grid; here the agents\\' survey gear and the motel\\'s switchboard count as technology on both ends (ruling). Dr. Ruiz uses plain Prime; Primal Utility is the Syndicate\\'s Sphere (M20 p. 526).""")
rep("""'each turn she succeeds, she bottles a point and the containment clock advances one segment.',""","""'each turn she succeeds, she bottles a point and the containment clock advances one segment (once; it does not stack with the Quintessence clock cost).',""")
rep("""'his counter-narrative adds +1 difficulty to the Weaver each turn he is active (no roll).',""","""'his counter-narrative adds +1 difficulty to the Weaver each turn he is active (no roll). A Mind strand that agrees with his story may turn that into +1 success on the Curtain instead (ruling).',""")
rep("""# --------------------------------------------------------------------------- write sources""","""# --------------------------------------------------------------------------- errata
sys.path.insert(0, S + '/build')
from errata import apply_errata, ERRATA_PAGE
used, missing = apply_errata(JOURNALS)
print('errata applied', sum(used.values()), 'missing', missing)
journal('Errata: Rules-Review Corrections', [jpage('Corrections Applied', ERRATA_PAGE, 0)], fj_ref, sort=150)
# --------------------------------------------------------------------------- write sources""")
open('build_module.py','w',encoding='utf-8').write(b)
print('patched')
