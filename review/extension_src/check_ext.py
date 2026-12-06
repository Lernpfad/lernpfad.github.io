#!/usr/bin/env python3
"""Checks for the B2/C1 extension units (beyond validate.py). Usage: check_ext.py [LEVEL uNN ...]  (default: all u11–u30)"""
import json, glob, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from bare import bare
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'content', 'de-en')
files = sorted(glob.glob(C + '/*/u*.json'))
new = [f for f in files if re.search(r'/(B2|C1)/u(1[1-9]|2\d|30)\.json$', f)]
old = [f for f in files if f not in new]
heads = collections.defaultdict(list)
for f in old:
    for w in json.load(open(f)).get('words', []): heads[bare(w['t'])].append(f.split('de-en/')[1][:-5])
problems = 0
def P(f, msg):
    global problems; problems += 1; print(f.split('de-en/')[1][:-5], '|', msg)
wc = lambda s: len(s.split())
for f in new:
    d = json.load(open(f)); lv = d['level']
    W = d['words']
    import os
    HAVE = set(''.join(chr(int(x, 16)) for x in f2[:-4].split('-')) for f2 in os.listdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'docs', 'img', 'e')) if f2.endswith('.svg'))
    for e in [d['emoji']] + [w.get('emoji') for w in d['words']]:
        if e and e.replace('\ufe0f', '') not in HAVE: P(f, f'no picture for emoji {e}')
    if len(W) != 16: P(f, f'words {len(W)}')
    for w in W:
        b = bare(w['t'])
        if heads[b]: P(f, f"headword '{w['t']}' already in {heads[b]}")
        heads[b].append(f.split('de-en/')[1][:-5])
        stem = re.sub(r'(en|n|e|er|es)$', '', b.split()[-1])[:5].lower()
        if stem and stem not in w['ex']['t'].lower() and len(b.split()) == 1: P(f, f"example may not use '{w['t']}': {w['ex']['t'][:50]}")
        if wc(w['ex']['t']) > 22: P(f, f"long example ({wc(w['ex']['t'])} words): {w['t']}")
    if len(d['phrases']) != 8: P(f, f"phrases {len(d['phrases'])}")
    n = len(d['dialogue']['lines'])
    if not 9 <= n <= 12: P(f, f'dialogue lines {n}')
    sps = [l['sp'] for l in d['dialogue']['lines']]
    if any(a == b for a, b in zip(sps, sps[1:])): P(f, 'dialogue: same speaker twice in a row')
    for g in d['grammar']:
        X = g['exercises']
        if len(X) != 8: P(f, f"{g['id']}: {len(X)} exercises")
        if sum(1 for x in X if x.get('cue')) < 2: P(f, f"{g['id']}: fewer than 2 production items")
        if len(g.get('examples', [])) < 3: P(f, f"{g['id']}: examples < 3")
        for i, x in enumerate(X):
            q = f"{g['id']} ex{i+1}"
            if x['type'] != 'order' and not x.get('why'): P(f, q + ': no why')
            if x['type'] == 'choice':
                if len(x['options']) != 3: P(f, q + f": {len(x['options'])} options")
                if x['t'].strip() != '___' and x['t'].count('___') != 1: P(f, q + ': gap count')
            if x['type'] == 'type':
                if x['t'].count('___') != 1: P(f, q + ': gap count')
                for a in x['answer']:
                    if x.get('cue') and x['t'].replace('___', a).strip().lower() == x['cue'].strip().lower(): P(f, q + ': answer equals cue')
            for k in ('t', 'cue'):
                if re.search(r'\([^)]*\)', x.get(k, '')): P(f, q + f': brackets in {k}')
    r = d['reading']; words = sum(wc(s['t']) for s in r['text'])
    lo = 220 if lv == 'B2' else 250
    if words < lo: P(f, f'reading only {words} words')
    if len(r['questions']) != 5: P(f, f"reading questions {len(r['questions'])}")
    ans = [q['answer'] for q in r['questions']]
    if len(set(ans)) == 1: P(f, 'reading: all answers at the same position')
    for q in r['questions']:
        if len(q['options']) != 3: P(f, 'reading question without 3 options')
    if len(d['sentences']) != 8: P(f, f"sentences {len(d['sentences'])}")
    if sum(1 for s in d['sentences'] if wc(s['t']) <= 8) < 4: P(f, 'fewer than 4 short sentences (≤ 8 words)')
    sp = d.get('speaking')
    if not sp: P(f, 'no speaking part')
    else:
        if not 6 <= len(sp['lines']) <= 8: P(f, f"speaking lines {len(sp['lines'])}")
        if len(sp['prompts']) != 3: P(f, f"speaking prompts {len(sp['prompts'])}")
        for q in sp['prompts']:
            if wc(q['a']['t']) > 45: P(f, f"model answer long ({wc(q['a']['t'])} words)")
    txt = json.dumps(d, ensure_ascii=False)
    for bad in ('Neda', '%', '€', '&', ' - '):
        if bad in txt: P(f, f"contains {bad!r}")
    for o in re.findall(r'"t": "([^"]*)"', txt):
        if re.search(r'[a-zäöü]\s{2,}|\s[.,!?]', o): P(f, f'spacing: {o[:50]}')
    # the same German sentence twice in one unit (other than words' own text)
    seen = collections.Counter(re.findall(r'"t": "([^"]{18,})"', txt))
    for s, c in seen.items():
        if c > 1: P(f, f'sentence {c}×: {s[:60]}')
    print(f.split('de-en/')[1][:-5], 'reading', words, 'words; title', d['title']['t'])
print('problems:', problems)
