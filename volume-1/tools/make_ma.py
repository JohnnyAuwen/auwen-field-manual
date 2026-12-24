"""Generate content/ma.fm: formula reference + computed tables. Constants: CODATA 2018 (NIST); element data: IUPAC via `periodictable`."""
import math, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = []
def w(*a): out.extend(a)
def g(x, d=3): return f'{x:,.{d}f}'.replace(',', '\u2009')
def isnum(c): return bool(re.match(r'^[\s≈<>≥≤−+\-–\d.,\u2009 /×e%°:]+[a-zA-Z²³µ°%/·() ]{0,10}$', str(c))) and any(ch.isdigit() for ch in str(c))
def tbl(cap, hdr, rows, cls=None):
    if cap: w(f'|# {cap}')
    if cls: w(f'|. {cls}')
    if hdr and any(h.strip() for h in hdr): w('|h ' + ' | '.join(hdr))
    for r in rows: w('| ' + ' | '.join('>' + str(c) if i > 0 and isnum(c) else str(c) for i, c in enumerate(r)))

w('@page MA-00 | MATHEMATICS & SCIENCE | Counting, then measuring, then predicting. The rest is notation.', '@jp 数理', '@opt kind=opener',
  '@opt joke=Deep Thought took 7.5 million years. You have this section.', '@raw <div class="opener-num">MA</div>',
  'North\'s rule for rebuilding civilization: write numbers with a zero and place value, then everything else follows. This section is ordered the same way: arithmetic, algebra, shape, change, chance, money, then the physics, chemistry and electricity that make machines. Formulas, not lessons; tables you can read without a calculator.')
tbl('MENTAL ARITHMETIC', ['move', 'example'], [('halve one, double the other', '16 × 25 = 8 × 50 = 4 × 100 = 400'), ('×5 = ×10 ÷ 2', '46 × 5 = 460 ÷ 2 = 230'),
    ('×25 = ×100 ÷ 4', '13 × 25 = 1 300 ÷ 4 = 325'), ('×11: put digit sum in the middle', '35 × 11 = 3(8)5 = 385; carry if ≥ 10'), ('×9 = ×10 − itself', '47 × 9 = 470 − 47 = 423'),
    ('square ending in 5', '65² = (6×7) then 25 = 4 225'), ('(a+b)(a−b) = a² − b²', '48 × 52 = 2 500 − 4 = 2 496'), ('% of: swap them', '8 % of 50 = 50 % of 8 = 4')])
tbl('DIVISIBLE BY …', ['by', 'if'], [('2 · 5 · 10', 'last digit even · 0 or 5 · 0'), ('3 · 9', 'digit sum divisible by 3 · 9'), ('4 · 8', 'last 2 digits ÷ 4 · last 3 digits ÷ 8'),
    ('6', 'passes 2 and 3'), ('11', 'alternating digit sum is 0 or ÷ 11')])
w('@see MA-01, MA-02', '')

w('@page MA-01 | ALGEBRA | Do the same thing to both sides. Everything else is a shortcut for that.', '@opt index=algebra;quadratic formula;logarithms;exponents;percentages;fractions')
tbl('IDENTITIES', ['', ''], [('(a + b)² = a² + 2ab + b²', '(a − b)² = a² − 2ab + b²'), ('a² − b² = (a + b)(a − b)', 'a³ ± b³ = (a ± b)(a² ∓ ab + b²)'),
    ('a/b + c/d = (ad + bc)/bd', '(a/b) ÷ (c/d) = ad/bc')])
w('== QUADRATIC', '> ax² + bx + c = 0 → x = (−b ± √(b² − 4ac)) / 2a · vertex at x = −b/2a · b² − 4ac < 0: no real roots')
tbl('EXPONENTS & LOGS', ['', ''], [('aᵐ · aⁿ = aᵐ⁺ⁿ', 'log(xy) = log x + log y'), ('aᵐ / aⁿ = aᵐ⁻ⁿ', 'log(x/y) = log x − log y'), ('(aᵐ)ⁿ = aᵐⁿ', 'log(xⁿ) = n log x'),
    ('a⁻ⁿ = 1/aⁿ · a⁰ = 1', 'log_b x = ln x / ln b'), ('a^(1/n) = ⁿ√a', 'ln e = 1 · e = 2.718 281 83'), ('log₁₀ 2 = 0.301 03', 'ln 2 = 0.693 15 · ln 10 = 2.302 59')])
tbl('PERCENT & RATIO', ['task', 'formula'], [('p % of X', 'X × p/100'), ('change', '(new − old)/old × 100'), ('original before p % off', 'price ÷ (1 − p/100)'),
    ('stacked discounts', '20 % then 10 % = 1 − 0.8 × 0.9 = 28 %'), ('points vs percent', '40 % → 50 % = +10 points = +25 %'), ('ratio a:b, share of a', 'a/(a + b)'),
    ('proportion', 'a/b = c/d → ad = bc'), ('inverse (workers × days)', 'x₁y₁ = x₂y₂')])
tbl('LINEAR SYSTEMS (2×2)', ['', ''], [('ax + by = e, cx + dy = f', 'D = ad − bc'), ('x = (ed − bf)/D', 'y = (af − ec)/D (D ≠ 0)')])
w('~ Line through two points: m = (y₂ − y₁)/(x₂ − x₁), y − y₁ = m(x − x₁). Perpendicular slopes multiply to −1.', '@see MA-02, MA-07', '')

w('@page MA-02 | NUMBERS 1–30 | Squares, cubes, roots, logs and reciprocals, so you need no calculator.', '@opt index=squares;cubes;square roots;reciprocals;logarithm table')
rows = [(n, n * n, n ** 3, g(math.sqrt(n), 4), g(n ** (1 / 3), 4), g(math.log10(n), 4), g(math.log(n), 4), g(1 / n, 5)) for n in range(1, 31)]
tbl('', ['n', 'n²', 'n³', '√n', '∛n', 'log₁₀', 'ln', '1/n'], rows, 'num')
w('~ √2 = 1.414 21 · √3 = 1.732 05 · √5 = 2.236 07 · π = 3.141 592 65 · π² = 9.869 60 · √π = 1.772 45 · φ = 1.618 034 · e = 2.718 282', '@see MA-03', '')

primes = [p for p in range(2, 1000) if all(p % d for d in range(2, int(p ** 0.5) + 1))]
w('@page MA-03 | PRIMES · POWERS · FACTORIALS | The atoms of arithmetic and the numbers that grow too fast.', '@opt index=primes;powers of two;factorials;binary')
w('|# THE 168 PRIMES BELOW 1 000', '|. num')
for i in range(0, 168, 12):
    w('| ' + ' | '.join(str(p) for p in primes[i:i + 12]))
w('@cols')
tbl('POWERS OF 2', ['n', '2ⁿ'], [(n, f'{2 ** n:,}'.replace(',', '\u2009')) for n in (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 20, 24, 30, 32, 40, 64)], 'num')
w('@col')
tbl('FACTORIALS', ['n', 'n!'], [(n, f'{math.factorial(n):,}'.replace(',', '\u2009')) for n in range(0, 16)] + [(20, '2.433e18'), (52, '8.066e67')], 'num')
w('@endcols', '~ 52! is the number of ways to shuffle a deck: every proper shuffle is almost certainly new in history. 2¹⁰ ≈ 10³, so 2³⁰ ≈ 10⁹.', '@see NT-01, MA-07', '')

w('@page MA-04 | GEOMETRY | Area is length squared, volume is length cubed, and π is everywhere round things are.', '@opt index=area;volume;surface area;circle;sphere;triangle;Heron')
tbl('2-D', ['shape', 'area', 'perimeter'], [('rectangle a×b', 'ab', '2(a + b)'), ('triangle', '½ · base · height', 'a + b + c'), ('triangle (Heron)', '√(s(s−a)(s−b)(s−c)), s = ½ perim.', ''),
    ('parallelogram', 'base · height', ''), ('trapezoid', '½(a + b) · h', ''), ('circle r', 'πr²', '2πr'), ('sector θ rad', '½ r²θ', 'arc rθ'), ('ellipse a, b', 'πab', '≈ π(3(a+b) − √((3a+b)(a+3b)))'),
    ('regular n-gon, side s', 'ns² / (4 tan(π/n))', 'ns'), ('hexagon side s', '(3√3/2) s² ≈ 2.598 s²', '6s')])
tbl('3-D', ['solid', 'volume', 'surface'], [('box a×b×c', 'abc', '2(ab + bc + ca)'), ('cylinder r, h', 'πr²h', '2πr(r + h)'), ('cone r, h', '⅓πr²h', 'πr(r + √(r² + h²))'),
    ('sphere r', '⁴⁄₃πr³', '4πr²'), ('pyramid base B, h', '⅓Bh', ''), ('torus R, r', '2π²Rr²', '4π²Rr'), ('spherical cap a, h', '⅙πh(3a² + h²)', '')])
tbl('TRIANGLES', ['', ''], [('Pythagoras', 'a² + b² = c²  (3-4-5, 5-12-13, 8-15-17)'), ('law of sines', 'a/sin A = b/sin B = c/sin C'), ('law of cosines', 'c² = a² + b² − 2ab cos C'),
    ('angles', 'sum 180° · interior of n-gon = (n − 2) · 180°')])
w('~ Distance between (x₁,y₁) and (x₂,y₂) = √(Δx² + Δy²). 3-D: add Δz². Builders\' square: 3-4-5 with a tape.', '@see MA-05', '')

w('@page MA-05 | TRIGONOMETRY | SOH-CAH-TOA, a table, and the slope your road sign means.', '@opt index=trigonometry;sine;cosine;tangent;slope;gradient;radians')
rows = []
for a in range(0, 91, 5):
    r = math.radians(a)
    rows.append((a, g(r, 4), g(math.sin(r), 4), g(math.cos(r), 4), '∞' if a == 90 else g(math.tan(r), 4), '∞' if a == 90 else g(100 * math.tan(r), 1) + ' %'))
tbl('', ['deg', 'rad', 'sin', 'cos', 'tan', 'slope'], rows, 'num')
tbl('IDENTITIES', ['', ''], [('sin = opp/hyp · cos = adj/hyp', 'tan = opp/adj = sin/cos'), ('sin² + cos² = 1', 'sin 2x = 2 sin x cos x'), ('cos 2x = cos² − sin² = 1 − 2 sin²', 'sin(a ± b) = sin a cos b ± cos a sin b'),
    ('180° = π rad · 1 rad = 57.296°', '1° ≈ 1 m at 57 m (1 in 57)'), ('1 mil (NATO) = 1/6400 circle', '≈ 1 m at 1 km')])
w('~ Small angles: sin x ≈ tan x ≈ x (rad). Height of a tree: pace back until the top is 45° up; height = distance + your eye height.', '@see MA-04, SV-12', '')

w('@page MA-06 | CALCULUS | Rates of change and areas under curves. Newton and Leibniz, in one page.', '@opt index=calculus;derivative;integral;Taylor series;chain rule')
tbl('DERIVATIVES', ['f(x)', "f′(x)", 'f(x)', "f′(x)"], [('xⁿ', 'nxⁿ⁻¹', 'eˣ', 'eˣ'), ('aˣ', 'aˣ ln a', 'ln x', '1/x'), ('sin x', 'cos x', 'cos x', '−sin x'), ('tan x', 'sec² x', 'arctan x', '1/(1 + x²)'),
    ('arcsin x', '1/√(1 − x²)', '√x', '1/(2√x)')])
tbl('RULES', ['', ''], [('product', "(uv)′ = u′v + uv′"), ('quotient', "(u/v)′ = (u′v − uv′)/v²"), ('chain', "f(g(x))′ = f′(g(x)) · g′(x)"), ('by parts', '∫u dv = uv − ∫v du')])
tbl('INTEGRALS (+ C)', ['f(x)', '∫ f dx', 'f(x)', '∫ f dx'], [('xⁿ (n ≠ −1)', 'xⁿ⁺¹/(n + 1)', '1/x', 'ln|x|'), ('eᵃˣ', 'eᵃˣ/a', 'sin x', '−cos x'), ('cos x', 'sin x', '1/(1 + x²)', 'arctan x'),
    ('ln x', 'x ln x − x', '1/√(1 − x²)', 'arcsin x')])
tbl('SERIES', ['', ''], [('eˣ', '1 + x + x²/2! + x³/3! + …'), ('sin x', 'x − x³/3! + x⁵/5! − …'), ('cos x', '1 − x²/2! + x⁴/4! − …'), ('ln(1 + x)', 'x − x²/2 + x³/3 − … (|x| < 1)'),
    ('1/(1 − x)', '1 + x + x² + … (|x| < 1)'), ('(1 + x)ⁿ', '≈ 1 + nx for small x')])
w('~ Newton\'s method: xₙ₊₁ = xₙ − f(xₙ)/f′(xₙ). √a: x ← (x + a/x)/2 doubles the correct digits each step.', '@see MA-09', '')

def phi(z): return 0.5 * (1 + math.erf(z / math.sqrt(2)))
w('@page MA-07 | PROBABILITY & STATISTICS | Most surprises are base rates you ignored.', '@opt index=probability;statistics;normal distribution;standard deviation;Bayes;combinations')
tbl('BASICS', ['', ''], [('mean x̄', 'Σx / n'), ('std. deviation s', '√(Σ(x − x̄)² / (n − 1))'), ('std. error of mean', 's / √n'), ('95 % CI of mean', 'x̄ ± 1.96 · s/√n (large n)'),
    ('permutations nPr', 'n! / (n − r)!'), ('combinations nCr', 'n! / (r!(n − r)!)'), ('P(A or B)', 'P(A) + P(B) − P(A and B)'), ('P(A and B), independent', 'P(A) · P(B)'),
    ('Bayes', 'P(A|B) = P(B|A) · P(A) / P(B)'), ('binomial P(k of n)', 'nCk · pᵏ(1 − p)ⁿ⁻ᵏ'), ('at least one in n tries', '1 − (1 − p)ⁿ'), ('birthday: 50 % shared', '23 people')])
w('|# STANDARD NORMAL: P(Z ≤ z)', '|. num', '|h z | .0 | .1 | .2 | .3 | .4 | .5 | .6 | .7 | .8 | .9')
for zi in range(0, 4):
    w(f'| {zi}. | ' + ' | '.join('>' + f'{phi(zi + k / 10):.4f}'[1:] if phi(zi + k / 10) < 1 else '>1.000' for k in range(10)))
w('~ 68 % within ±1σ, 95 % within ±1.96σ, 99.7 % within ±3σ. Two-sided z: 90 % 1.645 · 95 % 1.960 · 99 % 2.576.',
  '## THE TEST THAT IS 99 % ACCURATE', '> Disease in 1 of 1 000; test catches 99 %, false alarms 1 %. A positive is right only ≈ 9 % of the time (1 true vs ≈ 10 false per 1 000). Always ask for the base rate.', '@see MA-03, MA-08', '')

def pay(P, r, yrs):
    i = r / 1200; n = yrs * 12
    return P * i / (1 - (1 + i) ** -n) if i else P / n
w('@page MA-08 | MONEY | Compound interest: the most powerful force North forgot to mention.', '@opt index=compound interest;rule of 72;loan payment;mortgage;inflation')
tbl('FORMULAS', ['', ''], [('compound', 'A = P(1 + r/n)ⁿᵗ · continuous A = Pe^(rt)'), ('rule of 72', 'doubling years ≈ 72 / rate %'), ('loan payment', 'M = P·i / (1 − (1 + i)⁻ⁿ), i = monthly rate'),
    ('real return', '≈ nominal − inflation'), ('APR → APY', '(1 + APR/12)¹² − 1')])
rates = [2, 3, 4, 5, 6, 7, 8, 10, 15, 20]
w('|# MONTHLY PAYMENT PER 10 000 BORROWED', '|. num', '|h rate % | 1 yr | 3 yr | 5 yr | 10 yr | 15 yr | 20 yr | 30 yr')
for r in rates:
    w(f'| {r} | ' + ' | '.join('>' + g(pay(10000, r, y), 0) for y in (1, 3, 5, 10, 15, 20, 30)))
w('|# GROWTH OF 1 OVER YEARS', '|. num', '|h rate % | 5 | 10 | 20 | 30 | 40 | doubles in')
for r in (1, 2, 3, 5, 7, 10):
    w(f'| {r} | ' + ' | '.join('>' + g((1 + r / 100) ** y, 2) for y in (5, 10, 20, 30, 40)) + f' | >{g(math.log(2) / math.log(1 + r / 100), 1)} yr')
w('~ Total interest on a loan = M × n − P. A 30-year loan at 7 % pays back 2.4× what you borrowed. Credit card at 20 %: doubles in under 4 years.', '@see MA-07', '')

w('@page MA-09 | MECHANICS | Newton, energy and falling things.', '@opt index=physics;mechanics;Newton;kinetic energy;momentum;free fall;pendulum')
tbl('MOTION & FORCE', ['', ''], [('constant acceleration', 'v = u + at · s = ut + ½at² · v² = u² + 2as'), ('Newton 2', 'F = ma · weight W = mg'), ('momentum', 'p = mv · impulse F·Δt = Δp'),
    ('work, energy', 'W = Fd cos θ · KE = ½mv² · PE = mgh'), ('power', 'P = W/t = Fv'), ('circular', 'a = v²/r · F = mv²/r · v = ωr'), ('pendulum', 'T = 2π√(L/g) (1 m ≈ 2.0 s)'),
    ('projectile (flat)', 'range = v² sin 2θ / g, max at 45°'), ('friction', 'F ≤ μN (rubber/dry asphalt μ ≈ 0.7–0.9)'), ('lever', 'F₁d₁ = F₂d₂ · pulley n ropes ≈ n× force'),
    ('pressure', 'p = F/A · hydrostatic p = ρgh'), ('gravitation', 'F = Gm₁m₂/r²'), ('torque', 'τ = rF sin θ')])
rows = []
for h in (1, 2, 3, 5, 10, 20, 30, 50, 100):
    t = math.sqrt(2 * h / 9.80665); v = math.sqrt(2 * 9.80665 * h)
    rows.append((h, g(t, 2), g(v, 1), g(v * 3.6, 0)))
w('@cols')
tbl('FREE FALL (NO DRAG)', ['m', 's', 'm/s', 'km/h'], rows, 'num')
w('@col')
tbl('STOPPING m (μ 0.7, 1.5 s)', ['km/h', 'react', 'brake', 'total'], [(v, g(v / 3.6 * 1.5, 0), g((v / 3.6) ** 2 / (2 * 0.7 * 9.80665), 0), g(v / 3.6 * 1.5 + (v / 3.6) ** 2 / (2 * 0.7 * 9.80665), 0)) for v in (30, 50, 70, 90, 110, 130)], 'num')
w('@endcols', '~ Drop a stone, count seconds t: depth ≈ 4.9 t² m (ignores sound travel time and drag; over-reads beyond ≈ 3 s).', '@see MA-10, MA-06', '')

w('@page MA-10 | CONSTANTS & THE EARTH | The numbers the universe and the planet are built on.', '@opt index=constants;speed of light;Planck;Avogadro;gravity;Earth;Moon;Sun')
tbl('CODATA 2018 (· = EXACT BY DEFINITION)', ['constant', 'value'], [('c speed of light ·', '299 792 458 m/s'), ('h Planck ·', '6.626 070 15 × 10⁻³⁴ J·s'), ('e elementary charge ·', '1.602 176 634 × 10⁻¹⁹ C'),
    ('k Boltzmann ·', '1.380 649 × 10⁻²³ J/K'), ('N_A Avogadro ·', '6.022 140 76 × 10²³ /mol'), ('R gas constant ·', '8.314 462 618 J/(mol·K)'), ('G gravitation', '6.674 30 × 10⁻¹¹ N·m²/kg²'),
    ('g standard gravity ·', '9.806 65 m/s²'), ('σ Stefan–Boltzmann ·', '5.670 374 419 × 10⁻⁸ W/(m²·K⁴)'), ('ε₀ vacuum permittivity', '8.854 187 8128 × 10⁻¹² F/m'),
    ('mₑ electron mass', '9.109 383 7015 × 10⁻³¹ kg'), ('mₚ proton mass', '1.672 621 923 69 × 10⁻²⁷ kg'), ('F Faraday ·', '96 485.332 12 C/mol'), ('atm ·', '101 325 Pa'), ('0 °C ·', '273.15 K')])
tbl('EARTH · MOON · SUN', ['', ''], [('Earth radius', '6 378.137 km equator · 6 356.752 polar · 6 371 mean'), ('Earth mass', '5.972 × 10²⁴ kg'), ('circumference', '≈ 40 075 km equator · 1° lat ≈ 111.2 km'),
    ('axial tilt · day', '23.44° · sidereal 23 h 56 min 4.1 s'), ('orbit speed · escape', '29.78 km/s · 11.19 km/s'), ('Moon', 'r 1 737.4 km · mean dist. 384 400 km · g 1.62 m/s²'),
    ('Sun', 'r 695 700 km · mass 1.989 × 10³⁰ kg'), ('AU ·', '149 597 870.7 km · light: 8 min 19 s'), ('light-year · parsec', '9.461 × 10¹⁵ m · 3.086 × 10¹⁶ m = 3.26 ly')])
w('~ Sources: NIST CODATA 2018; WGS 84; IAU 2015/2012; NASA planetary fact sheets.', '@see MA-09, MA-13', '')

w('@page MA-11 | ELECTRICITY | Volts push, amps flow, ohms resist, watts do the work.', '@opt index=electricity;Ohm\'s law;resistor color code;batteries;power;series;parallel')
w('== OHM & WATT', '> V = I·R · P = V·I = I²R = V²/R · E (Wh) = P (W) × t (h)')
tbl('CIRCUITS', ['', ''], [('series', 'R = R₁ + R₂ + … · same current'), ('parallel', '1/R = 1/R₁ + 1/R₂ + … · two: R₁R₂/(R₁ + R₂)'), ('capacitor', 'Q = CV · E = ½CV² · τ = RC (63 %)'),
    ('inductor', 'E = ½LI² · τ = L/R'), ('AC', 'V_rms = V_peak / √2 · P = V·I·cos φ'), ('3-phase', 'P = √3 · V_L · I_L · cos φ'), ('divider', 'V_out = V_in · R₂/(R₁ + R₂)'),
    ('LED resistor', 'R = (V_supply − V_LED) / I_LED (red ≈ 2 V, white ≈ 3 V, 20 mA)'), ('battery runtime', 'h ≈ capacity Ah × V × 0.8 / load W')])
colors = [('black', 0, '', '×1'), ('brown', 1, '±1 %', '×10'), ('red', 2, '±2 %', '×100'), ('orange', 3, '', '×1 k'), ('yellow', 4, '', '×10 k'), ('green', 5, '±0.5 %', '×100 k'),
          ('blue', 6, '±0.25 %', '×1 M'), ('violet', 7, '±0.1 %', '×10 M'), ('grey', 8, '±0.05 %', ''), ('white', 9, '', ''), ('gold', '', '±5 %', '×0.1'), ('silver', '', '±10 %', '×0.01')]
w('@cols')
tbl('RESISTOR BANDS', ['color', 'digit', 'mult.', 'tol.'], [(a, b, d, c) for a, b, c, d in colors])
w('@col')
tbl('CELLS (NOMINAL V)', ['chemistry', 'V'], [('alkaline AA/AAA', '1.5'), ('NiMH', '1.2'), ('Li primary (AA)', '1.5'), ('CR2032 coin', '3.0'), ('Li-ion / LiPo', '3.6–3.7 (4.2 full)'),
    ('LiFePO₄', '3.2 (3.65 full)'), ('lead-acid cell', '2.0'), ('12 V car battery', '12.6 full · 12.0 ≈ 25 %'), ('USB', '5 V (PD up to 48 V)')])
w('@endcols', '~ Band order: digit, digit, (digit,) multiplier, tolerance. Mnemonic: **B**ad **B**eer **R**ots **O**ur **Y**oung **G**uts **B**ut **V**odka **G**oes **W**ell. Mains voltage per country: CO cards.', '@see CV-12, NT-11', '')

w('@page MA-12 | PERIODIC TABLE | 118 elements, IUPAC standard atomic weights.', '@opt index=periodic table;elements;atomic weight', '@fig periodic', '@see MA-13', '')

w('@page MA-13 | CHEMISTRY & MATERIALS | Mix, dilute, measure acidity, and know what floats.', '@opt index=chemistry;pH;density;gas law;molar mass;dilution')
tbl('FORMULAS', ['', ''], [('ideal gas', 'PV = nRT · 1 mol at 0 °C, 1 atm = 22.414 L'), ('moles', 'n = mass / molar mass'), ('dilution', 'C₁V₁ = C₂V₂'), ('pH', '−log₁₀[H⁺] · each step = 10× acidity'),
    ('density', 'ρ = m/V · floats if ρ < fluid'), ('heat', 'Q = mcΔT · water c = 4.186 kJ/(kg·K) · melt ice 334 kJ/kg · boil 2 257 kJ/kg')])
w('@cols')
tbl('DENSITY kg/m³ (≈ 20 °C)', ['material', 'ρ'], [('air (sea level)', '1.2'), ('gasoline', '≈ 740'), ('diesel', '≈ 830'), ('ice', '917'), ('water', '998'), ('seawater', '≈ 1 025'),
    ('wood (dry)', '400–900'), ('concrete', '≈ 2 400'), ('aluminium', '2 700'), ('steel', '≈ 7 850'), ('copper', '8 960'), ('lead', '11 340'), ('gold', '19 300')], 'num')
w('@col')
tbl('pH OF THINGS (≈)', ['pH', 'substance'], [('0–1', 'battery acid'), ('1.5–3.5', 'stomach acid'), ('2–2.5', 'lemon juice'), ('2.5–3', 'vinegar'), ('5', 'black coffee'), 
    ('7', 'pure water'), ('7.35–7.45', 'blood'), ('≈ 8.1', 'seawater'), ('8.3', 'baking soda'), ('11–11.6', 'ammonia'), ('12.5–13', 'bleach'), ('13–14', 'lye')])
w('@endcols', '!! NEVER MIX', '> **Bleach + ammonia** → chloramine gas. **Bleach + acid** (vinegar, toilet cleaner) → chlorine gas. **Bleach + alcohol** → chloroform. Ventilate; mix nothing with bleach but water.', '@see MA-12, CV-08', '')

def note(n): return 440 * 2 ** ((n - 69) / 12)
names = ['C', 'C♯', 'D', 'D♯', 'E', 'F', 'F♯', 'G', 'G♯', 'A', 'A♯', 'B']
w('@page MA-14 | WAVES: SOUND, LIGHT, MUSIC | Count the thunder, read the spectrum, tune the guitar.', '@opt index=sound;speed of sound;decibels;light;electromagnetic spectrum;musical notes;frequency')
tbl('SPEED', ['medium', 'm/s'], [('sound in air', '331.3 + 0.606 × T(°C) → 343 at 20 °C'), ('sound in water · steel', '≈ 1 480 · ≈ 5 900'), ('light in vacuum', '299 792 458 (≈ 300 000 km/s)'), ('thunder distance', '3 s ≈ 1 km · 5 s ≈ 1 mile')])
tbl('LOUDNESS (≈ dB SPL)', ['dB', 'example', 'dB', 'example'], [('0', 'threshold of hearing', '85', 'heavy traffic: limit 8 h'), ('30', 'whisper', '100', 'motorcycle, power tools'), ('60', 'conversation', '120', 'thunder, rock concert: pain'),
    ('70', 'vacuum cleaner', '140+', 'gunshot, jet at 30 m')])
w('~ +3 dB = double the power; +10 dB ≈ twice as loud. Each +3 dB above 85 halves the safe exposure time (NIOSH).')
tbl('SPECTRUM', ['band', 'wavelength', 'frequency'], [('radio (AM–UHF)', '1 km – 10 cm', '300 kHz – 3 GHz'), ('microwave (Wi-Fi 2.4/5/6 GHz)', '10 cm – 1 mm', '3 – 300 GHz'), ('infrared', '1 mm – 700 nm', ''),
    ('visible: red → violet', '700 – 400 nm', '430 – 750 THz'), ('ultraviolet', '400 – 10 nm', ''), ('X-ray · gamma', '< 10 nm · < 0.01 nm', '')])
nat = [(0, 'C'), (2, 'D'), (4, 'E'), (5, 'F'), (7, 'G'), (9, 'A'), (11, 'B')]
w('|# NOTES, Hz (EQUAL TEMPERAMENT, A4 = 440) · SHARP = × 1.059 46', '|. num', '|h oct. | ' + ' | '.join(n for _, n in nat))
for octv in (1, 2, 3, 4, 5, 6):
    w(f'| {octv} | ' + ' | '.join('>' + (f'{note(12 * (octv + 1) + k):.0f}' if note(12 * (octv + 1) + k) >= 100 else f'{note(12 * (octv + 1) + k):.1f}') for k, _ in nat))
w('~ Guitar standard tuning: E2 82.4 · A2 110 · D3 146.8 · G3 196 · B3 246.9 · E4 329.6 Hz. Each semitone = ×1.059 46.', '@see MA-10, PH-01', '')
open(os.path.join(ROOT, 'content', 'ma.fm'), 'w').write('\n'.join(out) + '\n')
print('ok', sum(1 for l in out if l.startswith('@page')))
