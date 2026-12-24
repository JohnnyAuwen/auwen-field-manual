"""v09.1: extra lookup words — directions, days, hospital, allergy, diet. † = unverified form."""
MK = ['left', 'right', 'straight', 'today', 'tomorrow', 'hospital', 'allergy', 'vegetarian']
MEN = {'left': 'left', 'right': 'right', 'straight': 'straight on', 'today': 'today', 'tomorrow': 'tomorrow',
       'hospital': 'hospital', 'allergy': 'allergy', 'vegetarian': 'vegetarian'}
_L = lambda s: dict(zip(MK, [x.strip() for x in s.split('|')]))
LATIN = {
 'SPANISH': _L('izquierda|derecha|todo recto|hoy|mañana|hospital|alergia|vegetariano/a'),
 'PORTUGUESE (BRAZIL)': _L('esquerda|direita|em frente|hoje|amanhã|hospital|alergia|vegetariano/a'),
 'ITALIAN': _L('sinistra|destra|dritto|oggi|domani|ospedale|allergia|vegetariano/a'),
 'FRENCH': _L('à gauche|à droite|tout droit|aujourd\'hui|demain|hôpital|allergie|végétarien(ne)'),
 'ROMANIAN': _L('stânga|dreapta|drept înainte|astăzi|mâine|spital|alergie|vegetarian(ă)'),
 'LATIN': _L('sinistrā|dextrā|rēctā|hodiē|crās|valētūdinārium|— †|— †'),
 'GERMAN': _L('links|rechts|geradeaus|heute|morgen|Krankenhaus|Allergie|vegetarisch'),
 'DUTCH': _L('links|rechts|rechtdoor|vandaag|morgen|ziekenhuis|allergie|vegetarisch'),
 'SWEDISH': _L('vänster|höger|rakt fram|i dag|i morgon|sjukhus|allergi|vegetarian'),
 'NORWEGIAN (BOKMÅL)': _L('venstre|høyre|rett fram|i dag|i morgen|sykehus|allergi|vegetarianer'),
 'FINNISH': _L('vasemmalle|oikealle|suoraan|tänään|huomenna|sairaala|allergia|kasvissyöjä'),
 'HUNGARIAN': _L('balra|jobbra|egyenesen|ma|holnap|kórház|allergia|vegetáriánus'),
 'POLISH': _L('w lewo|w prawo|prosto|dziś|jutro|szpital|alergia|wegetarianin/-nka'),
 'CZECH': _L('doleva|doprava|rovně|dnes|zítra|nemocnice|alergie|vegetarián(ka)'),
 'TURKISH': _L('sola|sağa|düz|bugün|yarın|hastane|alerji|vejetaryen'),
 'INDONESIAN': _L('kiri|kanan|lurus|hari ini|besok|rumah sakit|alergi|vegetarian'),
 'TAGALOG': _L('kaliwa|kanan|diretso|ngayon|bukas|ospital|alerhiya †|vegetarian †'),
 'VIETNAMESE': _L('trái|phải|đi thẳng|hôm nay|ngày mai|bệnh viện|dị ứng|ăn chay'),
 'SWAHILI': _L('kushoto|kulia|moja kwa moja|leo|kesho|hospitali|mzio|sili nyama ("I eat no meat")'),
 'SHONA': _L('kuruboshwe †|kurudyi †|— †|nhasi|mangwana|chipatara|— †|— †'),
 'MĀORI': _L('mauī|matau|— †|i tēnei rā|āpōpō|hōhipera|— †|— †'),
 'SAMOAN': _L('agavale|taumatau|— †|i le asō|taeao|falemaʻi|— †|— †'),
 'TONGAN': _L('toʻohema †|toʻomataʻu †|— †|ʻi he ʻaho ni †|ʻapongipongi|falemahaki|— †|— †'),
 'HAWAIIAN': _L('hema|ʻākau|— †|i kēia lā|ʻapōpō|haukapila|— †|— †'),
 'NAVAJO': _L('nishtłʼajígo †|nishnáájígo †|— †|dííjį́ †|yiską́ago †|azeeʼáłʼį́į́ †|— †|— †'),
 "CENTRAL ALASKAN YUP'IK": _L('— †|— †|— †|— †|— †|— †|— †|— †'),
}
_N = lambda s: dict(zip(MK, [tuple(y.strip() for y in x.split('~')) for x in s.split('|')]))
NONLATIN = {
 'ANCIENT GREEK': _N('ἀριστερά ~ aristerá|δεξιά ~ dexiá|— ~ †|σήμερον ~ sḗmeron|αὔριον ~ aúrion|— ~ †|— ~ †|— ~ †'),
 'UKRAINIAN': _N('ліворуч ~ livoruch|праворуч ~ pravoruch|прямо ~ pryamo|сьогодні ~ sʼohodni|завтра ~ zavtra|лікарня ~ likarnya|алергія ~ alerhiya|вегетаріанець ~ vehetarianetsʼ'),
 'FARSI (PERSIAN)': _N('چپ ~ chap|راست ~ rāst|مستقیم ~ mostaqim|امروز ~ emruz|فردا ~ fardā|بیمارستان ~ bimārestān|حساسیت ~ hassāsiyat|گیاه‌خوار ~ giyāh-khār'),
 'HEBREW (MODERN)': _N('שמאלה ~ smóla|ימינה ~ yamína|ישר ~ yashar|היום ~ hayom|מחר ~ machar|בית חולים ~ beit cholim|אלרגיה ~ alergya|צמחוני ~ tsimchoni'),
 'BENGALI': _N('বাঁদিকে ~ bã-dike|ডানদিকে ~ dan-dike|সোজা ~ shoja|আজ ~ aj|আগামীকাল ~ agamikal|হাসপাতাল ~ haspatal|অ্যালার্জি ~ elarji|নিরামিষাশী ~ niramishashi'),
 'THAI': _N('ซ้าย ~ sáai|ขวา ~ khwǎa|ตรงไป ~ trong pai|วันนี้ ~ wan níi|พรุ่งนี้ ~ phrûng níi|โรงพยาบาล ~ roong phá-yaa-baan|แพ้ ~ pháe (allergic to)|มังสวิรัติ ~ mang-sà-wí-rát'),
 'KHMER': _N('ឆ្វេង ~ chhveng|ស្តាំ ~ sdam|ត្រង់ ~ trang|ថ្ងៃនេះ ~ thngai nih|ថ្ងៃស្អែក ~ thngai saek|មន្ទីរពេទ្យ ~ montii paet|— ~ †|បួស ~ buos (eat vegetarian) †'),
 'MANDARIN (TAIWAN)': _N('左 ~ zuǒ|右 ~ yòu|直走 ~ zhí zǒu|今天 ~ jīntiān|明天 ~ míngtiān|醫院 ~ yīyuàn|過敏 ~ guòmǐn|吃素 ~ chīsù'),
 'CANTONESE': _N('左 ~ zo2|右 ~ jau6|直行 ~ zik6 haang4|今日 ~ gam1 jat6|聽日 ~ ting1 jat6|醫院 ~ ji1 jyun2|敏感 ~ man5 gam2|食齋 ~ sik6 zaai1'),
 'JAPANESE': _N('左 ~ hidari|右 ~ migi|まっすぐ ~ massugu|今日 ~ kyō|明日 ~ ashita|病院 ~ byōin|アレルギー ~ arerugī|ベジタリアン ~ bejitarian'),
}
