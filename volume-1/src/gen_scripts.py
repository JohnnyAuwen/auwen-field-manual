"""v11 LG 'Writing systems' block: script charts with romanisation and sound (IPA).
Sources: Unicode 15 code charts (letter inventory, order, digits); Omniglot and Wikipedia script articles
(sound values); IPA chart 2020 (International Phonetic Association, CC BY-SA 3.0); BANA/UEB rules (braille)."""
import html
E = html.escape

def cell(g, r, s='', gc=''):
    s = f' <i>/{E(s)}/</i>' if s and s != r else ''
    return f'<td><span class="g {gc}">{g}</span><span class="rr">{E(r)}{s}</span></td>'

def grid(items, cols, gc='', cap='', cls=''):
    h = [f'<table class="ws {cls}">' + (f'<caption>{cap}</caption>' if cap else '') + '<tbody>']
    for i in range(0, len(items), cols):
        row = items[i:i + cols]
        tds = ''.join(cell(g, r, s, gc) for g, r, s in row)
        tds += '<td class="x"></td>' * (cols - len(row))
        h.append(f'<tr>{tds}</tr>')
    h.append('</tbody></table>')
    return ''.join(h)

def note(t): return f'<p class="note wsn">{t}</p>'
def cap(t): return f'<p class="wscap">{t}</p>'

def kv(rows, head=None, cls=''):
    h = [f'<table class="wskv {cls}"><tbody>']
    if head: h.append('<tr>' + ''.join(f'<th>{x}</th>' for x in head) + '</tr>')
    for r in rows: h.append('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>')
    h.append('</tbody></table>')
    return ''.join(h)

def sp(c, t): return f'<span class="{c}">{t}</span>'

# ------------------------------------------------------------------ CYRILLIC
RU = [('А а', 'a', 'a'), ('Б б', 'b', 'b'), ('В в', 'v', 'v'), ('Г г', 'g', 'ɡ'), ('Д д', 'd', 'd'), ('Е е', 'ye/e', 'je'),
      ('Ё ё', 'yo', 'jo'), ('Ж ж', 'zh', 'ʐ'), ('З з', 'z', 'z'), ('И и', 'i', 'i'), ('Й й', 'y', 'j'), ('К к', 'k', 'k'),
      ('Л л', 'l', 'ɫ'), ('М м', 'm', 'm'), ('Н н', 'n', 'n'), ('О о', 'o', 'o'), ('П п', 'p', 'p'), ('Р р', 'r', 'r'),
      ('С с', 's', 's'), ('Т т', 't', 't'), ('У у', 'u', 'u'), ('Ф ф', 'f', 'f'), ('Х х', 'kh', 'x'), ('Ц ц', 'ts', 't͡s'),
      ('Ч ч', 'ch', 't͡ɕ'), ('Ш ш', 'sh', 'ʂ'), ('Щ щ', 'shch', 'ɕː'), ('Ъ ъ', 'hard sign', ''), ('Ы ы', 'y', 'ɨ'), ('Ь ь', 'soft sign', ''),
      ('Э э', 'e', 'e'), ('Ю ю', 'yu', 'ju'), ('Я я', 'ya', 'ja')]

def cyrillic():
    from build import Page
    b = [grid([(sp('f-cy', g), r, s) for g, r, s in RU], 7, 'f-cy', 'RUSSIAN · 33 letters · romanisation /sound/')]
    b.append(note('Stress is unmarked and changes vowels: unstressed <b>о</b> sounds like a (молоко ma-la-KO). '
                  '<b>ь</b> softens (palatalises) the consonant before it; <b>ъ</b> keeps it hard before е ё ю я. Ё is often printed as Е.'))
    b.append(cap('OTHER LANGUAGES · what changes from Russian'))
    b.append(kv([
        ['Ukrainian', sp('f-cy', 'adds Ґ g · Є ye · І i · Ї yi · ’ (apostrophe = ъ)'), sp('f-cy', 'Г = h, И = y /ɪ/, Е = e; no Ё Ъ Ы Э')],
        ['Belarusian', sp('f-cy', 'adds І i · Ў w'), sp('f-cy', 'no И Щ Ъ; spelled as said (акание)')],
        ['Serbian', sp('f-cy', 'adds Ђ đ · Ј j · Љ lj · Њ nj · Ћ ć · Џ dž'), sp('f-cy', '30 letters, one sound each; no Ё Й Щ Ъ Ы Ь Э Ю Я')],
        ['Macedonian', sp('f-cy', 'adds Ѓ gj · Ѕ dz · Ј j · Ќ kj · Љ · Њ · Џ'), sp('f-cy', '31 letters; Serbian-style, no Ђ Ћ')],
        ['Bulgarian', sp('f-cy', 'Щ = sht · Ъ = vowel ă /ɤ/'), sp('f-cy', '30 letters; no Ё Ы Э; Ь only in ьо')],
        ['Kazakh · Mongolian', sp('f-cy', 'Ә Ғ Қ Ң Ө Ұ Ү Һ І · Ө Ү'), 'Kazakh is switching to Latin'],
    ], ['', 'letters', 'differences'], 'cy'))
    b.append(cap('READ THE SIGNS'))
    b.append(kv([[sp('f-cy', 'ВХОД'), 'vkhod', 'entrance', sp('f-cy', 'ВЫХОД'), 'vykhod', 'exit'],
                 [sp('f-cy', 'АПТЕКА'), 'apteka', 'pharmacy', sp('f-cy', 'БОЛЬНИЦА'), 'bolnitsa', 'hospital'],
                 [sp('f-cy', 'ПОЛИЦИЯ'), 'politsiya', 'police', sp('f-cy', 'ВОКЗАЛ'), 'vokzal', 'rail station'],
                 [sp('f-cy', 'М · Ж'), 'M · Zh', 'men · women', sp('f-cy', 'ЗАКРЫТО'), 'zakryto', 'closed']], None, 'signs'))
    b.append(note('False friends: <b>В</b> = v, <b>Н</b> = n, <b>Р</b> = r, <b>С</b> = s, <b>У</b> = u, <b>Х</b> = kh. '
                  'Italic and handwriting change shapes: <i class="f-cy">т</i> looks like m, <i class="f-cy">д</i> like g, <i class="f-cy">и</i> like u, <i class="f-cy">п</i> like n. '
                  'Serbian italic б г д п т differ again. Cyrillic dates from the First Bulgarian Empire (c. 900); about 250 million people use it. No native digits: 0–9.'))
    return Page('LG', 'LG-W1', 'SCRIPT: CYRILLIC', 'Six letters look Latin and lie. Learn those first.', ''.join(b),
                see=['T:RUSSIAN', 'T:UKRAINIAN'], jp='文字', opts={'script': True, 'index': 'Cyrillic;Russian alphabet;Serbian Cyrillic;Bulgarian alphabet'})

# ------------------------------------------------------------------ DEVANAGARI
DV_V = [('अ', 'क', 'a', 'ə'), ('आ', 'का', 'ā', 'aː'), ('इ', 'कि', 'i', 'ɪ'), ('ई', 'की', 'ī', 'iː'), ('उ', 'कु', 'u', 'ʊ'),
        ('ऊ', 'कू', 'ū', 'uː'), ('ऋ', 'कृ', 'ṛ', 'rɪ'), ('ए', 'के', 'e', 'eː'), ('ऐ', 'कै', 'ai', 'ɛː'), ('ओ', 'को', 'o', 'oː'),
        ('औ', 'कौ', 'au', 'ɔː'), ('अं', 'कं', 'ṃ', 'nasal'), ('अः', 'कः', 'ḥ', 'h'), ('अँ', 'कँ', '˜', 'nasal')]
DV_C = [('velar', [('क', 'k', 'k'), ('ख', 'kh', 'kʰ'), ('ग', 'g', 'ɡ'), ('घ', 'gh', 'ɡʱ'), ('ङ', 'ṅ', 'ŋ')]),
        ('palatal', [('च', 'c', 't͡ʃ'), ('छ', 'ch', 't͡ʃʰ'), ('ज', 'j', 'd͡ʒ'), ('झ', 'jh', 'd͡ʒʱ'), ('ञ', 'ñ', 'ɲ')]),
        ('retroflex', [('ट', 'ṭ', 'ʈ'), ('ठ', 'ṭh', 'ʈʰ'), ('ड', 'ḍ', 'ɖ'), ('ढ', 'ḍh', 'ɖʱ'), ('ण', 'ṇ', 'ɳ')]),
        ('dental', [('त', 't', 't̪'), ('थ', 'th', 't̪ʰ'), ('द', 'd', 'd̪'), ('ध', 'dh', 'd̪ʱ'), ('न', 'n', 'n')]),
        ('labial', [('प', 'p', 'p'), ('फ', 'ph', 'pʰ'), ('ब', 'b', 'b'), ('भ', 'bh', 'bʱ'), ('म', 'm', 'm')]),
        ('approx.', [('य', 'y', 'j'), ('र', 'r', 'r'), ('ल', 'l', 'l'), ('व', 'v', 'ʋ'), ('ह', 'h', 'ɦ')]),
        ('sibilant', [('श', 'ś', 'ʃ'), ('ष', 'ṣ', 'ʂ~ʃ'), ('स', 's', 's'), ('क्ष', 'kṣ', 'kʃ'), ('ज्ञ', 'jñ', 'ɡj')]),
        ('nukta', [('क़', 'q', 'q'), ('ख़', 'x', 'x'), ('ग़', 'ġ', 'ɣ'), ('ज़', 'z', 'z'), ('फ़', 'f', 'f')]),
        ('flap', [('ड़', 'ṛ', 'ɽ'), ('ढ़', 'ṛh', 'ɽʱ'), ('ॐ', 'om', ''), ('।', 'full stop', ''), ('्', 'virama', '')])]

def rowtable(rows, gc, cap_=''):
    h = [f'<table class="ws rl">' + (f'<caption>{cap_}</caption>' if cap_ else '') + '<tbody>']
    for lab, its in rows:
        h.append(f'<tr><th>{E(lab)}</th>' + ''.join(cell(sp(gc, g), r, s, gc) for g, r, s in its) + '</tr>')
    h.append('</tbody></table>')
    return ''.join(h)

def digits(ds, gc, cap_):
    return grid([(sp(gc, d), str(i), '') for i, d in enumerate(ds)], 10, gc, cap_, 'dg')

def devanagari():
    from build import Page
    v = [(sp('f-dv', a) + ' ' + sp('f-dv m2', m), r, s if s not in ('nasal',) else '') for a, m, r, s in DV_V]
    b = [grid(v, 7, 'f-dv', 'VOWELS · alone · as a sign (mātrā) on क ka')]
    b.append(rowtable(DV_C, 'f-dv', 'CONSONANTS · each carries an a /ə/ unless marked'))
    cj = [('क्ष', 'k+ṣ', ''), ('त्र', 't+r', ''), ('श्र', 'ś+r', ''), ('द्ध', 'd+dh', ''), ('स्त', 's+t', ''), ('न्द', 'n+d', ''),
          ('प्र', 'p+r', ''), ('र्म', 'r+m', ''), ('क्त', 'k+t', ''), ('द्व', 'd+v', ''), ('ह्म', 'h+m', ''), ('ट्ट', 'ṭ+ṭ', '')]
    b.append(grid([(sp('f-dv', g), r, s) for g, r, s in cj], 6, 'f-dv', 'CONJUNCTS · consonants with no vowel between fuse'))
    b.append(digits('०१२३४५६७८९', 'f-dv', 'DIGITS'))
    b.append(note('ि i is written <b>before</b> the consonant it follows in speech. '
                  'र r goes on top (र्म rma) or as a slash below (प्र pra). The top line joins a word. Hindi drops the final a: '
                  '<span class="f-dv">कमल</span> kamal. Used for Hindi, Marathi, Nepali, Sanskrit and 120+ languages.'))
    return Page('LG', 'LG-W2', 'SCRIPT: DEVANAGARI', 'An alphabet of syllables: every consonant comes with an a built in.', ''.join(b),
                see=['T:HINDI · URDU · HINDUSTANI', 'T:SANSKRIT'], jp='文字', opts={'script': True, 'index': 'Devanagari;Hindi script;Sanskrit script;conjuncts'})

# ------------------------------------------------------------------ PERSO-ARABIC
FA = [('ا', 'alef', 'ā·ʔ'), ('ب', 'be', 'b'), ('پ', 'pe', 'p'), ('ت', 'te', 't'), ('ث', 'se', 's'), ('ج', 'jim', 'd͡ʒ'), ('چ', 'che', 't͡ʃ'),
      ('ح', 'he', 'h'), ('خ', 'khe', 'x'), ('د', 'dāl', 'd'), ('ذ', 'zāl', 'z'), ('ر', 're', 'ɾ'), ('ز', 'ze', 'z'), ('ژ', 'zhe', 'ʒ'),
      ('س', 'sin', 's'), ('ش', 'shin', 'ʃ'), ('ص', 'sād', 's'), ('ض', 'zād', 'z'), ('ط', 'tā', 't'), ('ظ', 'zā', 'z'), ('ع', 'eyn', 'ʔ'),
      ('غ', 'gheyn', 'ɣ~ɢ'), ('ف', 'fe', 'f'), ('ق', 'qāf', 'ɢ~ɣ'), ('ک', 'kāf', 'k'), ('گ', 'gāf', 'ɡ'), ('ل', 'lām', 'l'), ('م', 'mim', 'm'),
      ('ن', 'nun', 'n'), ('و', 'vāv', 'v·u·o'), ('ه', 'he', 'h·e'), ('ی', 'ye', 'j·i')]
UR = [('ٹ', 'ṭe', 'ʈ'), ('ڈ', 'ḍāl', 'ɖ'), ('ڑ', 'ṛe', 'ɽ'), ('ں', 'nūn ghunna', 'nasal'), ('ھ', 'do-chashmī he', 'ʰ'),
      ('ہ', 'choṭī he', 'h'), ('ی', 'choṭī ye', 'iː'), ('ے', 'baṛī ye', 'eː')]

def persoarabic():
    from build import Page
    fa = [(sp('f-ar' + (' rd' if g in 'پچژگ' else ''), g), r, s) for g, r, s in FA]
    b = [grid(fa, 7, 'f-ar', 'PERSIAN · 32 letters, read right to left (table runs left to right) · <b class="r">red</b> = not in Arabic', 'ar')]
    ur = [(sp('f-ar', g), r, s if s != 'nasal' else 'ã') for g, r, s in UR]
    b.append(grid(ur, 4, 'f-ar', 'URDU ADDS · retroflex, nasal and aspirate letters', 'ar'))
    b.append(kv([[sp('f-ar', 'بھ'), 'bh', sp('f-ar', 'پھ'), 'ph', sp('f-ar', 'تھ'), 'th', sp('f-ar', 'ٹھ'), 'ṭh'],
                 [sp('f-ar', 'جھ'), 'jh', sp('f-ar', 'چھ'), 'ch', sp('f-ar', 'کھ'), 'kh', sp('f-ar', 'گھ'), 'gh']], None, 'asp'))
    b.append(cap('FOUR SHAPES · each letter joins its neighbours'))
    b.append(kv([['alone', 'start', 'middle', 'end'],
                 [sp('f-ar', 'ب'), sp('f-ar', 'بـ'), sp('f-ar', 'ـبـ'), sp('f-ar', 'ـب')],
                 [sp('f-ar', 'ه'), sp('f-ar', 'هـ'), sp('f-ar', 'ـهـ'), sp('f-ar', 'ـه')]], None, 'shp'))
    b.append(cap('DIGITS · written left to right even inside right-to-left text'))
    b.append(kv([['Arabic', '<span class="f-ar">٠‎ ١‎ ٢‎ ٣‎ ٤‎ ٥‎ ٦‎ ٧‎ ٨‎ ٩</span>'], ['Persian', '<span class="f-ar">۰‎ ۱‎ ۲‎ ۳‎ ۴‎ ۵‎ ۶‎ ۷‎ ۸‎ ۹</span>'], ['', '0 1 2 3 4 5 6 7 8 9']], None, 'dgt'))
    b.append(note('Persian keeps Arabic spelling but merges the sounds: <b>4 letters say z</b> (ذ ز ض ظ), 3 say s (ث س ص), 2 say t (ت ط), 2 say h (ح ه); '
                  'غ and ق sound alike. Seven letters never join to the next one: ا د ذ ر ز ژ و; short vowels go unwritten. '
                  'Urdu prints in sloping Nastaliq (this font is upright Naskh) and draws 4, 6, 7 differently. '
                  'Pashto, Sindhi, Sorani and Uyghur extend it further.'))
    return Page('LG', 'LG-W3', 'SCRIPT: PERSO-ARABIC', 'Arabic letters, plus four for Persian and eight more for Urdu.', ''.join(b),
                see=['T:ARABIC (MODERN STANDARD)', 'T:FARSI (PERSIAN)'], jp='文字', opts={'script': True, 'index': 'Persian alphabet;Urdu alphabet;Perso-Arabic;Persian digits;Nastaliq'})

# ------------------------------------------------------------------ BENGALI
BN_V = [('অ', 'ক', 'ô', 'ɔ'), ('আ', 'কা', 'a', 'a'), ('ই', 'কি', 'i', 'i'), ('ঈ', 'কী', 'ī', 'i'), ('উ', 'কু', 'u', 'u'), ('ঊ', 'কূ', 'ū', 'u'),
        ('ঋ', 'কৃ', 'ri', 'ri'), ('এ', 'কে', 'e', 'e~æ'), ('ঐ', 'কৈ', 'oi', 'oi̯'), ('ও', 'কো', 'o', 'o'), ('ঔ', 'কৌ', 'ou', 'ou̯'), ('ং', 'কং', 'ṅ', 'ŋ'),
        ('ঃ', 'কঃ', 'ḥ', 'h'), ('ঁ', 'কঁ', '˜', '')]
BN_C = [('velar', [('ক', 'k', 'k'), ('খ', 'kh', 'kʰ'), ('গ', 'g', 'ɡ'), ('ঘ', 'gh', 'ɡʱ'), ('ঙ', 'ṅ', 'ŋ')]),
        ('palatal', [('চ', 'c', 't͡ʃ'), ('ছ', 'ch', 't͡ʃʰ'), ('জ', 'j', 'd͡ʒ'), ('ঝ', 'jh', 'd͡ʒʱ'), ('ঞ', 'ñ', 'n')]),
        ('retroflex', [('ট', 'ṭ', 'ʈ'), ('ঠ', 'ṭh', 'ʈʰ'), ('ড', 'ḍ', 'ɖ'), ('ঢ', 'ḍh', 'ɖʱ'), ('ণ', 'ṇ', 'n')]),
        ('dental', [('ত', 't', 't̪'), ('থ', 'th', 't̪ʰ'), ('দ', 'd', 'd̪'), ('ধ', 'dh', 'd̪ʱ'), ('ন', 'n', 'n')]),
        ('labial', [('প', 'p', 'p'), ('ফ', 'ph', 'pʰ~f'), ('ব', 'b', 'b'), ('ভ', 'bh', 'bʱ~v'), ('ম', 'm', 'm')]),
        ('other', [('য', 'y', 'd͡ʒ'), ('র', 'r', 'r'), ('ল', 'l', 'l'), ('হ', 'h', 'ɦ'), ('য়', 'ẏ', 'e̯')]),
        ('sibilant', [('শ', 'ś', 'ʃ'), ('ষ', 'ṣ', 'ʃ'), ('স', 's', 'ʃ~s'), ('ড়', 'ṛ', 'ɽ'), ('ঢ়', 'ṛh', 'ɽ')]),
        ('special', [('ৎ', 'final t', 't̪'), ('ৰ', 'As. r', 'ɹ'), ('ৱ', 'As. w', 'w'), ('্', 'hasanta', ''), ('।', 'full stop', '')])]

def bengali():
    from build import Page
    v = [(sp('f-bn', a) + ' ' + sp('f-bn m2', m), r, s) for a, m, r, s in BN_V]
    b = [grid(v, 7, 'f-bn', 'VOWELS · alone · as a sign on ক kô')]
    b.append(rowtable(BN_C, 'f-bn', 'CONSONANTS · inherent vowel ô /ɔ/'))
    cj = [('ক্ষ', 'kh(ṣ)', ''), ('জ্ঞ', 'gg(ñ)', ''), ('ন্ত', 'nt', ''), ('ক্ত', 'kt', ''), ('স্ত', 'st', ''), ('ঙ্গ', 'ṅg', ''),
          ('প্র', 'pr', ''), ('র্ম', 'rm', ''), ('ব্য', 'by(a)', ''), ('ক্র', 'kr', ''), ('ত্র', 'tr', ''), ('ন্দ', 'nd', '')]
    b.append(grid([(sp('f-bn', g), r, s) for g, r, s in cj], 6, 'f-bn', 'CONJUNCTS'))
    b.append(digits('০১২৩৪৫৬৭৮৯', 'f-bn', 'DIGITS'))
    b.append(note('Same plan as Devanagari, different shapes. ি i, ে e, ৈ oi are written <b>before</b> the consonant; ো o and ৌ ou wrap around it '
                  '(কো = ে + ক + া). শ ষ স all usually say sh. Used for Bengali, Assamese (with ৰ ৱ) and Bishnupriya; Sylheti and Manipuri use it too.'))
    return Page('LG', 'LG-W4', 'SCRIPT: BENGALI–ASSAMESE', 'Hanging from a line like Devanagari, but rounder, and the vowels say o.', ''.join(b),
                see=['T:BENGALI', 'LG-W2'], jp='文字', opts={'script': True, 'index': 'Bengali script;Assamese script;Bangla alphabet'})

# ------------------------------------------------------------------ TAMIL
TA_V = [('அ', 'a', 'a'), ('ஆ', 'ā', 'aː'), ('இ', 'i', 'i'), ('ஈ', 'ī', 'iː'), ('உ', 'u', 'u'), ('ஊ', 'ū', 'uː'),
        ('எ', 'e', 'e'), ('ஏ', 'ē', 'eː'), ('ஐ', 'ai', 'ai̯'), ('ஒ', 'o', 'o'), ('ஓ', 'ō', 'oː'), ('ஔ', 'au', 'au̯')]
TA_C = [('க', 'k', 'k~ɡ~x'), ('ங', 'ṅ', 'ŋ'), ('ச', 'c', 't͡ʃ~s'), ('ஞ', 'ñ', 'ɲ'), ('ட', 'ṭ', 'ʈ~ɖ'), ('ண', 'ṇ', 'ɳ'),
        ('த', 't', 't̪~d̪'), ('ந', 'n', 'n̪'), ('ப', 'p', 'p~b'), ('ம', 'm', 'm'), ('ய', 'y', 'j'), ('ர', 'r', 'ɾ'),
        ('ல', 'l', 'l'), ('வ', 'v', 'ʋ'), ('ழ', 'ḻ', 'ɻ'), ('ள', 'ḷ', 'ɭ'), ('ற', 'ṟ', 'r'), ('ன', 'ṉ', 'n')]
TA_G = [('ஜ', 'j', 'd͡ʒ'), ('ஷ', 'ṣ', 'ʂ'), ('ஸ', 's', 's'), ('ஹ', 'h', 'h'), ('க்ஷ', 'kṣ', 'kʂ'), ('ஶ', 'ś', 'ʃ')]
TA_M = [('க', 'ka'), ('கா', 'kā'), ('கி', 'ki'), ('கீ', 'kī'), ('கு', 'ku'), ('கூ', 'kū'), ('கெ', 'ke'), ('கே', 'kē'), ('கை', 'kai'),
        ('கொ', 'ko'), ('கோ', 'kō'), ('கௌ', 'kau'), ('க்', 'k (pulli)')]

def tamil():
    from build import Page
    b = [grid([(sp('f-ta', g), r, s) for g, r, s in TA_V], 6, 'f-ta', 'VOWELS (uyir, "life") · 12')]
    b.append(grid([(sp('f-ta', g), r, s) for g, r, s in TA_C], 6, 'f-ta', 'CONSONANTS (mei, "body") · 18 · shown with inherent a'))
    b.append(grid([(sp('f-ta', g), r, '') for g, r in TA_M], 7, 'f-ta', 'VOWEL SIGNS on க · the dot (pulli) kills the vowel'))
    b.append(grid([(sp('f-ta', g), r, s) for g, r, s in TA_G], 6, 'f-ta', 'GRANTHA · extra letters for Sanskrit and English words'))
    b.append(cap('WORDS TO RECOGNISE'))
    b.append(kv([[sp('f-ta', 'வணக்கம்'), 'vaṇakkam', 'hello', sp('f-ta', 'நன்றி'), 'naṉṟi', 'thanks'],
                 [sp('f-ta', 'உதவி'), 'utavi', 'help', sp('f-ta', 'தண்ணீர்'), 'taṇṇīr', 'water']], None, 'signs nw'))
    tn = [('௦', '0'), ('௧', '1'), ('௨', '2'), ('௩', '3'), ('௪', '4'), ('௫', '5'), ('௬', '6'), ('௭', '7'), ('௮', '8'), ('௯', '9'), ('௰', '10'), ('௱', '100'), ('௲', '1000')]
    b.append(grid([(sp('f-ta', g), r, '') for g, r in tn], 7, 'f-ta', 'NUMERALS · traditional, now rare; 0–9 is normal', 'dg'))
    b.append(note('12 vowels + 18 consonants + 216 combinations + ஃ (āytam) = the 247 letters of the school chart. '
                  'There are no separate letters for g, j, ḍ, d, b: க ச ட த ப are voiced between vowels and after a nasal (அங்கே aṅgē). '
                  'ழ ḻ is the r-like sound in தமிழ் Tamiḻ. கு/கூ shapes differ for each consonant: learn them by sight.'))
    return Page('LG', 'LG-W5', 'SCRIPT: TAMIL', 'No letters for g, j, d or b: Tamil voices its stops by position.', ''.join(b),
                jp='文字', opts={'script': True, 'index': 'Tamil script;Tamil alphabet;Tamil numerals'})

# ------------------------------------------------------------------ GE'EZ
ET_ROWS = [(0x1200, 'h'), (0x1208, 'l'), (0x1210, 'ḥ'), (0x1218, 'm'), (0x1220, 'ś'), (0x1228, 'r'), (0x1230, 's'), (0x1238, 'š', 1),
           (0x1240, 'q’'), (0x1260, 'b'), (0x1268, 'v', 1), (0x1270, 't'), (0x1278, 'č', 1), (0x1280, 'ḫ'), (0x1290, 'n'), (0x1298, 'ñ', 1),
           (0x12A0, 'ʔ'), (0x12A8, 'k'), (0x12B8, 'x', 1), (0x12C8, 'w'), (0x12D0, 'ʕ'), (0x12D8, 'z'), (0x12E0, 'ž', 1), (0x12E8, 'y'),
           (0x12F0, 'd'), (0x1300, 'ǧ', 1), (0x1308, 'g'), (0x1320, 'ṭ’'), (0x1328, 'č’', 1), (0x1330, 'p’'), (0x1338, 'ṣ’'), (0x1340, 'ḍ’'),
           (0x1348, 'f'), (0x1350, 'p')]

def geez():
    from build import Page
    h = ['<table class="ws et"><caption>THE FIDEL · consonant × 7 vowel orders · <b class="r">red</b> = added for Amharic</caption><thead><tr><th></th>']
    for v in ('ä', 'u', 'i', 'a', 'e', 'ə/–', 'o'): h.append(f'<th>{v}</th>')
    h.append('</tr></thead><tbody>')
    for row in ET_ROWS:
        base, tr = row[0], row[1]; am = len(row) > 2
        tds = ''.join(f'<td class="f-et">{chr(base + k)}</td>' for k in range(7))
        h.append(f'<tr><th class="{"r" if am else ""}">{E(tr)}</th>{tds}</tr>')
    h.append('</tbody></table>')
    b = [''.join(h)]
    nums = [('፩', '1'), ('፪', '2'), ('፫', '3'), ('፬', '4'), ('፭', '5'), ('፮', '6'), ('፯', '7'), ('፰', '8'), ('፱', '9'), ('፲', '10'),
            ('፳', '20'), ('፴', '30'), ('፻', '100'), ('፼', '10 000')]
    b.append(grid([(sp('f-et', g), r, '') for g, r in nums], 7, 'f-et', 'NUMERALS · no zero; ፲፪ = 12, ፻፳ = 120', 'dg'))
    b.append(note('Each column adds a stroke or loop for the vowel. In Amharic ሀ ሐ ኀ all say h, ሰ ሠ s, አ ዐ ʔ (glottal), ጸ ፀ ts’: '
                  'old Ge’ez sounds merged, spelling kept. ’ = ejective (popped) consonant. Words split by ፡, sentences end ።. '
                  'Used for Amharic, Tigrinya and Ge’ez (liturgy).'))
    return Page('LG', 'LG-W6', 'SCRIPT: GE’EZ (ETHIOPIC)', 'Read down for the consonant, across for the vowel: 34 consonants × 7 vowels.', ''.join(b),
                jp='文字', opts={'script': True, 'index': 'Ge’ez script;Ethiopic;Amharic alphabet;fidel;Tigrinya'})

# ------------------------------------------------------------------ ARMENIAN + GEORGIAN
HY = [('Ա ա', 'a', 'ɑ'), ('Բ բ', 'b', 'b'), ('Գ գ', 'g', 'ɡ'), ('Դ դ', 'd', 'd'), ('Ե ե', 'e', 'jɛ~ɛ'), ('Զ զ', 'z', 'z'), ('Է է', 'ē', 'ɛ'),
      ('Ը ը', 'ə', 'ə'), ('Թ թ', 'tʿ', 'tʰ'), ('Ժ ժ', 'ž', 'ʒ'), ('Ի ի', 'i', 'i'), ('Լ լ', 'l', 'l'), ('Խ խ', 'x', 'χ'), ('Ծ ծ', 'c', 't͡s'),
      ('Կ կ', 'k', 'k'), ('Հ հ', 'h', 'h'), ('Ձ ձ', 'j', 'd͡z'), ('Ղ ղ', 'ł', 'ʁ'), ('Ճ ճ', 'č', 't͡ʃ'), ('Մ մ', 'm', 'm'), ('Յ յ', 'y', 'j'),
      ('Ն ն', 'n', 'n'), ('Շ շ', 'š', 'ʃ'), ('Ո ո', 'o', 'vɔ~ɔ'), ('Չ չ', 'čʿ', 't͡ʃʰ'), ('Պ պ', 'p', 'p'), ('Ջ ջ', 'ǰ', 'd͡ʒ'), ('Ռ ռ', 'ṙ', 'r'),
      ('Ս ս', 's', 's'), ('Վ վ', 'v', 'v'), ('Տ տ', 't', 't'), ('Ր ր', 'r', 'ɾ'), ('Ց ց', 'cʿ', 't͡sʰ'), ('Ւ ւ', 'w', 'v'), ('Փ փ', 'pʿ', 'pʰ'),
      ('Ք ք', 'kʿ', 'kʰ'), ('Օ օ', 'ō', 'ɔ'), ('Ֆ ֆ', 'f', 'f'), ('ու', 'u', 'u'), ('և', 'ev', 'jɛv')]
KA = [('ა', 'a', 'ɑ'), ('ბ', 'b', 'b'), ('გ', 'g', 'ɡ'), ('დ', 'd', 'd'), ('ე', 'e', 'ɛ'), ('ვ', 'v', 'v'), ('ზ', 'z', 'z'), ('თ', 't', 'tʰ'),
      ('ი', 'i', 'i'), ('კ', 'k’', 'kʼ'), ('ლ', 'l', 'l'), ('მ', 'm', 'm'), ('ნ', 'n', 'n'), ('ო', 'o', 'ɔ'), ('პ', 'p’', 'pʼ'), ('ჟ', 'zh', 'ʒ'),
      ('რ', 'r', 'r'), ('ს', 's', 's'), ('ტ', 't’', 'tʼ'), ('უ', 'u', 'u'), ('ფ', 'p', 'pʰ'), ('ქ', 'k', 'kʰ'), ('ღ', 'gh', 'ɣ'), ('ყ', 'q’', 'qʼ'),
      ('შ', 'sh', 'ʃ'), ('ჩ', 'ch', 't͡ʃʰ'), ('ც', 'ts', 't͡sʰ'), ('ძ', 'dz', 'd͡z'), ('წ', 'ts’', 't͡sʼ'), ('ჭ', 'ch’', 't͡ʃʼ'), ('ხ', 'kh', 'x'),
      ('ჯ', 'j', 'd͡ʒ'), ('ჰ', 'h', 'h')]

def caucasus():
    from build import Page
    b = [grid([(sp('f-hy', g), r, s) for g, r, s in HY], 8, 'f-hy', 'ARMENIAN · Hayeren, 38 letters + ու, և · Eastern sounds')]
    b.append(note('Mesrop Mashtots, AD 405. Western Armenian swaps voiced and voiceless: Բ = p, Պ = b, Գ = k, Կ = g, Դ = t, Տ = d. '
                  'Letters were numerals: Ա–Թ 1–9, Ժ–Ղ 10–90, Ճ–Ջ 100–900, Ռ–Ք 1000–9000. Question mark ՞ sits on the stressed vowel.'))
    b.append(cap('WORDS TO RECOGNISE'))
    b.append(kv([['hello', sp('f-hy', 'Բարև'), 'barev', sp('f-ka', 'გამარჯობა'), 'gamarjoba'],
                 ['hospital', sp('f-hy', 'Հիվանդանոց'), 'hivandanots', sp('f-ka', 'საავადმყოფო'), 'saavadmq’opo'],
                 ['pharmacy', sp('f-hy', 'Դեղատուն'), 'deghatun', sp('f-ka', 'აფთიაქი'), 'aptiaki']], ['', 'Armenian', '', 'Georgian', ''], 'wd'))
    b.append(grid([(sp('f-ka', g), r, s) for g, r, s in KA], 9, 'f-ka', 'GEORGIAN · Mkhedruli, 33 letters, no upper/lower case'))
    b.append(note('’ = ejective (popped) consonant: კ k’ vs ქ k, ტ t’ vs თ t, პ p’ vs ფ p. Every letter is said; no silent letters, stress light. '
                  'Clusters are legal: გვფრცქვნი gvprtskvni "you peel us". Capitals (Mtavruli) are used only for all-caps headings. '
                  'Neither script has its own digits today: 0–9.'))
    return Page('LG', 'LG-W7', 'SCRIPTS: ARMENIAN · GEORGIAN', 'Two alphabets of the Caucasus, each invented once and used by one nation.', ''.join(b),
                jp='文字', opts={'script': True, 'index': 'Armenian alphabet;Georgian alphabet;Mkhedruli'})

# ------------------------------------------------------------------ IPA
IPA_COLS = ['BL', 'LD', 'DN', 'AL', 'PA', 'RF', 'PL', 'VL', 'UV', 'PH', 'GL']
IPA_ROWS = [('plosive', ['p b', '', '', 't d', '', 'ʈ ɖ', 'c ɟ', 'k ɡ', 'q ɢ', '', 'ʔ']),
            ('nasal', ['m', 'ɱ', '', 'n', '', 'ɳ', 'ɲ', 'ŋ', 'ɴ', '', '']),
            ('trill', ['ʙ', '', '', 'r', '', '', '', '', 'ʀ', '', '']),
            ('tap/flap', ['', 'ⱱ', '', 'ɾ', '', 'ɽ', '', '', '', '', '']),
            ('fricative', ['ɸ β', 'f v', 'θ ð', 's z', 'ʃ ʒ', 'ʂ ʐ', 'ç ʝ', 'x ɣ', 'χ ʁ', 'ħ ʕ', 'h ɦ']),
            ('lat. fric.', ['', '', '', 'ɬ ɮ', '', '', '', '', '', '', '']),
            ('approx.', ['', 'ʋ', '', 'ɹ', '', 'ɻ', 'j', 'ɰ', '', '', '']),
            ('lat. appr.', ['', '', '', 'l', '', 'ɭ', 'ʎ', 'ʟ', '', '', ''])]
IPA_V = [('close', 'i y', 'ɨ ʉ', 'ɯ u'), ('near-close', 'ɪ ʏ', '', 'ʊ'), ('close-mid', 'e ø', 'ɘ ɵ', 'ɤ o'), ('mid', '', 'ə', ''),
         ('open-mid', 'ɛ œ', 'ɜ ɞ', 'ʌ ɔ'), ('near-open', 'æ', 'ɐ', ''), ('open', 'a ɶ', '', 'ɑ ɒ')]
IPA_EX = [('ʃ', 'ship'), ('ʒ', 'vision'), ('θ', 'thin'), ('ð', 'this'), ('ŋ', 'sing'), ('t͡ʃ', 'church'), ('d͡ʒ', 'judge'), ('j', 'yes'),
          ('x', 'loch (Sc.)'), ('ʔ', 'uh-oh'), ('ɾ', 'butter (US)'), ('ɹ', 'red'), ('æ', 'cat'), ('ɑ', 'father'), ('ʌ', 'cup (US)'), ('ə', 'about'),
          ('ɪ', 'bit'), ('ʊ', 'foot'), ('ɔ', 'thought (UK)'), ('ɛ', 'bed'), ('y', 'French tu'), ('ø', 'German schön'), ('ɲ', 'Spanish ñ'), ('ʎ', 'Italian gli')]

def ipa():
    from build import Page
    h = ['<table class="ipa c"><caption>PULMONIC CONSONANTS · voiceless left, voiced right</caption><colgroup><col style="width:12mm">' + '<col>' * 11 + '</colgroup><thead><tr><th></th>']
    h += [f'<th>{c}</th>' for c in IPA_COLS]
    h.append('</tr></thead><tbody>')
    for lab, cs in IPA_ROWS:
        h.append(f'<tr><th>{lab}</th>' + ''.join(f'<td class="{"" if c else "e"}">{E(c)}</td>' for c in cs) + '</tr>')
    h.append('</tbody></table>')
    b = [''.join(h)]
    b.append(note('BL bilabial · LD labiodental · DN dental · AL alveolar · PA postalveolar · RF retroflex · PL palatal · VL velar · UV uvular · PH pharyngeal · GL glottal.'))
    v = ['<table class="ipa v"><caption>VOWELS · unrounded left, rounded right</caption><thead><tr><th></th><th>front</th><th>central</th><th>back</th></tr></thead><tbody>']
    v += [f'<tr><th>{a}</th><td>{E(f)}</td><td>{E(c)}</td><td>{E(k)}</td></tr>' for a, f, c, k in IPA_V]
    v.append('</tbody></table>')
    b.append(''.join(v))
    rows = []
    for i in range(0, len(IPA_EX), 4):
        rows.append(''.join(f'<td class="s">{E(s)}</td><td>{E(w)}</td>' for s, w in IPA_EX[i:i + 4]))
    b.append('<table class="ipa ex"><caption>SAY IT LIKE</caption><tbody>' + ''.join(f'<tr>{r}</tr>' for r in rows) + '</tbody></table>')
    dia = [('ʰ', 'aspirated pʰ'), ('ʼ', 'ejective kʼ'), ('ː', 'long aː'), ('ˈ', 'stress before'), ('ʲ', 'palatalised tʲ'), ('ʷ', 'rounded kʷ'),
           ('̃', 'nasal ã'), ('̪', 'dental t̪'), ('̥', 'voiceless n̥'), ('͡', 'tie t͡s'), ('ɓ', 'implosive'), ('ǀ ǃ ǁ', 'clicks')]
    rows = []
    for i in range(0, len(dia), 4):
        rows.append(''.join(f'<td class="s">{"◌" + s if s in "̪̥̃" else E(s)}</td><td>{E(w)}</td>' for s, w in dia[i:i + 4]))
    b.append('<table class="ipa ex"><caption>MARKS &amp; OTHERS</caption><tbody>' + ''.join(f'<tr>{r}</tr>' for r in rows) + '</tbody></table>')
    b.append(note('Slashes /…/ give the sound a speaker intends; brackets […] the exact sound made. Every sound column in this book uses these symbols. '
                  'Source: IPA chart 2020, International Phonetic Association (CC BY-SA 3.0); English examples are General American or UK as marked.'))
    return Page('LG', 'LG-W8', 'IPA: SOUNDS FOR EVERY LANGUAGE', 'One symbol, one sound, in any language. The key to every /slashed/ column.', ''.join(b),
                jp='音声', opts={'script': True, 'index': 'IPA;phonetic alphabet;pronunciation symbols'})

# ------------------------------------------------------------------ BRAILLE · RUNES · OGHAM
def brl(dots):
    v = 0
    for d in dots: v |= 1 << (int(d) - 1)
    return chr(0x2800 + v)

BR = [('a', '1'), ('b', '12'), ('c', '14'), ('d', '145'), ('e', '15'), ('f', '124'), ('g', '1245'), ('h', '125'), ('i', '24'), ('j', '245'),
      ('k', '13'), ('l', '123'), ('m', '134'), ('n', '1345'), ('o', '135'), ('p', '1234'), ('q', '12345'), ('r', '1235'), ('s', '234'), ('t', '2345'),
      ('u', '136'), ('v', '1236'), ('x', '1346'), ('y', '13456'), ('z', '1356'), ('w', '2456')]
BR_X = [('#', '3456'), ('Cap', '6'), ('.', '256'), (',', '2'), ('and', '12346'), ('for', '123456'), ('of', '12356'),
        ('the', '2346'), ('with', '23456'), ('?', '236')]
FU = [('ᚠ', 'f', 'fehu wealth'), ('ᚢ', 'u', 'ūruz aurochs'), ('ᚦ', 'þ', 'þurisaz giant'), ('ᚨ', 'a', 'ansuz god'), ('ᚱ', 'r', 'raidō ride'),
      ('ᚲ', 'k', 'kaunan sore'), ('ᚷ', 'g', 'gebō gift'), ('ᚹ', 'w', 'wunjō joy'), ('ᚺ', 'h', 'hagalaz hail'), ('ᚾ', 'n', 'naudiz need'),
      ('ᛁ', 'i', 'īsaz ice'), ('ᛃ', 'j', 'jēra year'), ('ᛇ', 'ï', 'eihwaz yew'), ('ᛈ', 'p', 'perþ ?'), ('ᛉ', 'z', 'algiz elk'), ('ᛊ', 's', 'sōwilō sun'),
      ('ᛏ', 't', 'tīwaz Tyr'), ('ᛒ', 'b', 'berkanan birch'), ('ᛖ', 'e', 'ehwaz horse'), ('ᛗ', 'm', 'mannaz man'), ('ᛚ', 'l', 'laguz water'),
      ('ᛜ', 'ŋ', 'ingwaz Ing'), ('ᛞ', 'd', 'dagaz day'), ('ᛟ', 'o', 'ōþila estate')]
OG = [('ᚁ', 'b', 'beith'), ('ᚂ', 'l', 'luis'), ('ᚃ', 'f/v', 'fearn'), ('ᚄ', 's', 'sail'), ('ᚅ', 'n', 'nion'),
      ('ᚆ', 'h', 'úath'), ('ᚇ', 'd', 'dair'), ('ᚈ', 't', 'tinne'), ('ᚉ', 'c', 'coll'), ('ᚊ', 'q', 'ceirt'),
      ('ᚋ', 'm', 'muin'), ('ᚌ', 'g', 'gort'), ('ᚍ', 'ng', 'gétal'), ('ᚎ', 'z/st', 'straif'), ('ᚏ', 'r', 'ruis'),
      ('ᚐ', 'a', 'ailm'), ('ᚑ', 'o', 'onn'), ('ᚒ', 'u', 'úr'), ('ᚓ', 'e', 'edad'), ('ᚔ', 'i', 'idad')]

def braille_runes():
    from build import Page
    b = [grid([(sp('f-brl', brl(d)), l, '') for l, d in BR], 10, 'f-brl', 'BRAILLE · 6-dot cell: dots 1 2 3 down the left, 4 5 6 down the right', 'brl')]
    b.append(grid([(sp('f-brl', brl(d)), l, '') for l, d in BR_X], 10, 'f-brl', 'SIGNS &amp; WORDS (Unified English Braille) · # number · Cap capital', 'brl'))
    b.append(note('a–j use only the top four dots; k–t add dot 3; u v x y z add dots 3 and 6; w came late (French had none). '
                  'Numbers: number sign then a–j = 1–0 (⠼⠁⠃ = 12). Dots ≈ 2.5 mm apart, cells ≈ 6 mm. EU medicine boxes carry the product name in braille.'))
    b.append(grid([(sp('f-run', g), r, '') for g, r, s in FU], 8, 'f-run', 'RUNES · Elder Futhark, 24 runes in 3 families of 8 · names reconstructed †', 'run'))
    b.append(grid([(sp('f-og', g), r, '') for g, r, s in OG], 10, 'f-og', 'OGHAM · Primitive Irish, 20 letters in 4 groups (aicmí) of 5', 'og'))
    b.append(note('Rune names (reconstructed): fehu wealth, ūruz aurochs, þurisaz giant, ansuz god, raidō ride, kaunan sore, gebō gift, wunjō joy · hagalaz hail, naudiz need, īsaz ice, jēra year, eihwaz yew, perþ ?, algiz elk, sōwilō sun · tīwaz Tyr, berkanan birch, ehwaz horse, mannaz man, laguz water, ingwaz Ing, dagaz day, ōþila estate. '
                  'Futhark is named for its first six runes (c. AD 150–800); the Viking Age Younger Futhark cut it to 16. '
                  'Ogham letter names: beith, luis, fearn, sail, nion · úath, dair, tinne, coll, ceirt · muin, gort, gétal, straif, ruis · ailm, onn, úr, edad, idad. It (AD 300s–600s) was cut as notches along the edge of a standing stone and read upwards; '
                  'printed sideways it runs ᚛ … ᚜. Both survive mostly on stones: names, owners, boundaries.'))
    return Page('LG', 'LG-W9', 'BRAILLE · RUNES · OGHAM', 'Touch, carve, notch: three writing systems with no pen in them.', ''.join(b),
                jp='点字', opts={'script': True, 'index': 'braille;runes;Futhark;Ogham'})

def pages():
    return [cyrillic(), devanagari(), persoarabic(), bengali(), tamil(), geez(), caucasus(), ipa(), braille_runes()]
