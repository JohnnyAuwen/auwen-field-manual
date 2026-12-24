"""Generated SV pages: NATO / Morse / Mayday."""
MORSE = dict(A='.-', B='-...', C='-.-.', D='-..', E='.', F='..-.', G='--.', H='....', I='..', J='.---', K='-.-', L='.-..', M='--',
             N='-.', O='---', P='.--.', Q='--.-', R='.-.', S='...', T='-', U='..-', V='...-', W='.--', X='-..-', Y='-.--', Z='--..',
             **{'1': '.----', '2': '..---', '3': '...--', '4': '....-', '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.', '0': '-----'})
NATO = 'Alfa Bravo Charlie Delta Echo Foxtrot Golf Hotel India Juliett Kilo Lima Mike November Oscar Papa Quebec Romeo Sierra Tango Uniform Victor Whiskey X-ray Yankee Zulu'.split()
SAY = {'A': 'AL-fah', 'B': 'BRAH-voh', 'C': 'CHAR-lee', 'D': 'DELL-tah', 'E': 'ECK-oh', 'F': 'FOKS-trot', 'G': 'golf', 'H': 'hoh-TELL', 'I': 'IN-dee-ah',
       'J': 'JEW-lee-ett', 'K': 'KEY-loh', 'L': 'LEE-mah', 'M': 'mike', 'N': 'no-VEM-ber', 'O': 'OSS-cah', 'P': 'pah-PAH', 'Q': 'keh-BECK',
       'R': 'ROW-me-oh', 'S': 'see-AIR-rah', 'T': 'TANG-go', 'U': 'YOU-nee-form', 'V': 'VIK-tah', 'W': 'WISS-key', 'X': 'ECKS-ray',
       'Y': 'YANG-key', 'Z': 'ZOO-loo'}
DIG = ['ZE-RO', 'WUN', 'TOO', 'TREE', 'FOW-ER', 'FIFE', 'SIX', 'SEV-EN', 'AIT', 'NIN-ER']

def morse_svg(code, u=0.55):
    x, parts = 0.0, []
    for c in code:
        if c == '.':
            parts.append(f'<circle cx="{x+u/2:.2f}" cy="{u/2:.2f}" r="{u/2:.2f}" fill="#000"/>'); x += u * 2
        else:
            parts.append(f'<rect x="{x:.2f}" y="0" width="{u*3:.2f}" height="{u:.2f}" rx="{u/2:.2f}" fill="#000"/>'); x += u * 4
    w = max(x - u, u)
    return f'<svg class="morse" xmlns="http://www.w3.org/2000/svg" width="{w:.2f}mm" height="{u:.2f}mm" viewBox="0 0 {w:.2f} {u:.2f}">{"".join(parts)}</svg>'

def nato_body():
    rows = []
    L = [chr(65 + i) for i in range(26)]
    half = 13
    h = ['<table class="nato"><thead><tr><th></th><th>word</th><th>say</th><th>Morse</th><th></th><th>word</th><th>say</th><th>Morse</th></tr></thead><tbody>']
    for i in range(half):
        a, b = L[i], L[i + half]
        h.append(f'<tr><td class="lt">{a}</td><td>{NATO[i]}</td><td class="say">{SAY[a]}</td><td>{morse_svg(MORSE[a])}</td>'
                 f'<td class="lt">{b}</td><td>{NATO[i+half]}</td><td class="say">{SAY[b]}</td><td>{morse_svg(MORSE[b])}</td></tr>')
    for i in range(5):
        a, b = str(i), str(i + 5)
        h.append(f'<tr class="dig"><td class="lt">{a}</td><td colspan="2" class="say">{DIG[i]}</td><td>{morse_svg(MORSE[a])}</td>'
                 f'<td class="lt">{b}</td><td colspan="2" class="say">{DIG[i+5]}</td><td>{morse_svg(MORSE[b])}</td></tr>')
    h.append('</tbody></table>')
    h.append('<p class="note">Morse timing: dash = 3 dots; gap inside a letter = 1, between letters = 3, between words = 7. '
             f'<b>SOS</b> is sent as one run, no letter gaps: {morse_svg("...---...")}</p>')
    h.append('<div class="box key"><div class="bh">MAYDAY CALL · VHF CH 16 (156.8 MHz)</div><ol class="steps tight">'
             '<li><b>MAYDAY MAYDAY MAYDAY</b>, this is <i>[name ×3, call sign]</i></li>'
             '<li><b>MAYDAY</b> <i>[name]</i>. <b>Position</b> (lat/long or bearing + distance from a landmark)</li>'
             '<li><b>Nature</b> of distress · <b>help</b> needed · <b>persons</b> on board · other info · <b>OVER</b></li></ol></div>')
    h.append('<table class="pro"><tbody>'
             '<tr><td>MAYDAY</td><td>grave and imminent danger to life or vessel</td></tr>'
             '<tr><td>PAN-PAN</td><td>urgent, no immediate danger to life (injury, engine failure)</td></tr>'
             '<tr><td>SÉCURITÉ</td><td>safety message: navigation hazard, weather</td></tr>'
             '<tr><td>121.5 MHz</td><td>aviation emergency (voice)</td></tr>'
             '<tr><td>406 MHz</td><td>PLB / EPIRB / ELT satellite beacons (Cospas-Sarsat)</td></tr>'
             '<tr><td>MAYDAY RELAY</td><td>passing on a distress call for someone who can\'t</td></tr>'
             '<tr><td>SEELONCE MAYDAY</td><td>radio silence: distress traffic in progress</td></tr>'
             '<tr><td>7500 · 7600 · 7700</td><td>aircraft transponder: hijack · lost radio · emergency</td></tr>'
             '<tr><td>··· ––– ···</td><td>SOS by light, horn or whistle, sent as one unbroken signal</td></tr>'
             '<tr><td>2182 kHz</td><td>MF marine distress (voice) · DSC distress: VHF ch 70</td></tr>'
             '</tbody></table>')
    return ''.join(h)

def apply(pages):
    for p in pages:
        if p.kind == 'nato':
            p.body = nato_body() + p.body
    return pages
