import re
"""LG section: survival phrases + numbers for all 47 languages, script charts, giongo/gitaigo."""
import json, os, sys, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'data'))
import lang_fix as LF
E = html.escape
RED_KEYS = {'help', 'emergency', 'doctor'}
FONT = {'ja': 'jp', 'zh-Hant': 'tc', 'yue': 'tc', 'ko': 'kr', 'ar': 'ar', 'fa': 'ar', 'ur': 'ar', 'he': 'he', 'hi': 'dv', 'sa': 'dv', 'bn': 'bn', 'th': 'th', 'km': 'km', 'cop': 'cop', 'el': 'el', 'grc': 'grc', 'ru': 'cy', 'uk': 'cy'}
RTL = {'ar', 'fa', 'ur', 'he'}

def raw():
    d = json.load(open(os.path.join(ROOT, 'import', 'languages_raw.json'), encoding='utf-8'))
    return {x['name']: x for x in d}

def latin(name, R):
    x = R[name]
    ph = {k: x['phrases'][k]['say'] for k in LF.KEYS}
    nums = {n: x['numbers'].get(n, '') for n in LF.NUMS}
    for (ln, k), v in LF.LATIN_FIX.items():
        if ln != name: continue
        if k.startswith('n') and k[1:].isdigit(): nums[k[1:]] = v
        else: ph[k] = v
    for k, v in ph.items():
        if v and v[0].islower() and not v.startswith('—'): ph[k] = v[0].upper() + v[1:]
    if not ph['emergency'].endswith(('!', '†')) and ph['emergency'] != '— †': ph['emergency'] += '!'
    for n, v in nums.items():
        if v and v[0].isupper() and not v.startswith('ʻ'): nums[n] = v[0].lower() + v[1:]
    return dict(name=name, endonym=x['endonym'], ph=ph, nums=nums)

def cell(t, cls=''):
    t = E(t).replace('†', '<span class="dag">†</span>')
    return f'<td{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>{t}</td>'

def en_cell(k):
    return f'<td class="en{" r" if k in RED_KEYS else ""}">{E(LF.EN[k])}</td>'

def short(name):
    return name.split(' (')[0].replace("CENTRAL ALASKAN ", "").title().replace("'I", "'i")

import lang_more as LM
MORE_NL = set(LM.NONLATIN) - {'UKRAINIAN'}
MORE_ROWS = [('left · right', ('left', 'right')), ('today · tomorrow', ('today', 'tomorrow')), ('hospital · allergy', ('hospital', 'allergy'))]
NL_PAIRS = [('left', 'right'), ('today', 'tomorrow'), ('hospital', 'allergy'), ('straight', 'vegetarian'), ('allergy', 'vegetarian')]
NL_ROWS = {'MANDARIN (TAIWAN)': [0, 4], 'CANTONESE': [0, 4], 'JAPANESE': [0, 1, 4]}  # signs already carry 'hospital'
def more_latin(L, rows=None):
    h = []
    for lab, ks in (rows or MORE_ROWS):
        cells = ''
        for l in L:
            m = LM.LATIN.get(l['name'], {})
            vals = [m.get(k, '— †') for k in ks]
            if all(v == '— †' for v in vals): vals = ['— †']
            cells += cell(' · '.join(vals))
        h.append(f'<tr class="more"><td class="en">{E(lab)}</td>{cells}</tr>')
    return ''.join(h)

def more_nl(name, lang):
    m = LM.NONLATIN.get(name)
    if not m: return ''
    f = FONT.get(lang, '')
    dr = ' dir="rtl"' if lang in RTL else ''
    h = [f'<table class="lg nums more"><caption>MORE WORDS · directions · days · care</caption><tbody>']
    for pair in [NL_PAIRS[i] for i in NL_ROWS.get(name, [0, 1, 2, 3])]:
        row = ''
        for k in pair:
            nat, rd = m[k]
            rdh = E(rd).replace('†', '<span class="dag">†</span>')
            row += f'<td class="en">{E(LM.MEN[k])}</td><td class="nat f-{f}" lang="{lang}"{dr}>{E(nat)}</td><td class="rd">{rdh}</td>'
        h.append(f'<tr>{row}</tr>')
    h.append('</tbody></table>')
    return ''.join(h)

def latin_page(code, names, R, note):
    L = [latin(n, R) for n in names]
    n = len(L)
    h = [f'<table class="lg l{n}"><thead><tr><th></th>' + ''.join(f'<th>{E(short(l["name"]))}<span class="endo">{E(l["endonym"])}</span></th>' for l in L) + '</tr></thead><tbody>']
    for k in LF.KEYS:
        h.append('<tr>' + en_cell(k) + ''.join(cell(l['ph'][k]) for l in L) + '</tr>')
    h.append(more_latin(L, [MORE_ROWS[0], MORE_ROWS[2]] if code in ('LG-03', 'LG-08') else None))
    h.append('</tbody></table>')
    h.append(f'<table class="lg l{n} num"><thead><tr><th></th>' + ''.join(f'<th>{E(short(l["name"]))}</th>' for l in L) + '</tr></thead><tbody>')
    for nn in LF.NUMS:
        h.append(f'<tr><td class="en n">{nn}</td>' + ''.join(cell(l['nums'][nn] or '— †') for l in L) + '</tr>')
    h.append('</tbody></table>')
    if note: h.append(f'<p class="note">{note}</p>')
    title = ' · '.join(short(x) for x in names).upper()
    from build import Page
    return Page('LG', code, title, '', ''.join(h), see=['LG-00'], opts={'index': ';'.join(short(x) for x in names)})

def nl_table(d, lang, extra_col=None):
    f = FONT.get(lang, '')
    dr = ' dir="rtl"' if lang in RTL else ''
    hdr = '<th></th><th>say / write</th><th>reading' + (' · pinyin</th><th>注音 zhuyin' if extra_col else '') + '</th>'
    h = [f'<table class="lg nl{" x4" if extra_col else ""}"><thead><tr>{hdr}</tr></thead><tbody>']
    for i, k in enumerate(LF.KEYS):
        p = d['ph'][k]
        zy = f'<td class="zy f-tc" lang="zh-Hant">{E(extra_col[i])}</td>' if extra_col else ''
        h.append('<tr>' + en_cell(k) + f'<td class="nat f-{f}" lang="{lang}"{dr}>{E(p["say"]).replace("†", "<span class=dag>†</span>")}</td>'
                 + f'<td class="rd">{E(p["read"])}</td>{zy}</tr>')
    h.append('</tbody></table>')
    return ''.join(h)

def nums_table(nums, lang, digits=None, label='NUMBERS'):
    f = FONT.get(lang, '')
    dr = ' dir="rtl"' if lang in RTL else ''
    pairs = list(zip(LF.NUMS, nums))
    half = (len(pairs) + 1) // 2
    h = [f'<table class="lg nums"><caption>{label}</caption><tbody>']
    for i in range(half):
        row = ''
        for j in (i, i + half):
            if j < len(pairs):
                n, (nat, rd) = pairs[j]
                row += f'<td class="en n">{n}</td><td class="nat f-{f}" lang="{lang}"{dr}>{E(nat)}</td><td class="rd">{E(rd)}</td>'
            elif digits:
                row += f'<td class="en n">0–9</td><td class="nat f-{f} dg" colspan="2" lang="{lang}">{" ".join(digits)}</td>'
            else:
                row += '<td></td><td></td><td></td>'
        h.append(f'<tr>{row}</tr>')
    h.append('</tbody></table>')
    return ''.join(h)

def numgrid(nums, lang, cols=7):
    """CJK numbers: glyph, then 'n reading' and zhuyin on their own unbreakable lines."""
    f = FONT.get(lang, '')
    cells = []
    for n, (g, r) in zip(LF.NUMS, nums):
        k = next((i for i, ch in enumerate(r) if '\u3100' <= ch <= '\u312f'), None)
        lat, zy = (r[:k].strip(), r[k:].strip()) if k is not None else (r, '')
        t = f'<span class="t nw">{E(n)} {E(lat.replace(" / ", "/"))}</span>' + (f'<span class="t nw zy f-{f}" lang="{lang}">{E(zy)}</span>' if zy else '')
        cells.append(f'<td><span class="g f-{f}" lang="{lang}">{E(g)}</span>{t}</td>')
    while len(cells) % cols: cells.append('<td></td>')
    rows = ''.join('<tr>' + ''.join(cells[i:i + cols]) + '</tr>' for i in range(0, len(cells), cols))
    return f'<table class="lg chart sm numg"><caption>NUMBERS</caption><tbody>{rows}</tbody></table>'

def grid(title, cells, cols, lang, cls=''):
    """cells: list of (glyph, label)."""
    f = FONT.get(lang, '')
    h = [f'<table class="lg chart {cls}"><caption>{title}</caption><tbody>']
    for i in range(0, len(cells), cols):
        row = cells[i:i + cols] + [('', '')] * (cols - len(cells[i:i + cols]))
        h.append('<tr>' + ''.join(f'<td><span class="g f-{f}" lang="{lang}">{E(g)}</span><span class="t">{E(t)}</span></td>' for g, t in row) + '</tr>')
    h.append('</tbody></table>')
    return ''.join(h)

GREEK = [('Α α', 'alfa a'), ('Β β', 'vita v'), ('Γ γ', 'gama g/y'), ('Δ δ', 'delta ð'), ('Ε ε', 'epsilon e'), ('Ζ ζ', 'zita z'), ('Η η', 'ita i'), ('Θ θ', 'thita th'),
         ('Ι ι', 'giota i'), ('Κ κ', 'kapa k'), ('Λ λ', 'lamda l'), ('Μ μ', 'mi m'), ('Ν ν', 'ni n'), ('Ξ ξ', 'xi x'), ('Ο ο', 'omikron o'), ('Π π', 'pi p'),
         ('Ρ ρ', 'ro r'), ('Σ σ ς', 'sigma s'), ('Τ τ', 'taf t'), ('Υ υ', 'ipsilon i'), ('Φ φ', 'fi f'), ('Χ χ', 'chi h'), ('Ψ ψ', 'psi ps'), ('Ω ω', 'omega o')]
CYR = [('А а', 'a'), ('Б б', 'b'), ('В в', 'v'), ('Г г', 'g'), ('Д д', 'd'), ('Е е', 'ye'), ('Ё ё', 'yo'), ('Ж ж', 'zh'), ('З з', 'z'), ('И и', 'i'), ('Й й', 'y'),
       ('К к', 'k'), ('Л л', 'l'), ('М м', 'm'), ('Н н', 'n'), ('О о', 'o'), ('П п', 'p'), ('Р р', 'r'), ('С с', 's'), ('Т т', 't'), ('У у', 'u'), ('Ф ф', 'f'),
       ('Х х', 'kh'), ('Ц ц', 'ts'), ('Ч ч', 'ch'), ('Ш ш', 'sh'), ('Щ щ', 'shch'), ('Ъ ъ', 'hard sign'), ('Ы ы', 'y (ɨ)'), ('Ь ь', 'soft sign'), ('Э э', 'e'), ('Ю ю', 'yu'), ('Я я', 'ya')]
UKR = [('Г г', 'h'), ('Ґ ґ', 'g'), ('Е е', 'e'), ('Є є', 'ye'), ('И и', 'y (ɪ)'), ('І і', 'i'), ('Ї ї', 'yi'), ('Й й', 'y'), ('Щ щ', 'shch'), ('Ь ь', 'soft sign'), ("'", 'apostrophe = hard break'), ('Ю ю · Я я', 'yu · ya')]
HEBREW = [('א', 'ʾ · 1'), ('ב', 'b/v · 2'), ('ג', 'g · 3'), ('ד', 'd · 4'), ('ה', 'h · 5'), ('ו', 'v/w · 6'), ('ז', 'z · 7'), ('ח', 'ḥ · 8'),
          ('ט', 't · 9'), ('י', 'y · 10'), ('כ ך', 'k/kh · 20'), ('ל', 'l · 30'), ('מ ם', 'm · 40'), ('נ ן', 'n · 50'), ('ס', 's · 60'), ('ע', 'ʿ · 70'),
          ('פ ף', 'p/f · 80'), ('צ ץ', 'ts · 90'), ('ק', 'q · 100'), ('ר', 'r · 200'), ('ש', 'sh/s · 300'), ('ת', 't · 400')]
ARABIC = [('ا', 'ā / ʾ'), ('ب', 'b'), ('ت', 't'), ('ث', 'th'), ('ج', 'j'), ('ح', 'ḥ'), ('خ', 'kh'), ('د', 'd'), ('ذ', 'dh'), ('ر', 'r'), ('ز', 'z'), ('س', 's'), ('ش', 'sh'), ('ص', 'ṣ'),
          ('ض', 'ḍ'), ('ط', 'ṭ'), ('ظ', 'ẓ'), ('ع', 'ʿ'), ('غ', 'gh'), ('ف', 'f'), ('ق', 'q'), ('ك', 'k'), ('ل', 'l'), ('م', 'm'), ('ن', 'n'), ('ه', 'h'), ('و', 'w / ū'), ('ي', 'y / ī')]
FARSI_X = [('پ', 'p'), ('چ', 'ch'), ('ژ', 'zh'), ('گ', 'g'), ('ک', 'k (Persian form)'), ('ی', 'y / i (Persian form)')]
DEVA = [('अ', 'a'), ('आ', 'ā'), ('इ', 'i'), ('ई', 'ī'), ('उ', 'u'), ('ऊ', 'ū'), ('ऋ', 'ṛ'), ('ए', 'e'), ('ऐ', 'ai'), ('ओ', 'o'), ('औ', 'au'), ('अं', 'aṃ'),
        ('क', 'ka'), ('ख', 'kha'), ('ग', 'ga'), ('घ', 'gha'), ('ङ', 'ṅa'), ('च', 'ca'), ('छ', 'cha'), ('ज', 'ja'), ('झ', 'jha'), ('ञ', 'ña'), ('ट', 'ṭa'), ('ठ', 'ṭha'),
        ('ड', 'ḍa'), ('ढ', 'ḍha'), ('ण', 'ṇa'), ('त', 'ta'), ('थ', 'tha'), ('द', 'da'), ('ध', 'dha'), ('न', 'na'), ('प', 'pa'), ('फ', 'pha'), ('ब', 'ba'), ('भ', 'bha'),
        ('म', 'ma'), ('य', 'ya'), ('र', 'ra'), ('ल', 'la'), ('व', 'va'), ('श', 'śa'), ('ष', 'ṣa'), ('स', 'sa'), ('ह', 'ha')]
COPTIC = [('ϣ', 'shai · sh'), ('ϥ', 'fai · f'), ('ϧ', 'khai · kh (Bohairic)'), ('ϩ', 'hori · h'), ('ϫ', 'janja · j'), ('ϭ', 'chima · ch/ky'), ('ϯ', 'ti · ti')]
COPTIC_GR = [('ⲁ', 'a'), ('ⲃ', 'b/v'), ('ⲅ', 'g'), ('ⲇ', 'd'), ('ⲉ', 'e'), ('ⲍ', 'z'), ('ⲏ', 'ē'), ('ⲑ', 'th'), ('ⲓ', 'i'), ('ⲕ', 'k'), ('ⲗ', 'l'), ('ⲙ', 'm'),
             ('ⲛ', 'n'), ('ⲝ', 'ks'), ('ⲟ', 'o'), ('ⲡ', 'p'), ('ⲣ', 'r'), ('ⲥ', 's'), ('ⲧ', 't'), ('ⲩ', 'u/y'), ('ⲫ', 'ph'), ('ⲭ', 'kh'), ('ⲯ', 'ps'), ('ⲱ', 'ō')]
ZHUYIN = [('ㄅ', 'b'), ('ㄆ', 'p'), ('ㄇ', 'm'), ('ㄈ', 'f'), ('ㄉ', 'd'), ('ㄊ', 't'), ('ㄋ', 'n'), ('ㄌ', 'l'), ('ㄍ', 'g'), ('ㄎ', 'k'), ('ㄏ', 'h'), ('ㄐ', 'j'),
          ('ㄑ', 'q'), ('ㄒ', 'x'), ('ㄓ', 'zh'), ('ㄔ', 'ch'), ('ㄕ', 'sh'), ('ㄖ', 'r'), ('ㄗ', 'z'), ('ㄘ', 'c'), ('ㄙ', 's'), ('ㄧ', 'i / yi'), ('ㄨ', 'u / wu'), ('ㄩ', 'ü / yu'),
          ('ㄚ', 'a'), ('ㄛ', 'o'), ('ㄜ', 'e'), ('ㄝ', 'ê'), ('ㄞ', 'ai'), ('ㄟ', 'ei'), ('ㄠ', 'ao'), ('ㄡ', 'ou'), ('ㄢ', 'an'), ('ㄣ', 'en'), ('ㄤ', 'ang'), ('ㄥ', 'eng'), ('ㄦ', 'er'),
          ('ㄇㄚ', '1 mā'), ('ㄇㄚˊ', '2 má'), ('ㄇㄚˇ', '3 mǎ'), ('ㄇㄚˋ', '4 mà'), ('˙ㄇㄚ', '0 ma')]
HANGUL_C = [('ㄱ', 'g/k'), ('ㄴ', 'n'), ('ㄷ', 'd/t'), ('ㄹ', 'r/l'), ('ㅁ', 'm'), ('ㅂ', 'b/p'), ('ㅅ', 's'), ('ㅇ', '– / ng'), ('ㅈ', 'j'), ('ㅊ', 'ch'), ('ㅋ', 'k'), ('ㅌ', 't'),
            ('ㅍ', 'p'), ('ㅎ', 'h'), ('ㄲ', 'kk'), ('ㄸ', 'tt'), ('ㅃ', 'pp'), ('ㅆ', 'ss'), ('ㅉ', 'jj')]
HANGUL_V = [('ㅏ', 'a'), ('ㅑ', 'ya'), ('ㅓ', 'eo'), ('ㅕ', 'yeo'), ('ㅗ', 'o'), ('ㅛ', 'yo'), ('ㅜ', 'u'), ('ㅠ', 'yu'), ('ㅡ', 'eu'), ('ㅣ', 'i'), ('ㅐ', 'ae'), ('ㅔ', 'e'),
            ('ㅘ', 'wa'), ('ㅝ', 'wo'), ('ㅚ', 'oe'), ('ㅟ', 'wi'), ('ㅢ', 'ui'), ('ㅙ', 'wae'), ('ㅞ', 'we'), ('ㅒ', 'yae'), ('ㅖ', 'ye')]

def kana_table():
    rows = [('', 'あいうえお', 'アイウエオ', 'a i u e o'), ('k', 'かきくけこ', 'カキクケコ', 'ka ki ku ke ko'), ('s', 'さしすせそ', 'サシスセソ', 'sa shi su se so'),
            ('t', 'たちつてと', 'タチツテト', 'ta chi tsu te to'), ('n', 'なにぬねの', 'ナニヌネノ', 'na ni nu ne no'), ('h', 'はひふへほ', 'ハヒフヘホ', 'ha hi fu he ho'),
            ('m', 'まみむめも', 'マミムメモ', 'ma mi mu me mo'), ('y', 'や ゆ よ', 'ヤ ユ ヨ', 'ya _ yu _ yo'), ('r', 'らりるれろ', 'ラリルレロ', 'ra ri ru re ro'),
            ('w', 'わ   を', 'ワ   ヲ', 'wa _ _ _ o'), ('g', 'がぎぐげご', 'ガギグゲゴ', 'ga gi gu ge go'), ('z', 'ざじずぜぞ', 'ザジズゼゾ', 'za ji zu ze zo'),
            ('d', 'だぢづでど', 'ダヂヅデド', 'da ji zu de do'), ('b', 'ばびぶべぼ', 'バビブベボ', 'ba bi bu be bo'), ('p', 'ぱぴぷぺぽ', 'パピプペポ', 'pa pi pu pe po')]
    h = ['<table class="lg kana"><caption>KANA · hiragana / katakana</caption><tbody>']
    for lab, hi, ka, ro in rows:
        hs = [c for c in hi]; ks = [c for c in ka]
        hs = (hs + [' '] * 5)[:5]; ks = (ks + [' '] * 5)[:5]
        rs = ro.split()
        tds = ''.join(f'<td><span class="g f-jp" lang="ja">{E(a)}{E(b) if a.strip() else ""}</span><span class="t">{"" if r == "_" else E(r)}</span></td>' for a, b, r in zip(hs, ks, rs))
        h.append(f'<tr><td class="en n">{lab}</td>{tds}</tr>')
    h.append('<tr><td class="en n">n</td><td><span class="g f-jp" lang="ja">んン</span><span class="t">n</span></td><td></td><td></td><td></td><td></td></tr>')
    h.append('</tbody></table>')
    return ''.join(h)

SIGNS = {
 'ja': [('非常口', 'hijōguchi', 'emergency exit'), ('出口', 'deguchi', 'exit'), ('入口', 'iriguchi', 'entrance'), ('病院', 'byōin', 'hospital'), ('薬局', 'yakkyoku', 'pharmacy'),
        ('警察', 'keisatsu', 'police'), ('危険', 'kiken', 'danger'), ('禁止', 'kinshi', 'forbidden'), ('男', 'otoko', 'men'), ('女', 'onna', 'women'), ('駅', 'eki', 'station'), ('避難所', 'hinanjo', 'evacuation shelter')],
 'zh-Hant': [('緊急出口', 'jǐnjí chūkǒu', 'emergency exit'), ('出口', 'chūkǒu', 'exit'), ('入口', 'rùkǒu', 'entrance'), ('醫院', 'yīyuàn', 'hospital'), ('藥局', 'yàojú', 'pharmacy'),
        ('警察', 'jǐngchá', 'police'), ('危險', 'wéixiǎn', 'danger'), ('禁止', 'jìnzhǐ', 'forbidden'), ('男', 'nán', 'men'), ('女', 'nǚ', 'women'), ('捷運', 'jiéyùn', 'metro (MRT)'), ('避難處所', 'bìnàn chùsuǒ', 'evacuation shelter')],
 'yue': [('緊急出口', 'gan2 gap1 ceot1 hau2', 'emergency exit'), ('出口', 'ceot1 hau2', 'exit'), ('入口', 'jap6 hau2', 'entrance'), ('醫院', 'ji1 jyun2', 'hospital'),
        ('藥房', 'joek6 fong4', 'pharmacy'), ('警察', 'ging2 caat3', 'police'), ('危險', 'ngai4 him2', 'danger'), ('洗手間', 'sai2 sau2 gaan1', 'toilet')],
 'ko': [('비상구', 'bisanggu', 'emergency exit'), ('출구', 'chulgu', 'exit'), ('입구', 'ipgu', 'entrance'), ('병원', 'byeongwon', 'hospital'), ('약국', 'yakguk', 'pharmacy'),
        ('경찰', 'gyeongchal', 'police'), ('위험', 'wiheom', 'danger'), ('금지', 'geumji', 'forbidden'), ('남', 'nam', 'men'), ('여', 'yeo', 'women'), ('역', 'yeok', 'station'), ('대피소', 'daepiso', 'shelter')],
}

def signs(lang):
    SIGNS[lang][7:] = [SIGNS[lang][-1]] + SIGNS[lang][7:-1] if SIGNS[lang][-1] not in SIGNS[lang][:8] else SIGNS[lang][7:]
    items = SIGNS[lang][:8]
    f = FONT[lang]
    h = ['<table class="lg chart c4 il sg"><caption>SIGNS</caption><tbody>']
    for i in range(0, len(items), 4):
        h.append('<tr>' + ''.join(f'<td><span class="g f-{f}" lang="{lang}">{E(a)}</span><span class="t"><i>{E(b)}</i><br>{E(c)}</span></td>' for a, b, c in items[i:i + 4]) + '</tr>')
    h.append('</tbody></table>')
    return ''.join(h)

def tone_svg(title, tones, w=75.0, H=6.5):
    """tones: list of (label, contour digits 1-5, mark). Drawn at true size (mm), no stretching."""
    n = len(tones); cw = w / n
    parts = [f'<rect x="0.05" y="0.05" width="{w-0.1}" height="{H-0.1}" fill="none" stroke="#bbb" stroke-width=".1"/>']
    for lv in range(1, 6):
        y = H - 0.7 - (lv - 1) * (H - 1.4) / 4
        parts.append(f'<line x1="0" x2="{w}" y1="{y:.2f}" y2="{y:.2f}" stroke="#e0e0e0" stroke-width=".08"/>')
    for i, (lab, cont, mark) in enumerate(tones):
        x0 = i * cw + 1.5; x1 = (i + 1) * cw - 1.5
        pts = []
        for j, c in enumerate(cont):
            x = x0 + (x1 - x0) * (j / max(1, len(cont) - 1))
            y = H - 0.7 - (int(c) - 1) * (H - 1.4) / 4
            pts.append(f'{x:.2f},{y:.2f}')
        if len(pts) == 1: pts.append(f'{x1:.2f},{pts[0].split(",")[1]}')
        parts.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="#D2232A" stroke-width=".5" stroke-linecap="round" stroke-linejoin="round"/>')
        if i: parts.append(f'<line x1="{i*cw:.2f}" x2="{i*cw:.2f}" y1="0" y2="{H}" stroke="#bbb" stroke-width=".08"/>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{H}mm" viewBox="0 0 {w} {H}">{"".join(parts)}</svg>'
    labs = ''.join(f'<td>{E(lab)}<br><b>{E(mark)}</b> <span class="cv">{cont}</span></td>' for lab, cont, mark in tones)
    return f'<table class="lg tones"><caption>{E(title)}</caption><tbody><tr><td colspan="{n}" class="sv">{svg}</td></tr><tr>{labs}</tr></tbody></table>'

TONES = [
 ('MANDARIN · 4 tones + neutral', [('1 high level', '55', 'mā ㄇㄚ'), ('2 rising', '35', 'má ㄇㄚˊ'), ('3 dipping', '214', 'mǎ ㄇㄚˇ'), ('4 falling', '51', 'mà ㄇㄚˋ')]),
 ('CANTONESE · Jyutping tones 1–6', [('1 high', '55', 'si1'), ('2 high rising', '25', 'si2'), ('3 mid', '33', 'si3'), ('4 low falling', '21', 'si4'), ('5 low rising', '23', 'si5'), ('6 low', '22', 'si6')]),
 ('THAI · 5 tones', [('mid', '33', 'maa'), ('low', '21', 'màa'), ('falling', '41', 'mâa'), ('high', '45', 'máa'), ('rising', '14', 'mǎa')]),
 ('VIETNAMESE (northern) · 6 tones', [('ngang level', '33', 'ma'), ('huyền low', '21', 'mà'), ('sắc rising', '35', 'má'), ('hỏi dipping', '313', 'mả'), ('ngã broken', '35', 'mã'), ('nặng heavy', '21', 'mạ')]),
]

def kana_page():
    from build import Page
    Y = [('ky', 'き', 'キ'), ('sh', 'し', 'シ'), ('ch', 'ち', 'チ'), ('ny', 'に', 'ニ'), ('hy', 'ひ', 'ヒ'), ('my', 'み', 'ミ'), ('ry', 'り', 'リ'), ('gy', 'ぎ', 'ギ'), ('j', 'じ', 'ジ'), ('by', 'び', 'ビ'), ('py', 'ぴ', 'ピ')]
    h = [kana_table()]
    h.append('<table class="lg kana yo"><caption>YŌON · consonant + small ゃ ゅ ょ</caption><tbody>')
    for i in range(0, len(Y), 2):
        row = ''
        for r, hi, ka in Y[i:i + 2]:
            row += f'<td class="en n">{r}</td>' + ''.join(f'<td><span class="g f-jp" lang="ja">{hi}{sh}{ka}{sk}</span><span class="t">{r}{v if not (r in ("sh","ch","j")) else v[1:] if False else v}</span></td>'
                                                       for sh, sk, v in [('ゃ', 'ャ', 'a'), ('ゅ', 'ュ', 'u'), ('ょ', 'ョ', 'o')])
        if len(Y[i:i + 2]) == 1: row += '<td></td>' * 4
        h.append(f'<tr>{row}</tr>')
    h.append('</tbody></table>')
    h.append('<p class="note"><b>Reading rules.</b> Long vowels: おう / ou = ō, えい = ē; katakana uses ー (コーヒー kōhī, coffee). Small っ/ッ doubles the next consonant (きって kitte, stamp). '
             'As particles, は = wa, へ = e, を = o. Katakana writes foreign words: タクシー takushī, taxi. '
             'Kanji carry meaning; the SIGNS box on the Japanese page lists the ones worth memorising.</p>')
    return Page('LG', 'LG-KANA', 'KANA', 'Two syllabaries, 46 sounds each. Half the menu is English in disguise.', ''.join(h),
                see=['LG-JA'], jp='仮名', opts={'index': 'kana;hiragana;katakana'})

def hangul_page():
    from build import Page
    L = [('ㄱ', 0, 'g'), ('ㄴ', 2, 'n'), ('ㄷ', 3, 'd'), ('ㄹ', 5, 'r'), ('ㅁ', 6, 'm'), ('ㅂ', 7, 'b'), ('ㅅ', 9, 's'), ('ㅇ', 11, '–'), ('ㅈ', 12, 'j'), ('ㅊ', 14, 'ch'), ('ㅋ', 15, 'k'), ('ㅌ', 16, 't'), ('ㅍ', 17, 'p'), ('ㅎ', 18, 'h')]
    V = [('ㅏ', 0, 'a'), ('ㅑ', 2, 'ya'), ('ㅓ', 4, 'eo'), ('ㅕ', 6, 'yeo'), ('ㅗ', 8, 'o'), ('ㅛ', 12, 'yo'), ('ㅜ', 13, 'u'), ('ㅠ', 17, 'yu'), ('ㅡ', 18, 'eu'), ('ㅣ', 20, 'i')]
    h = ['<table class="lg hg"><caption>SYLLABLE GRID · consonant (row) + vowel (column)</caption><thead><tr><th></th>' +
         ''.join(f'<th><span class="f-kr" lang="ko">{v}</span><br>{r}</th>' for v, _, r in V) + '</tr></thead><tbody>']
    for c, li, cr in L:
        h.append(f'<tr><th><span class="f-kr" lang="ko">{c}</span> {cr}</th>' + ''.join(f'<td class="f-kr" lang="ko">{chr(0xAC00 + (li * 21 + vi) * 28)}</td>' for _, vi, _ in V) + '</tr>')
    h.append('</tbody></table>')
    h.append(grid('DOUBLED CONSONANTS (tense) AND COMPOUND VOWELS', HANGUL_C[14:] + HANGUL_V[10:], 8, 'ko', 'c8 il'))
    h.append('<table class="lg code"><caption>FINAL CONSONANT (받침 batchim) · only 7 sounds</caption><tbody>'
             '<tr><td>k</td><td><span class="f-kr" lang="ko">ㄱ ㅋ ㄲ</span></td><td>n</td><td><span class="f-kr" lang="ko">ㄴ</span></td><td>t</td><td><span class="f-kr" lang="ko">ㄷ ㅅ ㅆ ㅈ ㅊ ㅌ ㅎ</span></td></tr>'
             '<tr><td>l</td><td><span class="f-kr" lang="ko">ㄹ</span></td><td>m</td><td><span class="f-kr" lang="ko">ㅁ</span></td><td>p</td><td><span class="f-kr" lang="ko">ㅂ ㅍ</span> · ng <span class="f-kr" lang="ko">ㅇ</span></td></tr></tbody></table>')
    h.append('<p class="note">Write and read each block top-left → right → bottom: 한 = ㅎ h + ㅏ a + ㄴ n. ㅇ is silent at the start and "ng" at the end (응 eung). '
             'Before a vowel, a final consonant slides into the next syllable: 한국어 han-gu-geo. Romanisation: Revised Romanization (South Korea, 2000).</p>')
    return Page('LG', 'LG-HANGUL', 'HANGUL', 'Designed in 1443 to be learned in a morning. It works: the grid below is the whole system.', ''.join(h),
                see=['LG-KO'], jp='한글', opts={'index': 'Hangul;Korean alphabet'})

ZY37 = [('ㄅ','b'),('ㄆ','p'),('ㄇ','m'),('ㄈ','f'),('ㄉ','d'),('ㄊ','t'),('ㄋ','n'),('ㄌ','l'),('ㄍ','g'),('ㄎ','k'),('ㄏ','h'),
        ('ㄐ','j'),('ㄑ','q'),('ㄒ','x'),('ㄓ','zh(i)'),('ㄔ','ch(i)'),('ㄕ','sh(i)'),('ㄖ','r(i)'),('ㄗ','z(i)'),('ㄘ','c(i)'),('ㄙ','s(i)'),
        ('ㄚ','a'),('ㄛ','o'),('ㄜ','e'),('ㄝ','ê'),('ㄞ','ai'),('ㄟ','ei'),('ㄠ','ao'),('ㄡ','ou'),('ㄢ','an'),('ㄣ','en'),('ㄤ','ang'),('ㄥ','eng'),('ㄦ','er'),
        ('ㄧ','i · yi'),('ㄨ','u · wu'),('ㄩ','ü · yu')]
# rows: final, (plain), +ㄧ, +ㄨ, +ㄩ ; each cell (zhuyin, after-initial, standalone)
ZYMF = [('—', None, ('ㄧ','i','yi'), ('ㄨ','u','wu'), ('ㄩ','ü','yu')),
        ('ㄚ', 'a', ('ㄧㄚ','ia','ya'), ('ㄨㄚ','ua','wa'), None),
        ('ㄛ', 'o', None, ('ㄨㄛ','uo','wo'), None),
        ('ㄝ', 'ê', ('ㄧㄝ','ie','ye'), None, ('ㄩㄝ','üe','yue')),
        ('ㄞ', 'ai', None, ('ㄨㄞ','uai','wai'), None),
        ('ㄟ', 'ei', None, ('ㄨㄟ','ui','wei'), None),
        ('ㄠ', 'ao', ('ㄧㄠ','iao','yao'), None, None),
        ('ㄡ', 'ou', ('ㄧㄡ','iu','you'), None, None),
        ('ㄢ', 'an', ('ㄧㄢ','ian','yan'), ('ㄨㄢ','uan','wan'), ('ㄩㄢ','üan','yuan')),
        ('ㄣ', 'en', ('ㄧㄣ','in','yin'), ('ㄨㄣ','un','wen'), ('ㄩㄣ','ün','yun')),
        ('ㄤ', 'ang', ('ㄧㄤ','iang','yang'), ('ㄨㄤ','uang','wang'), None),
        ('ㄥ', 'eng', ('ㄧㄥ','ing','ying'), ('ㄨㄥ','ong','weng'), ('ㄩㄥ','iong','yong')),
]
ZYTONE = [('ˉ','1 陰平','high 55','媽','ㄇㄚ','mā','mother'),('ˊ','2 陽平','rising 35','麻','ㄇㄚˊ','má','hemp'),
          ('ˇ','3 上聲','dip 214','馬','ㄇㄚˇ','mǎ','horse'),('ˋ','4 去聲','fall 51','罵','ㄇㄚˋ','mà','scold'),('˙','0 輕聲','light','嗎','˙ㄇㄚ','ma','question')]
ZYKEY = ['1ㄅ 2ㄉ 3ˇ 4ˋ 5ㄓ 6ˊ 7˙ 8ㄚ 9ㄞ 0ㄢ -ㄦ', 'qㄆ wㄊ eㄍ rㄐ tㄔ yㄗ uㄧ iㄛ oㄟ pㄣ',
         'aㄇ sㄋ dㄎ fㄑ gㄕ hㄘ jㄨ kㄜ lㄠ ;ㄤ', 'zㄈ xㄌ cㄏ vㄒ bㄖ nㄙ mㄩ ,ㄝ .ㄡ /ㄥ']

def zhuyin_page():
    from build import Page
    Z = lambda t: f'<span class="f-tc" lang="zh-Hant">{E(t)}</span>'
    h = ['<table class="zy37"><caption>THE 37 SYMBOLS · official order (= Unicode U+3105–3129) · Pinyin</caption><tbody>']
    for i in range(0, 37, 10):
        row = ZY37[i:i + 10]
        h.append('<tr>' + ''.join(f'<td><b class="n">{i + j + 1}</b>{Z(g)}<span class="t">{E(t)}</span></td>' for j, (g, t) in enumerate(row))
                 + '<td></td>' * (10 - len(row)) + '</tr>')
    h.append('</tbody></table>')
    h.append('<p class="note zyn">1–21 initials · 22–34 finals · 35–37 medials. (i): ' + Z('ㄓ') + ' alone = <i>zhi</i>. ' + Z('ㄖ') + ' is a box with an inner stroke (from ' + Z('日') + '), not a missing glyph.</p>')
    h.append('<table class="zymf"><caption>MEDIAL × FINAL · after an initial · standing alone</caption><thead><tr><th>final</th><th>+ ' + Z('ㄧ') + ' i</th><th>+ ' + Z('ㄨ') + ' u</th><th>+ ' + Z('ㄩ') + ' ü</th></tr></thead><tbody>')
    for fin, py, *cs in ZYMF:
        tds = [f'<td>{Z(fin)} <span class="t">{E(py)}</span></td>' if py else '<td class="x">medial alone</td>']
        for c in cs:
            tds.append(f'<td>{Z(c[0])} <span class="t">{E(c[1])} · {E(c[2])}</span></td>' if c else '<td class="x">—</td>')
        h.append('<tr>' + ''.join(tds) + '</tr>')
    h.append('</tbody></table>')
    h.append('<table class="zyt"><caption>TONE MARKS · Chao pitch 5 = top of voice · after the syllable; vertical text: upper right, ' + Z('˙') + ' on top</caption><tbody><tr>')
    for m, n, d, hz, zy, py, en in ZYTONE:
        h.append(f'<td><span class="mk f-tc">{E(m)}</span><span class="t"><b>{E(n.split()[0])}</b> {Z(n.split()[1])}</span><span class="t">{E(d)}</span>'
                 f'<span class="ex">{Z(hz)} {Z(zy)}</span><span class="t">{E(py)} <i>{E(en)}</i></span></td>')
    h.append('</tr></tbody></table>')
    h.append('<p class="note zyn">' + Z('ㄜ') + ' e, ' + Z('ㄦ') + ' er take no medial. Tone 1 ' + Z('ˉ') + ' is normally left off. Max 3 symbols + tone: '
             + Z('ㄓㄨㄥ') + ' zhōng, ' + Z('ㄍㄨㄛˊ') + ' guó, ' + Z('ㄒㄩㄝˊ') + ' xué. After ' + Z('ㄐㄑㄒ') + ' Pinyin drops the dots: ' + Z('ㄐㄩ') + ' ju = jü. 3rd + 3rd → 2nd + 3rd: nǐ hǎo → ní hǎo.</p>')
    return Page('LG', 'LG-ZY', 'ZHUYIN & TONE MARKS', 'Taiwan\'s children read these 37 symbols before they read characters.', ''.join(h),
                see=['LG-ZH'], jp='注音・聲調', opts={'index': 'Zhuyin;Bopomofo;tones'})

def tone_block(title, tones, lang=None):
    """tones: (label, Chao digits, example-html). Reuses tone_svg's drawing, richer labels."""
    t = tone_svg(title, [(l, c, '') for l, c, _ in tones])
    f = FONT.get(lang, '')
    labs = ''.join(f'<td><b>{E(l)}</b> <span class="cv">{c}</span><br>{ex}</td>' for l, c, ex in tones)
    return re.sub(r'<tr><td>.*</tr></tbody>', '<tr>' + labs + '</tr></tbody>', t, flags=re.S)

def tones_page():
    from build import Page
    T = lambda x, lang: f'<span class="f-{FONT[lang]}" lang="{lang}">{E(x)}</span>'
    h = []
    h.append(tone_block('MANDARIN · 4 TONES + NEUTRAL (LG-22)', [('1 high', '55', 'mā ' + T('媽', 'zh-Hant') + ' mother'), ('2 rising', '35', 'má ' + T('麻', 'zh-Hant') + ' hemp'),
                                                       ('3 dipping', '214', 'mǎ ' + T('馬', 'zh-Hant') + ' horse'), ('4 falling', '51', 'mà ' + T('罵', 'zh-Hant') + ' scold')]))
    h.append('<p class="note tn">3 + 3 → 2 + 3 (ní hǎo) · ' + T('不', 'zh-Hant') + ' bù → bú before a 4th · ' + T('一', 'zh-Hant') + ' yī → yí before a 4th, yì before 1–3.</p>')
    h.append(tone_block('CANTONESE · JYUTPING TONES 1–6', [('1 high', '55', 'si1 ' + T('詩', 'yue') + ' poem'), ('2 hi-rise', '25', 'si2 ' + T('史', 'yue') + ' history'), ('3 mid', '33', 'si3 ' + T('試', 'yue') + ' try'),
                                                       ('4 low-fall', '21', 'si4 ' + T('時', 'yue') + ' time'), ('5 low-rise', '23', 'si5 ' + T('市', 'yue') + ' market'), ('6 low', '22', 'si6 ' + T('事', 'yue') + ' matter')], 'yue'))
    h.append('<p class="note tn">Syllables ending -p -t -k are the old "entering" tones 7–9; Jyutping writes them 1, 3, 6 (sik1 ' + T('識', 'yue') + ' know, sik6 ' + T('食', 'yue') + ' eat). Tone 1 is high-falling 53 for some older speakers.</p>')
    h.append(tone_block('THAI · 5 TONES', [('mid', '33', T('คา', 'th') + ' khaa stuck'), ('low', '21', T('ข่า', 'th') + ' khàa galangal'), ('falling', '41', T('ข้า', 'th') + ' khâa servant'),
                                          ('high', '45', T('ค้า', 'th') + ' kháa trade'), ('rising', '14', T('ขา', 'th') + ' khǎa leg')], 'th'))
    h.append('<table class="lg thr"><caption>THAI · WHICH TONE? CONSONANT CLASS × SYLLABLE × MARK</caption><thead><tr><th>class</th><th>live</th><th>dead</th><th>' + T('่', 'th') + ' mai ek</th><th>' + T('้', 'th') + ' mai tho</th></tr></thead><tbody>'
             '<tr><td>middle 9: ' + T('ก จ ด ต ฎ ฏ บ ป อ', 'th') + '</td><td>mid</td><td>low</td><td>low</td><td>falling</td></tr>'
             '<tr><td>high 11: ' + T('ข ฃ ฉ ฐ ถ ผ ฝ ศ ษ ส ห', 'th') + '</td><td>rising</td><td>low</td><td>low</td><td>falling</td></tr>'
             '<tr><td>low 24: all others</td><td>mid</td><td>short high · long falling</td><td>falling</td><td>high</td></tr></tbody></table>')
    h.append('<p class="note tn"><b>Live</b> = long vowel or ends in m n ng y w; <b>dead</b> = short vowel or ends in p t k. ' + T('๊', 'th') + ' mai tri (high) and ' + T('๋', 'th') + ' mai chattawa (rising) go on middle class only. '
             + T('ห', 'th') + ' before a low sonorant makes it high: ' + T('หมา', 'th') + ' mǎa dog. Test: ' + T('ไม้ใหม่ไม่ไหม้ไหม', 'th') + ' mái mài mâi mâi mǎi, "doesn\'t new wood burn?"</p>')
    h.append(tone_block('VIETNAMESE (NORTHERN) · 6 TONES, MARKED ON THE VOWEL', [('ngang', '33', 'ma ghost'), ('huyền', '21', 'mà but'), ('sắc', '35', 'má mother'),
                                          ('hỏi', '313', 'mả tomb'), ('ngã', '35', 'mã horse'), ('nặng', '21', 'mạ seedling')]))
    h.append('<p class="note tn">Ngã and nặng add a glottal catch. In the south hỏi and ngã sound the same. Chao numbers: 5 = top of your voice, 1 = bottom. Textbook norms; speech varies.</p>')
    return Page('LG', 'LG-TN', 'TONES: CHINESE, THAI, VIETNAMESE', 'Same syllable, different pitch, different word.', ''.join(h),
                see=['LG-ZY', 'LG-23', 'LG-06'], jp='聲調', opts={'index': 'tones;Cantonese tones;Thai tones;Vietnamese tones;tone sandhi;Thai consonant classes'})

GIONGO_I = [
 ('WEATHER', [('ザーザー', 'zā-zā', 'pouring rain'), ('シトシト', 'shito-shito', 'steady drizzle'), ('ポツポツ', 'potsu-potsu', 'first drops; scattered'), ('ゴロゴロ', 'goro-goro', 'thunder rumbling'),
              ('ピカッ', 'pika!', 'lightning flash'), ('ビュービュー', 'byū-byū', 'wind howling'), ('そよそよ', 'soyo-soyo', 'gentle breeze'), ('しんしん', 'shin-shin', 'snow falling silently'),
              ('カンカン', 'kan-kan', 'blazing sun'), ('ジメジメ', 'jime-jime', 'damp, humid'), ('カラッ', 'kara!', 'crisp and dry')]),
 ('SOUNDS', [('ドンドン', 'don-don', 'banging (door, drum)'), ('トントン', 'ton-ton', 'knocking, tapping'), ('ガチャ', 'gacha', 'click of a lock or handle'), ('バタン', 'batan', 'slam'),
             ('ガシャン', 'gashan', 'crash, breaking'), ('パチパチ', 'pachi-pachi', 'crackling fire; applause'), ('ジュージュー', 'jū-jū', 'sizzling'), ('グツグツ', 'gutsu-gutsu', 'simmering'),
             ('カチカチ', 'kachi-kachi', 'ticking clock'), ('ピーポーピーポー', 'pīpō-pīpō', 'ambulance siren'), ('ウーウー', 'ū-ū', 'police or fire siren')]),
 ('ANIMALS', [('ワンワン', 'wan-wan', 'dog'), ('ニャー', 'nyā', 'cat'), ('モー', 'mō', 'cow'), ('ブーブー', 'bū-bū', 'pig'), ('コケコッコー', 'kokekokkō', 'rooster'),
              ('カーカー', 'kā-kā', 'crow'), ('ケロケロ', 'kero-kero', 'frog'), ('メー', 'mē', 'sheep, goat'), ('ヒヒーン', 'hihīn', 'horse'), ('ミーンミーン', 'mīn-mīn', 'cicada')]),
]
GIONGO_S = [
 ('TEXTURE & LOOK', [('ピカピカ', 'pika-pika', 'sparkling, shiny'), ('キラキラ', 'kira-kira', 'glittering, twinkling'), ('ツルツル', 'tsuru-tsuru', 'slippery; smooth'),
              ('ザラザラ', 'zara-zara', 'rough, gritty'), ('サラサラ', 'sara-sara', 'silky, dry and smooth'), ('ベタベタ', 'beta-beta', 'sticky'), ('ヌルヌル', 'nuru-nuru', 'slimy'),
              ('フワフワ', 'fuwa-fuwa', 'fluffy, soft'), ('ボロボロ', 'boro-boro', 'worn out, in tatters'), ('バラバラ', 'bara-bara', 'scattered, in pieces'),
              ('グチャグチャ', 'gucha-gucha', 'messy, squashed'), ('ピッタリ', 'pittari', 'exact fit')]),
 ('FOOD', [('サクサク', 'saku-saku', 'crisp, flaky'), ('パリパリ', 'pari-pari', 'crunchy-thin (crackers, nori)'), ('モチモチ', 'mochi-mochi', 'chewy, springy'),
           ('アツアツ', 'atsu-atsu', 'piping hot'), ('トロトロ', 'toro-toro', 'melting, syrupy'), ('ペコペコ', 'peko-peko', 'starving (お腹が～)'), ('カラカラ', 'kara-kara', 'parched (喉が～)')]),
 ('PEOPLE & MOODS', [('ヘトヘト', 'heto-heto', 'exhausted'), ('ワクワク', 'waku-waku', 'excited'), ('イライラ', 'ira-ira', 'irritated'), ('ニコニコ', 'niko-niko', 'smiling'),
           ('ジロジロ', 'jiro-jiro', 'staring'), ('ソワソワ', 'sowa-sowa', 'restless, fidgety'), ('のんびり', 'nonbiri', 'relaxed, unhurried'), ('ウロウロ', 'uro-uro', 'wandering around'), ('ノロノロ', 'noro-noro', 'sluggish, crawling'), ('ギリギリ', 'giri-giri', 'only just; last minute'),
           ('ぐっすり', 'gussuri', 'sound asleep'), ('ペラペラ', 'pera-pera', 'fluent (英語がペラペラ)'), ('シーン', 'shīn', 'dead silence')]),
]
GIONGO_II = [
 ('PAIN', [('ズキズキ', 'zuki-zuki', 'throbbing (head, tooth, wound)'), ('ガンガン', 'gan-gan', 'pounding headache'), ('キリキリ', 'kiri-kiri', 'sharp, twisting (stomach)'),
           ('シクシク', 'shiku-shiku', 'dull, nagging ache'), ('チクチク', 'chiku-chiku', 'prickling, needle-like'), ('ヒリヒリ', 'hiri-hiri', 'burning, smarting (burn, graze)'),
           ('ピリピリ', 'piri-piri', 'stinging, tingling'), ('ジンジン', 'jin-jin', 'throbbing numbness (after a blow, cold)'), ('ビリビリ', 'biri-biri', 'electric, shooting'),
           None]),
 ('STOMACH & SKIN', [('ムカムカ', 'muka-muka', 'nauseous'), ('ゴロゴロ', 'goro-goro', 'rumbling gut; grit in the eye'), ('パンパン', 'pan-pan', 'swollen tight'),
           ('ムズムズ', 'muzu-muzu', 'itchy-crawly (nose, skin)'), ('ガサガサ', 'gasa-gasa', 'rough, dry, cracked skin')]),
 ('BREATH, HEART, BALANCE', [('ゼーゼー', 'zē-zē', 'wheezing'), ('ハアハア', 'hā-hā', 'panting, breathless'), ('ゴホゴホ', 'goho-goho', 'heavy, wet cough'),
           ('コンコン', 'kon-kon', 'dry, light cough'), ('ドキドキ', 'doki-doki', 'pounding heart, palpitations'), ('クラクラ', 'kura-kura', 'light-headed, dizzy'),
           ('フラフラ', 'fura-fura', 'unsteady, weak on the feet'), ('グルグル', 'guru-guru', 'spinning (vertigo)'), ('ゾクゾク', 'zoku-zoku', 'chills, shivers'),
           ('ぐったり', 'guttari', 'limp, listless (sick child)'), None]),
]
BODY = [('頭', 'atama', 'head'), ('目', 'me', 'eye'), ('耳', 'mimi', 'ear'), ('歯', 'ha', 'tooth'), ('喉', 'nodo', 'throat'), ('胸', 'mune', 'chest'),
        ('お腹', 'onaka', 'belly'), ('背中', 'senaka', 'back'), ('腰', 'koshi', 'lower back'), ('腕', 'ude', 'arm'), ('手', 'te', 'hand'), ('足', 'ashi', 'leg, foot')]

def gtable(groups, cls=''):
    h = [f'<table class="lg gio {cls}"><colgroup><col style="width:20mm"><col style="width:17mm"><col></colgroup><tbody>']
    for g, items in groups:
        h.append(f'<tr class="grp"><td colspan="3">{E(g)}</td></tr>')
        for jp, ro, en in [i for i in items if i]:
            h.append(f'<tr><td class="g f-jp" lang="ja">{E(jp)}</td><td class="rd">{E(ro)}</td><td class="gm">{E(en)}</td></tr>')
    h.append('</tbody></table>')
    return ''.join(h)

LATIN_GROUPS = [
 ('LG-01', ['SPANISH', 'PORTUGUESE (BRAZIL)', 'ITALIAN'], 'Spanish: ¿ ¡ open questions and exclamations. Brazil: <i>obrigado</i> (man speaking) / <i>obrigada</i> (woman). Italian <i>per favore</i> = please; <i>prego</i> = you\'re welcome / go ahead.'),
 ('LG-02', ['FRENCH', 'ROMANIAN', 'LATIN'], 'French: vous for strangers, tu for friends. Romanian ă = uh, â/î = ɨ, ș = sh, ț = ts. Latin is for inscriptions, priests and showing off; † marks gaps no Roman needed to fill.'),
 ('LG-03', ['GERMAN', 'DUTCH', 'SWEDISH'], 'German nouns are capitalised; <i>Sie</i> (formal) vs <i>du</i>. Dutch g = throaty h. Swedish <i>tack</i> covers thanks, please and you\'re welcome.'),
 ('LG-04', ['NORWEGIAN (BOKMÅL)', 'FINNISH', 'HUNGARIAN'], 'Finnish and Hungarian are not Indo-European: stress always falls on the first syllable. Hungarian <i>sz</i> = s, <i>s</i> = sh, <i>cs</i> = ch, <i>gy</i> ≈ dy.'),
 ('LG-05', ['POLISH', 'CZECH', 'TURKISH'], 'Polish <i>ł</i> = w, <i>w</i> = v, <i>sz</i> = sh, <i>cz</i> = ch. Czech <i>ř</i> = rolled r + zh. Turkish <i>ı</i> (dotless) = ɨ, <i>ç</i> = ch, <i>ş</i> = sh, <i>ğ</i> lengthens the vowel.'),
 ('LG-06', ['INDONESIAN', 'TAGALOG', 'VIETNAMESE'], 'Indonesian has no tones, plurals or tenses: the easiest language on this tab. Tagalog: add <i>po</i> for respect. Vietnamese is tonal; the accents are the tones, so do not drop them.'),
 ('LG-07', ['SWAHILI', 'SHONA'], 'Swahili is the lingua franca of East Africa; <i>Jambo</i> / <i>Habari?</i> = hello. Shona (Zimbabwe): stress the second-last syllable. Both spell as they sound. Swahili time starts at dawn: <i>saa moja</i> (hour one) = 7 a.m. Shona hello: <i>Mhoro!</i> Greet Swahili elders <i>Shikamoo</i>; they answer <i>Marahaba</i>.'),
 ('LG-08', ['MĀORI', 'SAMOAN', 'TONGAN'], 'Polynesian: every vowel is pronounced, macron = long vowel, <i>ʻ</i> (ʻokina/fakauʻa) = glottal stop. Samoan <i>g</i> = ng.'),
 ('LG-09', ['HAWAIIAN', 'NAVAJO', "CENTRAL ALASKAN YUP'IK"], 'Navajo: ł = voiceless l, nasal hook (ą) = nasal vowel, ʼ = glottal stop, accents = high tone. Yup\'ik counts in 20s (yuinaq = 20 = "a person": fingers and toes). † = unverified; ask a speaker.'),
]

NL_ORDER = [('LG-10', 'GREEK (MODERN)', 'el', 'ΕΛΛΗΝΙΚΆ'), ('LG-11', 'ANCIENT GREEK', 'grc', ''), ('LG-12', 'RUSSIAN', 'ru', ''), ('LG-13', 'UKRAINIAN', 'uk', ''),
            ('LG-15', 'ARABIC (MODERN STANDARD)', 'ar', ''), ('LG-16', 'COPTIC', 'cop', ''), ('LG-17', 'FARSI (PERSIAN)', 'fa', ''), ('LG-18', 'HEBREW (MODERN)', 'he', ''),
            ('LG-19', 'HEBREW (BIBLICAL)', 'he', ''), ('LG-21', 'BENGALI', 'bn', ''), ('LG-22', 'SANSKRIT', 'sa', ''), ('LG-23', 'THAI', 'th', ''), ('LG-24', 'KHMER', 'km', ''),
            ('LG-25', 'MANDARIN (TAIWAN)', 'zh-Hant', ''), ('LG-26', 'CANTONESE', 'yue', ''), ('LG-27', 'KOREAN', 'ko', ''), ('LG-28', 'JAPANESE', 'ja', '')]

def nl_page(code, name, lang):
    from build import Page
    d = LF.NONLATIN[name]
    f = FONT.get(lang, '')
    body = [f'<p class="lghead"><span class="endo f-{f}" lang="{lang}">{E(d["endonym"])}</span><span class="scr">{E(d["script"])}</span></p>']
    body.append(nl_table(d, lang, d.get('zhuyin')))
    if name in ('JAPANESE', 'MANDARIN (TAIWAN)'):
        body.append(numgrid(d['nums'], lang))
    else:
        body.append(nums_table(d['nums'], lang, d.get('digits')))
    if name == 'KOREAN':
        body.append(grid('NATIVE NUMBERS 1–10, 20 · counting things, hours, age', d['native'], 11, 'ko', 'c11 sm'))
    ex = {'GREEK (MODERN)': lambda: grid('ALPHABET', GREEK, 6, 'el', 'c6 il'),
          'RUSSIAN': lambda: grid('ALPHABET · 33 letters', CYR, 7, 'ru', 'c7 il'),
          'UKRAINIAN': lambda: grid('LETTERS THAT DIFFER FROM RUSSIAN', UKR, 4, 'uk', 'c4 il'),
          'COPTIC': lambda: grid('GREEK-DERIVED LETTERS', COPTIC_GR, 8, 'cop', 'c8 il') + grid('DEMOTIC-DERIVED LETTERS (no Greek equivalent)', COPTIC, 4, 'cop', 'c4 il'),
          'MANDARIN (TAIWAN)': lambda: signs('zh-Hant'),
          'KOREAN': lambda: signs('ko'),
          'CANTONESE': lambda: signs('yue'),
          'HEBREW (BIBLICAL)': lambda: grid('ALEF-BET · right to left · number value last; final forms second', HEBREW, 6, 'he', 'il'),
          'ARABIC (MODERN STANDARD)': lambda: grid('ALPHABET · letters join; shapes change at start, middle and end of a word', ARABIC, 7, 'ar', 'c7 il'),
          'FARSI (PERSIAN)': lambda: grid('LETTERS ADDED TO THE ARABIC ALPHABET', FARSI_X, 6, 'ar', 'c6 il'),
          'SANSKRIT': lambda: grid('DEVANAGARI · vowels, then consonants in phonetic order (Hindi uses the same script)', DEVA, 8, 'hi', 'c8 il'),
          'JAPANESE': lambda: signs('ja')}.get(name)
    if ex: body.append(ex())
    if name in MORE_NL: body.append(more_nl(name, lang))
    if name != 'KOREAN' and d.get('note'): body.append(f'<p class="note">{E(d["note"])}</p>')
    elif name == 'KOREAN': body.append('<p class="note">Hangul is an alphabet packed into syllable blocks: 한 = ㅎ h + ㅏ a + ㄴ n. Sejong the Great published it in 1446 so anyone could learn to read in days.</p>')
    title = short(name).upper() if name not in ('HEBREW (MODERN)', 'HEBREW (BIBLICAL)', 'GREEK (MODERN)', 'MANDARIN (TAIWAN)', 'ARABIC (MODERN STANDARD)', 'FARSI (PERSIAN)') else name
    jp = {'ja': '日本語', 'zh-Hant': '華語', 'yue': '廣東話', 'ko': '한국어'}.get(lang, '')
    disp = {'HEBREW (MODERN)': 'Hebrew (Modern)', 'HEBREW (BIBLICAL)': 'Hebrew (Biblical)', 'GREEK (MODERN)': 'Greek (Modern)', 'MANDARIN (TAIWAN)': 'Mandarin (Taiwan)',
            'ARABIC (MODERN STANDARD)': 'Arabic (MSA)', 'FARSI (PERSIAN)': 'Farsi (Persian)'}.get(name, short(name))
    return Page('LG', code, title, '', ''.join(body), see=['LG-00'], opts={'index': disp})

def hindi_urdu_page():
    from build import Page
    H = LF.HINDI_URDU
    h = ['<p class="lghead"><span class="endo f-dv" lang="hi">हिन्दी</span> · <span class="endo f-ar" lang="ur">اردو</span><span class="scr">Devanagari · Perso-Arabic</span></p>']
    h.append('<table class="lg hu"><thead><tr><th></th><th>Hindi</th><th>Urdu</th><th>reading</th></tr></thead><tbody>')
    for k, hi, ur, rd in H['rows']:
        h.append(f'<tr>{en_cell(k)}<td class="nat f-dv" lang="hi">{E(hi)}</td><td class="nat f-ar" lang="ur" dir="rtl">{E(ur)}</td><td class="rd">{E(rd)}</td></tr>')
    h.append('</tbody></table>')
    h.append('<table class="lg nums hu"><caption>NUMBERS</caption><tbody>')
    N = H['nums']; half = 7
    for i in range(half):
        row = ''
        for j in (i, i + half):
            if j < len(N):
                n, hi, ur, rd = N[j]
                row += f'<td class="en n">{n}</td><td class="nat f-dv" lang="hi">{hi}</td><td class="nat f-ar" lang="ur">{ur}</td><td class="rd">{rd}</td>'
            else:
                row += '<td class="en n">0–9</td><td class="nat f-dv dg" colspan="3" lang="hi">० १ २ ३ ४ ५ ६ ७ ८ ९ · <span lang="ur" class="f-ar">۰ ۱ ۲ ۳ ۴ ۵ ۶ ۷ ۸ ۹</span></td>'
        h.append(f'<tr>{row}</tr>')
    h.append('</tbody></table>')
    h.append('<p class="note">Speech is shared; vocabulary splits at the formal end (Sanskrit loans in Hindi, Persian and Arabic loans in Urdu). The colloquial middle, "Hindustani", '
             'works across north India and Pakistan. Verbs agree with the speaker\'s gender: <i>samjhā</i> (m) / <i>samjhī</i> (f).</p>')
    return Page('LG', 'LG-20', 'HINDI · URDU · HINDUSTANI', '', ''.join(h), see=['LG-00'], opts={'index': 'Hindi;Urdu;Hindustani'})

def giongo_pages():
    from build import Page
    i1 = ('<p class="note"><b>擬音語 giongo</b> imitate sounds; <b>擬態語 gitaigo</b> describe states and manners. Japanese uses them constantly, including in clinics. '
          'Pattern: doubled (ザーザー) = continuous; with ッ (ピカッ) = sudden, once; with ン = resonant; katakana feels louder. '
          'Use them with と, する or だ: 雨がザーザー降っている <i>ame ga zāzā futte iru</i>, it is pouring.</p>')
    p1 = Page('LG', 'LG-29', 'GIONGO I: SOUNDS', 'Japanese has a word for the sound of snow falling. The sound is silence.', i1 + gtable(GIONGO_I),
              see=['LG-28', 'LG-KANA'], jp='擬音語', opts={'index': 'giongo;gitaigo;onomatopoeia'})
    i2 = ('<p class="note">Gitaigo describe how things feel, look and behave. Most work as adverbs with と or as する verbs: '
          '床がツルツルしている <i>yuka ga tsurutsuru shite iru</i>, the floor is slippery; お腹がペコペコだ <i>onaka ga pekopeko da</i>, I am starving.</p>')
    p1b = Page('LG', 'LG-29b', 'GITAIGO II: STATES', 'Words for things that make no sound at all, which is most things.', i2 + gtable(GIONGO_S),
              see=['LG-29', 'LG-30'], jp='擬態語', opts={'index': 'gitaigo;mimetic words'})
    body = ['<div class="box key"><div class="bh">TELL A DOCTOR WHERE AND HOW IT HURTS</div><p class="lgsay"><span class="f-jp" lang="ja">［部位］が［擬態語］します。</span> <i>[part] ga [word] shimasu.</i><br>'
            '<span class="f-jp" lang="ja">頭がズキズキします。</span> <i>atama ga zukizuki shimasu</i>: my head is throbbing.<br>'
            '<span class="f-jp" lang="ja">痛い！</span> <i>itai!</i> it hurts · <span class="f-jp" lang="ja">熱があります</span> <i>netsu ga arimasu</i> I have a fever</p></div>']
    body.append(gtable(GIONGO_II, 'med'))
    body.append('<table class="lg chart c6"><caption>BODY PARTS ［部位］</caption><tbody>')
    for i in range(0, len(BODY), 6):
        body.append('<tr>' + ''.join(f'<td><span class="g f-jp" lang="ja">{E(a)}</span><span class="t">{E(b)} · {E(c)}</span></td>' for a, b, c in BODY[i:i + 6]) + '</tr>')
    body.append('</tbody></table>')
    p2 = Page('LG', 'LG-30', 'GITAIGO III: SYMPTOMS', 'Point at the word. Japanese doctors ask "how does it hurt?" and expect one of these.', ''.join(body),
              see=['LG-28', 'EM-00'], jp='痛みの擬態語', opts={'index': 'giongo symptoms;pain words Japanese;Japanese doctor'})
    return [p1, p1b, p2]

def index_page(order, scripts=()):
    from build import Page
    h = ['<p>Every language page carries the same 15 phrases and 13 numbers in the same order. '
         'The phrases in <b class="r">red</b> are the ones that save lives. Non-Latin scripts get a reading column: say it as an English speaker would. '
         '<span class="dag">†</span> = no attested or verified form; check with a speaker.</p>']
    import build as _b
    cuts = sorted(int(x[3:]) for x in _b.CUT if x.startswith('LG-'))
    fin = lambda c: '%02d' % (int(c[3:]) - sum(1 for k in cuts if k < int(c[3:])))
    if scripts:
        h.append('<p class="wsx"><b>WRITING SYSTEMS</b>: ' + ' · '.join(f'{E(n)} <b class="m">{fin(c)}</b>' for c, n in scripts) + '</p>')
    h.append('<table class="lg idx"><tbody>')
    half = (len(order) + 1) // 2
    for i in range(half):
        row = ''
        for j in (i, i + half):
            if j < len(order):
                c, nm, en = order[j]
                row += f'<td class="c">{fin(c)}</td><td>{E({"Hebrew (Biblical)": "Hebrew (Bibl.)", "Hebrew (Modern)": "Hebrew (Mod.)"}.get(nm, nm))}</td><td class="endo">{E(en)}</td>'
            else:
                row += '<td></td><td></td><td></td>'
        h.append(f'<tr>{row}</tr>')
    h.append('</tbody></table>')
    h.append('<div class="box key"><div class="bh">WHEN YOU HAVE NO WORDS AT ALL</div><p>Point at the phrase on the page. Draw it. Numbers: write them in 0–9, '
             'which nearly the whole world reads, and count on fingers.</p><p>Bridge languages: French (West and Central Africa), Spanish (Latin America), Russian (ex-USSR), Swahili (East Africa), Arabic (Morocco to Iraq).</p></div>')
    return Page('LG', 'LG-00', 'LANGUAGES', 'Forty-seven languages, one key: the same rows on every page.', ''.join(h),
                jp='語', kind='opener', opts={'kind': 'opener', 'joke': 'Babel fish not included.', 'index': 'languages;phrases;numbers in languages'})

def pages(existing, Page):
    R = raw()
    out = []
    lat = {c: (n, note) for c, n, note in LATIN_GROUPS}
    nl = {c: (n, l) for c, n, l, _ in NL_ORDER}
    ordered = []
    seq = ['LG-01', 'LG-02', 'LG-03', 'LG-04', 'LG-05', 'LG-10', 'LG-11', 'LG-12', 'LG-13', 'LG-15', 'LG-16', 'LG-17', 'LG-18', 'LG-19', 'LG-20', 'LG-21', 'LG-22',
           'LG-23', 'LG-24', 'LG-06', 'LG-25', 'LG-26', 'LG-27', 'LG-28', 'GIO', 'LG-07', 'LG-08', 'LG-09']
    body = []
    for c in seq:
        if c in lat: body.append(latin_page(c, lat[c][0], R, lat[c][1]))
        elif c in nl: body.append(nl_page(c, *nl[c]))
        elif c == 'LG-20': body.append(hindi_urdu_page())
        elif c == 'GIO': body += giongo_pages()
        if c == 'LG-25': body.append(zhuyin_page()); body.append(tones_page())
        if c == 'LG-27': body.append(hangul_page())
        if c == 'LG-28': body.append(kana_page())
    import gen_scripts
    body += gen_scripts.pages()
    alias = {'LG-JA': 'LG-28', 'LG-KO': 'LG-27', 'LG-ZH': 'LG-25'}
    for q in body: q.see = [alias.get(x, x) for x in q.see]
    # renumber sequentially (two-phase so old and new codes never collide)
    mp = {p.code: f'LG-{i:02d}' for i, p in enumerate(body, 1)}
    for p in body:
        p.code = mp[p.code]
        p.see = [mp.get(x, x) for x in p.see]
    t2c = {p.title: p.code for p in body}
    for p in body: p.see = [t2c.get(x[2:], x) if x.startswith('T:') else x for x in p.see]
    # index entries
    for p in body:
        names = []
        if p.opts.get('script'): continue
        if p.title.startswith(('GIONGO', 'GITAIGO')) or p.title in ('KANA', 'HANGUL', 'ZHUYIN & TONE MARKS', 'TONES: CHINESE, THAI, VIETNAMESE'): continue
        for nm in (p.opts.get('index') or '').split(';'):
            if nm: names.append(nm)
        p._langs = names
    idx = []
    for p in body:
        for nm in getattr(p, '_langs', []):
            idx.append((p.code, nm, ''))
    endo = {short(k): v['endonym'] for k, v in R.items()}
    endo.update({short(k): v['endonym'] for k, v in LF.NONLATIN.items()})
    endo.update({v: LF.NONLATIN[k]['endonym'] for k, v in [('HEBREW (MODERN)', 'Hebrew (Modern)'), ('HEBREW (BIBLICAL)', 'Hebrew (Biblical)'), ('GREEK (MODERN)', 'Greek (Modern)'), ('MANDARIN (TAIWAN)', 'Mandarin (Taiwan)'), ('ARABIC (MODERN STANDARD)', 'Arabic (MSA)'), ('FARSI (PERSIAN)', 'Farsi (Persian)')]})
    endo['Hindi'] = 'हिन्दी'; endo['Urdu'] = 'اردو'; endo['Hindustani'] = 'हिंदुस्तानी'
    idx = [(c, n, endo.get(n, '')) for c, n, _ in idx]
    idx = [(c, {'Mandarin (Taiwan)': 'Mandarin (TW)'}.get(n, n), e) for c, n, e in idx]
    idx.append(('LG-01', 'English (key)', 'English'))
    idx.sort(key=lambda t: t[1].replace('Ā', 'A'))
    want = [('GREEK (MODERN)', 'Greek'), ('ARABIC (MODERN STANDARD)', 'Arabic'), ('HEBREW (MODERN)', 'Hebrew'), ('THAI', 'Thai'),
            ('ZHUYIN & TONE MARKS', 'Zhuyin'), ('HANGUL', 'Hangul'), ('KANA', 'Kana'), ('COPTIC', 'Coptic')]
    t2 = {p.title: p.code for p in body}
    scripts = [(p.code, p.title.split(': ', 1)[-1].title().replace('Ge’Ez', 'Ge’ez').replace('–Assamese', '').replace(' (Ethiopic)', '').replace('Sounds For Every Language', 'IPA').replace('Braille · Runes · Ogham', 'Braille · runes · Ogham')) for p in body if p.opts.get('script')]
    scripts += [(t2[t], n) for t, n in want if t in t2]
    scripts.sort(key=lambda x: x[0])
    return existing + [index_page(idx, scripts)] + body
