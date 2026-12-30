"""FM section: cover, ICE card, how to use, contents (late-bound), quick reference ×2, data & sources."""
import html, build
E = html.escape
RED = '#D2232A'

def cover_svg():
    W, H = 101, 171
    g = []
    for x in range(3, W - 2, 3): g.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="#e2e2e2" stroke-width=".12"/>')
    for y in range(3, H - 2, 3): g.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#e2e2e2" stroke-width=".12"/>')
    g.append(f'<rect x="0" y="0" width="{W}" height="30" fill="#000"/>')
    g.append(f'<rect x="9" y="87" width="75" height="27" rx="4.5" fill="{RED}"/>')
    y0 = H - 3
    for mm in range(0, 86):
        L = 4 if mm % 10 == 0 else (2.6 if mm % 5 == 0 else 1.5)
        x = 6 + mm
        g.append(f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y0-L}" stroke="#000" stroke-width=".16"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" style="position:absolute;left:0;top:0">{"".join(g)}</svg>'

COVERDESC = {'EM': 'emergency medicine', 'SV': 'survival', 'AG': 'grow & raise food', 'CR': 'craft · repair · power', 'NV': 'navigate · signal · radio',
             'FA': 'firearms reference', 'CV': 'measures', 'MA': 'math & science', 'NT': 'network & IT', 'LG': '47 languages',
             'WD': 'maps · dialing · time', 'CO': '196 countries', 'PH': 'photography'}

def cover_text():
    secs = [(c, COVERDESC.get(c, n.lower())) for c, n, g, t in build.SECTIONS if g]
    h = (len(secs) + 1) // 2
    rows = [[secs[i]] + ([secs[i + h]] if i + h < len(secs) else []) for i in range(h)]
    t = ['<div class="cv">',
         '<div class="cv1">AUWEN · VOL. I · v11.3 · 2026-12</div>',
         '<div class="cv2">EDGE-INDEXED · SEWN · 95 × 165 MM</div>',
         '<div class="cvt">FIELD<br>MANUAL</div>',
         '<div class="cvj"><span class="f-jp">野外便覧</span> &nbsp;for when the internet, the grid and the phone are gone</div>',
         '<div class="cvp">DON\'T PANIC</div>',
         '<div class="cvq">in large, friendly letters</div>',
         '<table class="cvs"><tbody>' + ''.join('<tr>' + ''.join(f'<td{" class=r" if c == "EM" else ""}>{c}</td><td>{E(d)}</td>' for c, d in row) + '</tr>' for row in rows) + '</tbody></table>',
         '<div class="cvr">' + ''.join(f'<span style="left:{6 + k*10 - 1.5}mm">{k}</span>' for k in range(1, 9)) + '<span style="left:4.3mm">cm</span></div>',
         '</div>']
    return ''.join(t)

def cover(Page):
    body = cover_svg() + cover_text()
    tabs = ''.join(f'<div class="tab" style="top:{build.TAB_TOP + k*build.TAB_STEP:.2f}mm"><span class="tc">{c}</span><span class="tk">{build.SEC[c][2]}</span></div>'
                   for k, c in enumerate(build.TABBED))
    p = Page('FM', 'FM-00', 'COVER', '', f'<div class="covertabs">{tabs}</div>' + body, kind='raw', opts={'index': ''})
    p.toc = False
    return p

ICE = [('FULL NAME', 1), ('DATE OF BIRTH · NATIONALITY · PASSPORT №', 1), ('ALLERGIES (DRUGS / FOOD / OTHER)', 2), ('CONDITIONS', 2), ('MEDICATIONS + DOSES', 2),
       ('ANTICOAGULANT  YES / NO  ·  IMPLANTS (PACEMAKER, JOINT, OTHER)', 1), ('TETANUS (YEAR) · OTHER VACCINES', 1), ('BLOOD TYPE (self-reported)', 1),
       ('ADVANCE DIRECTIVE / DNR  YES / NO  (WHERE FILED)', 1), ('EMERGENCY CONTACT 1 · NAME / RELATION / PHONE', 1), ('EMERGENCY CONTACT 2 · NAME / RELATION / PHONE', 1),
       ('TRAVEL INSURANCE · COMPANY / POLICY № / 24 h PHONE', 1), ('DOCTOR · PHONE', 1)]

def ice(Page):
    rows = ''.join(f'<div class="ice"><div class="il">{E(l)}</div>' + '<div class="iw"></div>' * n + '</div>' for l, n in ICE)
    body = ('<div class="box warn"><div class="bh">FIRST RESPONDERS: READ THIS PAGE</div><p>Written by the owner, in pencil, so it can be kept current. '
            'A self-reported blood type never guides a transfusion: it tells staff what to verify.</p></div>' + rows)
    return Page('FM', 'FM-01', 'IF I CANNOT SPEAK FOR MYSELF', 'Fill in with pencil. Update when anything changes.', body, jp='緊急連絡',
                opts={'index': 'ICE;in case of emergency;medical information'}, see=['EM-01', 'EM-00'])


def ops_pace(Page):
    body = (
        '<div class="box key"><div class="bh">OPSEC · PENCIL ONLY</div>'
        '<p>Fill in by hand in pencil. Never store keys, frequencies or addresses in cloud backups. No inventories or stash locations.</p></div>'
        '<table class="cond"><caption>FAMILY PACE COMMS PLAN (fill in blanks)</caption><tbody>'
        '<tr><td><b>P · Primary</b></td><td>Cell / SMS + Out-of-State Relay (local lines jam first; text beats voice).</td></tr>'
        '<tr><td><b>A · Alternate</b></td><td>GMRS Simplex (Ch 1–7 / 15–22) &amp; Phoenix Valley Repeaters.</td></tr>'
        '<tr><td><b>C · Contingency</b></td><td>Meshtastic LoRa mesh / Satellite messenger (Garmin / Apple SOS).</td></tr>'
        '<tr><td><b>E · Emergency</b></td><td>Ham 2 m (146.520) / 70 cm (446.000) &amp; HF NVIS (40/80 m).</td></tr>'
        '</tbody></table>'
        '<div class="ice"><div class="il">OUT-OF-STATE RELAY · NAME / PHONE</div><div class="iw"></div></div>'
        '<div class="ice"><div class="il">GMRS SIMPLEX CH · PRIVACY/CTCSS TONE</div><div class="iw"></div></div>'
        '<div class="ice"><div class="il">REPEATER 1 · FREQ / CTCSS / NAME</div><div class="iw"></div></div>'
        '<div class="ice"><div class="il">REPEATER 2 · FREQ / CTCSS / NAME</div><div class="iw"></div></div>'
        '<div class="ice"><div class="il">MESHTASTIC · CHANNEL NAME / PSK KEY</div><div class="iw"></div></div>'
        '<div class="ice"><div class="il">HAM SIMPLEX &amp; REPEATER FREQS (2m / 70cm / HF)</div><div class="iw"></div></div>'
        '<div class="ice"><div class="il">FAMILY CALLSIGNS (GMRS / AMATEUR)</div><div class="iw"></div></div>'
        '<div class="box warn" style="margin-top:1.5mm"><div class="bh">BATTERY-SAVING CHECK-IN SCHEDULE</div>'
        '<p>Radios <b>ON for 5 min</b> at the top of every <b>even hour</b> (00:00, 02:00 … MST). '
        'Transmit in order: <b>________ → ________ → ________</b>. '
        'Missed window? Retry at <b>+30 min</b> for 3 min, then power off.</p></div>'
    )
    return Page('FM', 'FM-02', 'FAMILY PACE COMMS & CHECK-IN', 'Primary, Alternate, Contingency, Emergency. Fill in by hand.',
                body, see=['FM-03', 'NV-10', 'NV-11'], opts={'index': 'PACE comms;family ops;GMRS;Meshtastic;check-in schedule'})

def ops_evac(Page):
    body = (
        '<table class="cond"><caption>BUG-IN vs. BUG-OUT TRIGGERS</caption><tbody>'
        '<tr><td><b>BUG IN (default)</b></td><td>Standard grid outage, supply disruption, civil unrest, dust storm. Stay home; shelter, water, shade, quiet profile.</td></tr>'
        '<tr><td><b class="r">BUG OUT (move)</b></td><td><b class="r">Approaching wildfire or hazmat plume</b> · <b class="r">unlivable heat/water failure</b> (no cooling/water &gt; 24 h) · <b class="r">direct local threat</b> or mandatory order.</td></tr>'
        '</tbody></table>'
        '<table class="cond" style="margin-top:1.5mm"><caption>RALLY POINTS &amp; DEAD-DROP (fill in by hand)</caption>'
        '<thead><tr><th style="width:17mm">node</th><th style="width:35mm">location / landmark</th><th>wait · then go to</th></tr></thead><tbody>'
        '<tr><td><b>Local A</b></td><td style="height:8.5mm"></td><td></td></tr>'
        '<tr><td><b>Local B</b></td><td style="height:8.5mm"></td><td></td></tr>'
        '<tr><td><b>Valley / Reg.</b></td><td style="height:8.5mm"></td><td></td></tr>'
        '<tr><td><b>Out-of-Area</b></td><td style="height:8.5mm"></td><td></td></tr>'
        '<tr><td><b>Dead-Drop</b></td><td style="height:8.5mm"></td><td></td></tr>'
        '</tbody></table>'
        '<div class="box warn" style="margin-top:1.5mm"><div class="bh">OFF-INTERSTATE EGRESS (PHOENIX)</div>'
        '<p><b class="r">BYPASS INTERSTATES &amp; LOOPS</b> (I-10, I-17, Loops 101, 202, 303): they choke in minutes. '
        'Use the <b>mile-grid surface arterials</b> (→ WD-20 / WD-21) and watch canal/river bridge bottlenecks.</p></div>'
        '<div class="ice"><div class="il">PRIMARY SURFACE-ROAD EGRESS ROUTE (NO FREEWAYS)</div><div class="iw"></div><div class="iw"></div></div>'
        '<div class="ice"><div class="il">ALTERNATE SURFACE-ROAD EGRESS ROUTE</div><div class="iw"></div><div class="iw"></div></div>'
    )
    return Page('FM', 'FM-03', 'EVACUATION, RALLY POINTS & EGRESS', 'Stay put by default. Leave early on surface streets.',
                body, see=['FM-02', 'FM-04', 'WD-20', 'WD-21'], opts={'index': 'evacuation;bug-in;bug-out;rally points;egress;dead-drop'})

def ops_status(Page):
    body = (
        '<table class="cond"><caption>NON-RF PROPERTY STATUS CODES (no-movement signaling)</caption>'
        '<thead><tr><th style="width:23mm">status</th><th style="width:26mm">window signal</th><th>curb / mailbox chalk</th></tr></thead><tbody>'
        '<tr><td><b>Sheltering OK</b></td><td style="height:6.5mm"></td><td></td></tr>'
        '<tr><td><b>Low Supplies</b></td><td style="height:6.5mm"></td><td></td></tr>'
        '<tr><td><b>Evac → Plan A</b></td><td style="height:6.5mm"></td><td></td></tr>'
        '<tr><td><b>Evac → Plan B</b></td><td style="height:6.5mm"></td><td></td></tr>'
        '</tbody></table>'
        '<table class="cond" style="margin-top:1.5mm"><caption>HOME UTILITY SHUTOFFS</caption><tbody>'
        '<tr><td><b>Main Water</b></td><td>Curb box (street) or front hose-bibb riser. Turn gate valve clockwise or ball valve 90° perpendicular.</td></tr>'
        '<tr><td><b class="r">Natural Gas</b></td><td>At meter inlet: quarter-turn valve from <b>parallel (ON)</b> to <b>perpendicular (OFF)</b>. <b class="r">NEVER turn gas back on yourself — utility only.</b></td></tr>'
        '<tr><td><b>Main Breaker</b></td><td>Outdoor service panel: switch off large branch loads first if time, then flip <b>MAIN</b> breaker to OFF.</td></tr>'
        '</tbody></table>'
        '<div class="ice"><div class="il">SHUTOFF WRENCH &amp; CURB KEY LOCATION</div><div class="iw"></div></div>'
        '<table class="cond" style="margin-top:1.5mm"><caption>SUBURBAN TWO-BUCKET SANITATION (when sewer fails · → SV-14)</caption><tbody>'
        '<tr><td><b>1 · Separate</b></td><td>Two 5-gal buckets: <b>liquid</b> (urine, dilute 1:10 &amp; pour on soil away from wells) and <b>solid</b> (feces). Separation kills odor &amp; flies.</td></tr>'
        '<tr><td><b>2 · Line &amp; Cover</b></td><td>Double-line solid bucket with <b>3-mil contractor bag</b>. After each use, cover completely with <b>kitty litter, sawdust, or hydrated lime</b>.</td></tr>'
        '<tr><td><b>3 · Disinfect</b></td><td>Snap-on lid or seat. Wipe rim/hands with <b>0.1% bleach</b> (1000 ppm: 1 Tbsp 6% bleach / 1 L water). Wash hands (EM-01).</td></tr>'
        '<tr><td><b>4 · Store</b></td><td>Tie bag tight at ½ full; store in shaded, sealed bin for municipal haul-out. Never bury raw waste in small suburban lots.</td></tr>'
        '</tbody></table>'
    )
    return Page('FM', 'FM-04', 'STATUS CODES & SUBURBAN UTILITIES', 'Signal without radio. Shut utilities clean. Keep sanitation safe.',
                body, see=['FM-03', 'SV-14', 'EM-01'], opts={'index': 'status codes;utility shutoffs;natural gas shutoff;two-bucket sanitation'})

def howto(Page):
    tabs = ''.join(f'<tr><td class="tb{" r" if c == "EM" else ""}">{c} {build.SEC[c][2]}</td><td>{E(build.SEC[c][3])}</td></tr>' for c in build.TABBED)
    body = ('<p>A physical database, not a textbook: <b>look it up, don\'t read it</b>. Sections run in first-principles order: stay alive (EM, SV), '
            'make things (CR), navigate and signal (NV), firearms (FA), measure (CV, MA), compute (NT), talk (LG), the world (WD, CO), record (PH).</p>'
            f'<table class="cond tabs"><caption>EDGE TABS · thumb the fore-edge</caption><tbody>{tabs}</tbody></table>'
            '<table class="cond"><caption>CONVENTIONS</caption><tbody>'
            '<tr><td><b class="r">red</b></td><td>the value or step that saves a life; warnings; cross-references</td></tr>'
            '<tr><td>gray</td><td>secondary: the why, the exception, the rule of thumb</td></tr>'
            '<tr><td>EM-07</td><td>page code: section + number. The footer → arrows point to related pages</td></tr>'
            '<tr><td><span class="r">†</span></td><td>unverified or no reliable source: treat as a lead, not a fact</td></tr>'
            '<tr><td>☞ <i>italic</i></td><td>a quip. Optional. Recommended.</td></tr>'
            '<tr><td>rotated page</td><td>turn the book clockwise: maps and the periodic table</td></tr>'
            '<tr><td>3 mm grid</td><td>every line sits on it; the cover ruler is true at 1 : 1</td></tr></tbody></table>'
            '<div class="box key"><div class="bh">THREE SPEEDS</div><p><b>Glance</b> (2 s): big numbers, red, diagrams. <b>Look up</b> (20 s): the tables, same shape everywhere. '
            '<b>Know</b> (2 min): the gray small print under each table.</p></div>'
            '<table class="cond"><caption>FINDING THINGS</caption><tbody>'
            '<tr><td>a topic</td><td>INDEX at the back, then the contents (p. 7)</td></tr>'
            '<tr><td>a country</td><td>CO cards, A–Z; maps WD-01–06; Arizona WD-17–20</td></tr>'
            '<tr><td>a phone number</td><td>WD dialing codes, A–Z; unknown caller code → reverse table</td></tr>'
            '<tr><td>a language</td><td>LG-00 lists all 47 and their pages</td></tr>'
            '<tr><td>a unit</td><td>CV by quantity; constants MA-10; wire and bolts CR-09/10</td></tr>'
            '<tr><td>someone hurt</td><td>red edge, EM: the first tab</td></tr></tbody></table>')
    return Page('FM', 'FM-05', 'HOW TO USE THIS BOOK', 'Your thumb is the search engine.', body, opts={'index': 'how to use;tabs;conventions'})

import re as _re
KEEP = {'ASCII', 'UTF-8', 'SSH', 'CIDR', 'HTTP', 'DNS', 'MTU', 'CPR', 'NATO', 'IT', 'I', 'II', 'III', 'IV', 'ISO', 'EV', 'DOF', 'AED', 'GPS', 'SI', 'UTC', 'IPV6', 'WI-FI', 'MAYDAY', 'SOS', 'IEC', '+1', 'LINUX', 'MOA', 'RFC', 'GHS', 'NFPA', 'PFA', 'WHO', 'SODIS', 'NPS', 'E12', 'UV', 'CPR', 'ICE', 'DC', 'AC', 'CO', 'VHF', 'UHF', 'HF', 'CB', 'FRS', 'GMRS', 'PLB', 'EPIRB', 'NEC', 'AWG', 'UNC', 'ISO', 'SAP', 'ENT', 'ORS', 'IV', 'IPV4', 'TCP', 'UDP', 'USB', 'HDMI', 'RJ45', 'LED', 'PH', 'UK', 'US', 'EU', 'UN'}
SMALL = {'and', 'of', 'the', 'with', 'to', 'for', 'in', 'on', 'a', 'by', 'or'}
def nice(t):
    out = []
    for i, w in enumerate(_re.split(r'(\s+|·|/|\(|\))', t)):
        if not w or not w.strip() or not any(ch.isalpha() for ch in w) or not w.isupper(): out.append(w); continue
        core = w.strip(':,')
        if core == 'IT' and 'NETWORK' not in t: out.append(w.lower()); continue
        if core in KEEP: out.append({'IPV6': 'IPv6', 'WI-FI': 'Wi-Fi', 'LINUX': 'Linux', 'MAYDAY': 'Mayday'}.get(core, core) + w[len(core):]); continue
        lw = w.lower()
        if i and lw.strip(':,') in SMALL: out.append(lw); continue
        out.append('–'.join('-'.join(y.capitalize() for y in x.split('-')) for x in w.split('–')))
    s = ''.join(out)
    return s.replace('Ipv4', 'IPv4').replace('Macos', 'macOS').replace('Pdf', 'PDF').replace('Dof', 'DoF')

TOCSHORT = {'CR-01': 'Knots I: Stoppers & Bends', 'CR-03': 'Knots III: Hitches & Splices', 'CR-07': 'Simple Machines',
            'CR-13': 'Generators & CO', 'CR-14': 'Chemistry I: Lye, Soap, Lime', 'CR-15': 'Chemistry II: Disinfect, Distil',
            'EM-22': 'Diarrhoea & Poisoning', 'FA-05': 'Shotguns: Gauges & Chokes', 'FA-07': 'Handling & Malfunctions',
            'WD-15': 'Borders & Schengen', 'FM-01': 'ICE Card', 'FM-02': 'Family PACE Comms', 'FM-03': 'Evacuation & Egress', 'FM-04': 'Status Codes & Utilities', 'WD-17': 'Arizona Statewide Map', 'WD-18': 'Phoenix West Valley Map', 'WD-19': 'Phoenix East Valley Map', 'WD-20': 'Phoenix Grid & Trauma', 'PH-04': 'Focal Length & Angle of View'}

TOCTITLE = {'Cold: Hypothermia & Frostbite': 'Hypothermia & Frostbite', 'Navigation Without a Compass': 'Navigating Without Compass',
            'Radio Procedure & Ham Bands': 'Radio Procedure · Ham', 'Bullets, Primers & Headstamps': 'Bullets, Primers, Headstamps',
            'Norwegian · Finnish · Hungarian': 'Norwegian · Finnish · Hung.', 'Paper · Numerals · Big Numbers': 'Paper · Numerals',
            'Indonesian · Tagalog · Vietnamese': 'Indonesian · Tagalog · Viet.', 'Central African Republic – Costa Rica': 'C. African Rep. – Costa Rica',
            'Tones: Chinese, Thai, Vietnamese': 'Tones: Chinese · Thai · Viet.', 'Saint Kitts and Nevis – Senegal': 'St Kitts & Nevis – Senegal',
            'United Arab Emirates – Venezuela': 'UAE – Venezuela', 'WHO Called? Code → Country': 'Who Called? Code→Country',
            'Phone Abroad & Travel Health': 'Phone Abroad · Travel Health',
            'Central African Republic – Djibouti': 'C. African Rep. – Djibouti', 'Saint Kitts and Nevis – Somalia': 'St Kitts & Nevis – Somalia',
            'Ipa: Sounds for Every Language': 'IPA Chart: All Sounds', 'Script: Ge’ez (Ethiopic)': 'Script: Ge’ez (Ethiopic)'}

NPARTS = 2

class Contents:
    def __init__(self, page, part): self.page, self.part = page, part
    def __call__(self, pages):
        entries = []
        for code, name, glyph, title in build.SECTIONS:
            if code == 'FM':
                fm_ops = [p for p in pages if p.sec == 'FM' and p.code in ('FM-01', 'FM-02', 'FM-03', 'FM-04')]
                if fm_ops:
                    entries.append(('sec', 'FM', 'ICE & Family Ops', fm_ops[0].folio, None))
                    for p in fm_ops:
                        entries.append(('pg', p.code, TOCSHORT.get(p.code, p.title), p.folio, None))
                continue
            sp = [p for p in pages if p.sec == code]
            if not sp: continue
            entries.append(('sec', code, {'CO': 'Countries (Factbook)'}.get(code, title if len(title) <= 30 else name), sp[0].folio, glyph))
            cards = [p for p in sp if p.kind == 'cards']
            for p in sp:
                if p.kind == 'cards':
                    k = cards.index(p)
                    if k % 8 == 0:
                        grp = cards[k:k + 8]
                        a0 = grp[0].opts.get('range', ' – ').split(' – ')[0]; a1 = grp[-1].opts.get('range', ' – ').split(' – ')[-1]
                        entries.append(('pg', p.code, f'{a0} – {a1}', p.folio, None))
                    continue
                if not p.toc and code != 'IX': continue
                if p.title.startswith('KNOTS I'):
                    if not p.title.startswith('KNOTS I:'): continue
                    entries.append(('pg', p.code, 'Knots I–III (3 pp)', p.folio, None)); continue
                if p.title.startswith('DIALING CODES'):
                    if not p.title.startswith('DIALING CODES 1/'): continue
                    entries.append(('pg', p.code, 'Dialing Codes A–Z (5 pp)', p.folio, None)); continue

                if code == 'IX' and p.code not in ('IX-01',) and p.title.startswith('INDEX'): continue
                t = p.title or p.opts.get('maptitle', '') or ''
                if not t: continue
                if p.code.endswith('-00') and t.lower() == title.lower(): t = 'Overview'
                entries.append(('pg', p.code, TOCSHORT.get(p.code, t), p.folio, None))
        cut = [round(len(entries) * k / NPARTS) for k in range(NPARTS + 1)]
        chunk = entries[cut[self.part]:cut[self.part + 1]]
        mid = (len(chunk) + 1) // 2
        cols = [chunk[:mid], chunk[mid:]]
        def cells(e):
            if e is None: return '<td></td><td></td><td class="n"></td>'
            kind, code, t, f, gl = e
            if kind == 'sec':
                return f'<td class="s">{code}</td><td class="s">{E(nice(t) if t.isupper() else t)}</td><td class="n s">{f}</td>'
            tt = nice(t); tt = TOCTITLE.get(tt, tt)
            return f'<td class="c">{E(code[3:])}</td><td>{E(tt)}</td><td class="n">{f}</td>'
        h = ['<table class="toc2"><colgroup><col style="width:4.6mm"><col><col style="width:5.4mm"><col style="width:2.4mm">'
             '<col style="width:4.6mm"><col><col style="width:5.4mm"></colgroup><tbody>']
        for r in range(mid):
            L = cols[0][r] if r < len(cols[0]) else None
            R = cols[1][r] if r < len(cols[1]) else None
            h.append(f'<tr>{cells(L)}<td class="g"></td>{cells(R)}</tr>')
        h.append('</tbody></table>')
        self.page.body = ''.join(h)

def contents(Page):
    out = []
    for part in range(NPARTS):
        p = Page('FM', f'FM-0{6+part}', 'CONTENTS' if part == 0 else 'CONTENTS (CONT.)', '', '', opts={})
        p.late = Contents(p, part)
        out.append(p)
    return out

def quickref(Page):
    body = ('<div class="qr">'
            '<div class="box warn"><div class="bh">CALL</div><p><b>112</b> (Europe, many mobiles) · <b>911</b> (Americas) · <b>999</b> (UK, HK) · '
            '<b>000</b> (AU). Say <b>where</b>, <b>what</b>, <b>how many</b>, <b>your number</b>. → WD-07</p></div>'
            '<table class="cond qrt"><tbody>'
            '<tr><td class="r">CPR</td><td>unresponsive, not breathing normally → call, AED, push <b>centre of chest 5–6 cm at 100–120/min</b>; 30 : 2 or hands-only; breathing: recovery position. → EM-03, EM-05</td></tr>'
            '<tr><td class="r">BLEEDING</td><td>press hard, don\'t peek. Limb, spurting or soaking → tourniquet <b>5–7 cm above</b>, not on a joint, tight until it stops, <b>write the time</b>. → EM-08</td></tr>'
            '<tr><td class="r">CHOKING</td><td>can\'t speak or cough → <b>5 back blows ⇄ 5 abdominal thrusts</b>; infant: back blows ⇄ chest thrusts. → EM-06</td></tr>'
            '<tr><td>ANAPHYLAXIS</td><td>adrenaline auto-injector, outer thigh; call; repeat in 5–15 min if no better. → EM-14</td></tr>'
            '<tr><td>STROKE</td><td><b>BE FAST</b>: balance, eyes, face, arm, speech, time → call. → EM-13</td></tr>'
            '<tr><td>BURN</td><td>cool running water <b>20 min</b>; cling film; no ice, no butter. → EM-11</td></tr>'
            '<tr><td>COLD / HEAT</td><td>hypothermia: insulate, wrap. Heatstroke: <b>cool first</b>, cold water. → EM-15, EM-16</td></tr>'
            '</tbody></table>'
            '<table class="cond qrt"><tbody>'
            '<tr><td>WATER</td><td>rolling boil 1 min (3 min above 2 000 m); rule of 3s: 3 min air · 3 h shelter · 3 d water · 3 wk food → SV-05, SV-00</td></tr>'
            '<tr><td>DISTRESS</td><td>three of anything: fires, whistles, flashes · SOS · MAYDAY ×3, VHF 16 → NV-05</td></tr>'
            '<tr><td>LOST</td><td><b>STOP</b>: stop, think, observe, plan; stay put. → SV-01</td></tr>'
            '<tr><td>RADIO</td><td>CB 9 · marine 16 (156.8) · air 121.5 · 2 m 146.52 → NV-08</td></tr>'
            '</tbody></table>'
            '<table class="cond qrt"><tbody>'
            '<tr><td class="r">SHOCK</td><td>pale, cold, sweaty, fast pulse → lie flat, stop bleeding, keep warm, nothing to eat. → EM-09</td></tr>'
            '<tr><td>FRACTURE</td><td>splint as found, joints above and below; check pulse. → EM-20</td></tr>'
            '<tr><td class="r">POISON · CO</td><td>no vomiting; call poison centre. CO: headaches all round → <b>fresh air now</b>. → EM-22, CR-13</td></tr>'
            '<tr><td class="r">FOUND A GUN</td><td>muzzle safe, finger off, mag out, chamber open. → FA-07</td></tr>'
            '</tbody></table>'
            + help3() + '</div>')
    return Page('FM', 'FM-08', 'QUICK REFERENCE', 'The page to find in the dark. Everything here is expanded elsewhere.', body,
                opts={'index': 'quick reference'}, see=['EM-00', 'SV-00'])

def help3():
    rows = [('help!', '¡Ayuda!', 'Au secours !', 'النجدة', 'बचाओ', '救命'),
            ('ambulance', 'Ambulancia', 'Ambulance !', 'إسعاف', 'एम्बुलेंस', '救护车'),
            ('a doctor', 'Un médico', 'Un médecin', 'طبيب', 'डॉक्टर', '医生')]
    h = ['<table class="lg qh"><thead><tr><th>HELP IN</th><th>ESPAÑOL</th><th>FRANÇAIS</th><th class="f-ar">العربية</th><th class="f-hi">हिन्दी</th><th class="f-zh">中文</th></tr></thead><tbody>']
    for r in rows:
        h.append('<tr><td class="en">' + r[0] + '</td><td>' + r[1] + '</td><td>' + r[2] + '</td><td class="f-ar">' + r[3] + '</td><td class="f-hi">' + r[4] + '</td><td class="f-zh">' + r[5] + '</td></tr>')
    h.append('</tbody></table>')
    return ''.join(h)

def sources(Page):
    body = ('<div class="box key"><div class="bh">DATA VERIFIED THROUGH 2026-12</div><p>Medical, entry, security and phone data age fast. Re-check before you rely on any of it.</p></div>'
            '<table class="cond"><caption>SOURCES BY SECTION</caption><tbody>'
            '<tr><td>EM</td><td>AHA & ERC 2025 resuscitation and first-aid guidelines (ILCOR 2025 CoSTR); TCCC for tourniquets; WHO/CDC. </td></tr>'
            '<tr><td>EM+</td><td>IADT; WHO childbirth, Formulary, Plan A/B, IMCI; CDC heat, tetanus; TB MED 507; OSHA; AHA/ACC 2017 BP.</td></tr>'
            '<tr><td>SV</td><td>US Army FM 21-76 / ATP 3-50.21 <i>Survival</i>; CDC/EPA/WHO water treatment; USDA FSIS food temperatures; Sphere Handbook; NWS weather; Sphere 2018 minimum standards; BYU long-term food-storage studies.</td></tr>'
            '<tr><td>CR</td><td>knots after A. Hyatt Verrill (1912); USDA <i>Wood Handbook</i>; US NEC Table 310.16 ampacity; CDC (CO, generators); NREL (solar); WHO/CDC chlorine dilutions; SAP values from standard soap-making tables; UN Model Regulations and US DOT ERG (hazard classes); SAE J429 / ISO 898-1 bolt grades.</td></tr>'
            '<tr><td>NV</td><td>FM 21-76; ICAO Annex 12 ground-to-air signals; FCC Parts 80, 95, 97; ITU Radio Regulations; NOAA Weather Radio; NIST (WWV); COLREGs and the International Code of Signals; moon, star and eclipse tables computed with PyEphem.</td></tr>'
            '<tr><td>FA</td><td>SAAMI Z299 standards &amp; bulletins; Hornady (6mm ARC); CIP; NIOSH (noise, lead). Velocities typical, †.</td></tr>'
            '<tr><td>CV, MA</td><td>computed from exact SI definitions; CODATA 2018 constants; Env. Canada/NWS wind chill, heat index and risk bands; USDA cooking temperatures; IUPAC masses; NASA planetary fact sheets; DAN flying-after-diving; ISMP error-prone abbreviations (Rx Latin).</td></tr>'
            '<tr><td>NT</td><td>IANA registries, IETF RFCs, IEEE 802.3/802.11, TIA-568.</td></tr>'
            '<tr><td>LG</td><td>phrases re-checked; Zhuyin per Taiwan MOE; Jyutping per LSHK; scripts per Unicode 15 and Omniglot; IPA 2020; UEB. <span class="r">†</span> marks forms without a verified source.</td></tr>'
            '<tr><td>WD</td><td>Natural Earth 1:10/50/110 m; US Census TIGER/Line 2024 (Arizona/Maricopa); AZDHS Trauma Registry; ITU-T E.164; IANA tz; IEC World Plugs.</td></tr>'
            '<tr><td>CO</td><td>CIA World Factbook via factbook.json (snapshot 2026-09-11); drive side, plugs, mains, emergency numbers checked against Wikipedia tables Dec 2026 (185 v08 values corrected); CDC Yellow Book 2026; Köppen–Geiger, Beck et al. 2023 (CC BY 4.0); flag-icons 7.2.3 (MIT). NOTE lines are v08, unverified.</td></tr>'
            '<tr><td>PH</td><td>EV, depth-of-field and angle-of-view formulas.</td></tr></tbody></table>'
            '<p class="note">Borders and names imply no position. Computed tables print their formula.</p>'
            )
    return Page('FM', 'FM-09', 'DATA & SOURCES', 'What this book promises about its facts, and what it does not.', body, opts={'index': 'sources;verification;data currency'})

def pages(existing, Page):
    return [cover(Page), ice(Page), ops_pace(Page), ops_evac(Page), ops_status(Page), howto(Page)] + contents(Page) + [quickref(Page), sources(Page)] + existing
