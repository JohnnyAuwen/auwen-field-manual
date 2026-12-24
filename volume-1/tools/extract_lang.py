"""One-time importer for the 47 language pages of the v08 draft -> data/languages.json"""
import sys, re, json, pymupdf as fitz
d = fitz.open(sys.argv[1])
LABELS = ["YES","NO","PLEASE","THANKS","SORRY","EXCUSE ME","HELP!","EMERGENCY","WHERE IS…?","HOW MUCH?","WATER","TOILET","DON'T UNDERSTAND","DO YOU SPEAK ENGLISH?","I NEED A DOCTOR"]
KEYS = ["yes","no","please","thanks","sorry","excuse","help","emergency","where","howmuch","water","toilet","dontunderstand","english","doctor"]
out = []
for pn in range(157, 204):
    p = d[pn-1]
    words = []
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for sp in l['spans']:
                if sp['text'].strip(): words.append((sp['bbox'][1], sp['bbox'][0], sp['text'], sp['size'], sp['font']))
    words.sort()
    title = [w for w in words if 'Bold' in w[4] and w[3] >= 9][0][2].strip()
    ty = [w for w in words if w[2].strip()==title][0][0]
    endo = ' '.join(w[2].strip() for w in words if ty+5 < w[0] < ty+22 and w[1] < 240).strip()
    # numbers block: text between 'NUMBERS' and 'S AY'
    numy = [w[0] for w in words if w[2].strip().startswith('NUMBERS')][0]
    sayy = [w[0] for w in words if w[2].replace(' ','')=='SAY'][0]
    say_x = [w[1] for w in words if w[2].replace(' ','')=='SAY'][0]
    read_x = [w[1] for w in words if w[2].replace(' ','').startswith('READ')]
    read_x = read_x[0] if read_x else 999
    numtxt = ' '.join(w[2] for w in words if numy-1 <= w[0] < sayy-2 and w[1] < 250).replace('NUMBERS','').strip()
    rows = [w for w in words if w[0] > sayy+3 and w[0] < 445 and not (w[1] > 250)]
    # assign by label anchors
    anchors = []
    for w in rows:
        if w[1] < say_x-5:
            anchors.append(w)
    labs = []
    cur = None
    for w in anchors:
        t = w[2].strip()
        if cur and abs(w[0]-cur[0]) < 9 and (cur[1]+' '+t).strip() in ' '.join(LABELS):
            cur = (cur[0], cur[1]+' '+t); labs[-1] = cur; continue
        cur = (w[0], t); labs.append(cur)
    labs = [l for l in labs if l[1] in LABELS]
    ph = {}
    for i,(y,lab) in enumerate(labs):
        y2 = labs[i+1][0]-1 if i+1 < len(labs) else 445
        say = ' '.join(w[2].strip() for w in rows if y-3 <= w[0] < y2-1 and say_x-5 <= w[1] < read_x-3)
        rd = ' '.join(w[2].strip() for w in rows if y-3 <= w[0] < y2-1 and w[1] >= read_x-3)
        ph[KEYS[LABELS.index(lab)]] = {'say': say.strip(), 'read': rd.strip()}
    nums = re.findall(r'(\d+)\s+(.+?)\s*(?=·|$)', numtxt)
    out.append({'code': f"LG-{pn-155:02d}", 'name': title, 'endonym': endo, 'numbers_raw': numtxt,
                'numbers': {k: v.strip() for k, v in nums}, 'phrases': ph})
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
print(len(out), [ (o['name'], len(o['phrases']), len(o['numbers'])) for o in out])
