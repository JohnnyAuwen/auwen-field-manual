"""Generate content/cv.fm: every number computed from exact definitions (NIST SP 811 / BIPM SI Brochure)."""
import math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN, FT, YD, MI, NMI = 0.0254, 0.3048, 0.9144, 1609.344, 1852.0
LB, OZ = 0.45359237, 0.45359237 / 16
GAL_US, GAL_UK = 3.785411784, 4.54609
out = []
def w(*a): out.extend(a)
def g(x, d=2):
    s = f'{x:,.{d}f}'.replace(',', '\u2009')
    return s
def tbl(cap, hdr, rows, cls=None):
    if cap: w(f'|# {cap}')
    if cls: w(f'|. {cls}')
    if hdr and any(h.strip() for h in hdr): w('|h ' + ' | '.join(hdr))
    import re as _re
    def isnum(c): return bool(_re.match(r'^[\s≈<>≥≤−+\-–\d.,\u2009 /×e%°:]+[a-zA-Z²³µ°%/·() ]{0,10}$', str(c))) and any(ch.isdigit() for ch in str(c))
    for r in rows: w('| ' + ' | '.join('>' + str(c) if i > 0 and isnum(c) else str(c) for i, c in enumerate(r)))

# ------------------------------------------------------------------ opener
w('@page CV-00 | MEASURES | Seven base units, twenty-four prefixes, and every conversion you will argue about.',
  '@jp 単位', '@opt kind=opener', '@opt joke=The answer is 42; the unit is your problem.',
  '@raw <div class="opener-num">CV</div>',
  'Every number here is computed from exact definitions: inch = 25.4 mm, pound = 0.453 592 37 kg, US gallon = 231 in³. The metric system was built from first principles (the metre from the Earth, the kilogram from water); imperial was built from feet. Both now rest on seven constants.')
tbl('SI BASE UNITS (2019 DEFINITIONS)', ['unit', 'measures', 'fixed by'], [
    ('s second', 'time', 'Cs-133 hyperfine 9 192 631 770 Hz'), ('m metre', 'length', 'speed of light c'), ('kg kilogram', 'mass', 'Planck constant h'),
    ('A ampere', 'current', 'elementary charge e'), ('K kelvin', 'temperature', 'Boltzmann constant k'), ('mol mole', 'amount', 'Avogadro N_A'), ('cd candela', 'luminous intensity', '540 THz efficacy 683 lm/W')])
pre = [('Q', 'quetta', 30), ('R', 'ronna', 27), ('Y', 'yotta', 24), ('Z', 'zetta', 21), ('E', 'exa', 18), ('P', 'peta', 15), ('T', 'tera', 12), ('G', 'giga', 9),
       ('M', 'mega', 6), ('k', 'kilo', 3), ('h', 'hecto', 2), ('da', 'deca', 1), ('d', 'deci', -1), ('c', 'centi', -2), ('m', 'milli', -3), ('µ', 'micro', -6),
       ('n', 'nano', -9), ('p', 'pico', -12), ('f', 'femto', -15), ('a', 'atto', -18), ('z', 'zepto', -21), ('y', 'yocto', -24), ('r', 'ronto', -27), ('q', 'quecto', -30)]
w('@cols')
tbl('SI PREFIXES', ['', 'name', '10ⁿ'], [(a, b, f'{c}') for a, b, c in pre[:12]])
w('@col')
tbl('', ['', 'name', '10ⁿ'], [(a, b, f'{c}') for a, b, c in pre[12:]])
w('@endcols', '~ Case matters: mW milliwatt, MW megawatt.', '@see CV-01, CV-12, MA-14', '')

# ------------------------------------------------------------------ length
w('@page CV-01 | LENGTH | Both directions, every line. Exact where the law says so.', '@opt index=length;inch;foot;mile;nautical mile;kilometre')
tbl('EXACT FACTORS', ['unit', '= metric', 'metric =', ''], [
    ('1 in', '25.4 mm', '1 cm', g(1 / 2.54, 4) + ' in'), ('1 ft', '30.48 cm', '1 m', g(1 / FT, 4) + ' ft'), ('1 yd', '0.9144 m', '1 m', g(1 / YD, 4) + ' yd'),
    ('1 mi', '1.609 344 km', '1 km', g(1000 / MI, 4) + ' mi'), ('1 nmi', '1.852 km', '1 km', g(1000 / NMI, 4) + ' nmi'), ('1 fathom', '1.8288 m', '1 µm', '0.001 mm')])
w('@cols3')
tbl('KM → MI', ['km', 'mi'], [(k, g(k * 1000 / MI, 2)) for k in (1, 2, 3, 5, 10, 15, 20, 21.0975, 25, 30, 42.195, 50, 100, 500, 1000)])
w('@col')
tbl('MI → KM', ['mi', 'km'], [(m, g(m * MI / 1000, 2)) for m in (1, 2, 3, 5, 10, 15, 20, 25, 26.219, 30, 50, 60, 100, 500, 1000)])
w('@col')
tbl('FT → M', ['ft', 'm'], [(f, g(f * FT, 2)) for f in (1, 2, 3, 5, 6, 10, 20, 50, 100, 500, 1000, 5000, 10000, 20000, 29032)])
w('@endcols')
w('@cols')
tbl('HEIGHT FT/IN → CM', ['ft in', 'cm'], [(f"{h//12}′{h%12}″", g(h * 2.54, 0)) for h in range(60, 78, 3)])
w('@col')
tbl('CM → IN', ['cm', 'in'], [(c, g(c / 2.54, 2)) for c in (1, 5, 10, 20, 50, 100)])
w('@endcols', '~ Half marathon 21.0975 km, marathon 42.195 km = 26.219 mi. Everest 8 849 m = 29 032 ft. A nautical mile is one minute of latitude.', '@see CV-02, CV-05', '')

# ------------------------------------------------------------------ area & volume
w('@page CV-02 | AREA & VOLUME | Land in hectares, fuel in litres, arguments in acres.', '@opt index=area;volume;acre;hectare;gallon;litre')
AC = 4046.8564224
tbl('AREA', ['unit', '= metric', 'metric =', ''], [
    ('1 in²', '6.4516 cm²', '1 cm²', g(1 / 6.4516, 4) + ' in²'), ('1 ft²', g(FT ** 2 * 1e4, 2) + ' cm²', '1 m²', g(1 / FT ** 2, 4) + ' ft²'),
    ('1 yd²', g(YD ** 2, 4) + ' m²', '1 m²', g(1 / YD ** 2, 4) + ' yd²'), ('1 acre', g(AC, 1) + ' m²', '1 ha', g(1e4 / AC, 4) + ' acre'),
    ('1 mi²', g(MI ** 2 / 1e6, 4) + ' km²', '1 km²', g(1e6 / MI ** 2, 4) + ' mi²'), ('1 mi²', '640 acre', '1 km²', '100 ha')])
tbl('VOLUME', ['unit', '= metric', 'metric =', ''], [
    ('1 US gal', g(GAL_US, 4) + ' L', '1 L', g(1 / GAL_US, 4) + ' US gal'), ('1 UK gal', g(GAL_UK, 4) + ' L', '1 L', g(1 / GAL_UK, 4) + ' UK gal'),
    ('1 US qt', g(GAL_US / 4, 4) + ' L', '1 L', g(4 / GAL_US, 4) + ' US qt'), ('1 US fl oz', g(GAL_US / 128 * 1000, 2) + ' mL', '1 UK fl oz', g(GAL_UK / 160 * 1000, 2) + ' mL'),
    ('1 ft³', g(FT ** 3 * 1000, 2) + ' L', '1 m³', g(1 / FT ** 3, 2) + ' ft³'), ('1 in³', g(IN ** 3 * 1e6, 3) + ' mL', '1 bbl oil', '158.99 L (42 US gal)')])
w('@cols3')
tbl('L → US GAL', ['L', 'gal'], [(l, g(l / GAL_US, 2)) for l in (1, 2, 5, 10, 20, 40, 50, 60, 80, 100)])
w('@col')
tbl('US GAL → L', ['gal', 'L'], [(x, g(x * GAL_US, 2)) for x in (1, 2, 3, 5, 10, 12, 15, 20, 25, 50)])
w('@col')
tbl('ACRE → HA', ['acre', 'ha'], [(x, g(x * AC / 1e4, 3)) for x in (0.25, 0.5, 1, 2, 5, 10, 20, 40, 100, 640)])
w('@endcols', '~ US gallon = 231 in³ exactly; UK gallon = 4.546 09 L exactly. The 20 % gap ruins every transatlantic fuel comparison (CV-09).', '@see CV-01, CV-08, CV-09', '')

# ------------------------------------------------------------------ mass
w('@page CV-03 | MASS & WEIGHT | Kilograms are mass. Pounds are mass pretending to be force.', '@opt index=mass;weight;pound;kilogram;ounce;stone;ton')
tbl('EXACT FACTORS', ['unit', '= metric', 'metric =', ''], [
    ('1 oz', g(OZ * 1000, 4) + ' g', '1 g', g(1 / (OZ * 1000), 5) + ' oz'), ('1 lb', g(LB * 1000, 3) + ' g', '1 kg', g(1 / LB, 5) + ' lb'),
    ('1 stone', g(14 * LB, 4) + ' kg', '1 kg', g(1 / (14 * LB), 4) + ' st'), ('1 short ton', g(2000 * LB, 2) + ' kg', '1 t', g(1000 / LB, 1) + ' lb'),
    ('1 long ton', g(2240 * LB, 2) + ' kg', '1 troy oz', '31.1035 g'), ('1 grain', '64.798 91 mg', '1 carat', '200 mg')])
w('@cols3')
tbl('KG → LB', ['kg', 'lb'], [(k, g(k / LB, 1)) for k in (1, 2, 5, 10, 15, 20, 23, 25, 30, 40, 50, 60, 70, 80, 90, 100, 120, 150)])
w('@col')
tbl('LB → KG', ['lb', 'kg'], [(x, g(x * LB, 2)) for x in (1, 2, 5, 10, 15, 20, 25, 30, 40, 50, 100, 120, 140, 160, 180, 200, 250, 300)])
w('@col')
tbl('OZ → G', ['oz', 'g'], [(x, g(x * OZ * 1000, 1)) for x in (0.25, 0.5, 1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 64)])
w('@endcols', '## RULE OF THUMB', '> kg → lb: **double it, add 10 %** (70 kg → 140 + 14 = 154 lb). lb → kg: halve it, subtract 10 %.',
  '~ Typical checked bag limit 23 kg = 50.7 lb; carry-on 7–10 kg. 1 L of water = 1 kg = 2.2 lb.', '@see CV-02, CV-08', '')

# ------------------------------------------------------------------ temperature
def c2f(c): return c * 9 / 5 + 32
def f2c(f): return (f - 32) * 5 / 9
w('@page CV-04 | TEMPERATURE | −40 is the same in both. Everything else needs arithmetic.', '@opt index=temperature;Celsius;Fahrenheit;Kelvin;oven;gas mark')
w('== FORMULAS', '> °F = °C × 9/5 + 32 · °C = (°F − 32) × 5/9 · K = °C + 273.15')
w('@cols3')
tbl('°C → °F', ['°C', '°F'], [(c, g(c2f(c), 0)) for c in range(-40, 45, 5)])
w('@col')
tbl('°C → °F', ['°C', '°F'], [(c, g(c2f(c), 0)) for c in (45, 50, 60, 70, 80, 90, 100, 120, 140, 150, 160, 170, 180, 190, 200, 220, 250)])
w('@col')
tbl('°F → °C', ['°F', '°C'], [(f, g(f2c(f), 1)) for f in (-40, -20, 0, 10, 20, 32, 40, 50, 60, 70, 80, 90, 98.6, 100, 212, 350, 450)])
w('@endcols')
tbl('OVEN', ['gas', '°C', '°F', 'gas', '°C', '°F'], [(1, 140, 275, 5, 190, 375), (2, 150, 300, 6, 200, 400), (3, 170, 325, 7, 220, 425), (4, 180, 350, 8, 230, 450)])
w('~ Body 37 °C (98.6 °F) · fever ≥ 38 °C (100.4 °F) · hypothermia < 35 °C (95 °F) · water boils 100 °C at sea level, less with altitude (CV-06). Fan oven: 20 °C lower.', '@see CV-04b, EM-15, EM-16', '')

# ------------------------------------------------------------------ wind chill & heat index
def wc(t, v): return 13.12 + 0.6215 * t - 11.37 * v ** 0.16 + 0.3965 * t * v ** 0.16
def hi_f(T, RH):
    HI = 0.5 * (T + 61.0 + ((T - 68.0) * 1.2) + (RH * 0.094))
    if (HI + T) / 2 >= 80:
        HI = (-42.379 + 2.04901523 * T + 10.14333127 * RH - .22475541 * T * RH - .00683783 * T * T - .05481717 * RH * RH
              + .00122874 * T * T * RH + .00085282 * T * RH * RH - .00000199 * T * T * RH * RH)
        if RH < 13 and 80 <= T <= 112: HI -= ((13 - RH) / 4) * math.sqrt((17 - abs(T - 95.)) / 17)
        elif RH > 85 and 80 <= T <= 87: HI += ((RH - 85) / 10) * ((87 - T) / 5)
    return HI
w('@page CV-04b | WIND CHILL & HEAT INDEX | What the air feels like to skin, computed, not guessed.', '@opt index=wind chill;heat index;frostbite;heat stress')
temps = [5, 0, -5, -10, -15, -20, -25, -30, -35, -40]
w('|# WIND CHILL (°C) · AIR TEMPERATURE ACROSS, WIND km/h DOWN', '|. num')
w('|h km/h | ' + ' | '.join(str(t) for t in temps))
for v in (5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80):
    cells = []
    for t in temps:
        x = wc(t, v); c = f'{x:.0f}'
        cells.append('!' + c if x <= -28 else c)
    w(f'| {v} | ' + ' | '.join('>' + c for c in cells))
w('~ Highlighted: ≤ −28 °C, exposed skin can freeze in 30 min or less; ≤ −40 in 10 min; ≤ −48 in 5 min. Formula: Environment Canada / US NWS (2001).')
ts = [80, 84, 88, 92, 96, 100, 104, 108]
w('|# HEAT INDEX (°F) · AIR °F ACROSS, RELATIVE HUMIDITY % DOWN', '|. num')
w('|h RH % | ' + ' | '.join(f'{t}' for t in ts))
for rh in (40, 50, 60, 70, 80, 90):
    cells = []
    for t in ts:
        x = hi_f(t, rh); c = f'{x:.0f}' if x < 137 else '—'
        cells.append('!' + c if 103 <= x < 137 else c)
    w(f'| {rh} | ' + ' | '.join('>' + c for c in cells))
w('~ Highlighted: 103–124 °F danger (heat cramps, exhaustion likely; heat stroke possible); ≥ 125 °F extreme. — = off the chart. NWS Rothfusz regression. 80 °F = 26.7 °C · 90 °F = 32.2 °C · 100 °F = 37.8 °C · 108 °F = 42.2 °C.',
  '@see CV-04, EM-15, EM-16', '')

# ------------------------------------------------------------------ speed & pace
w('@page CV-05 | SPEED, PACE & WIND | Knots for boats and planes, Beaufort for everyone on deck.', '@opt index=speed;pace;knots;Beaufort scale;mph;km/h')
w('@cols3')
tbl('KM/H → MPH', ['km/h', 'mph'], [(k, g(k * 1000 / MI, 1)) for k in (5, 10, 20, 30, 50, 60, 80, 100, 120, 130)])
w('@col')
tbl('MPH → KM/H', ['mph', 'km/h'], [(m, g(m * MI / 1000, 1)) for m in (5, 10, 20, 30, 40, 50, 60, 65, 70, 80)])
w('@col')
tbl('KNOT → KM/H', ['kn', 'km/h'], [(k, g(k * 1.852, 1)) for k in (1, 5, 10, 15, 20, 30, 50, 100, 250, 500)])
w('@endcols')
paces = [(m, s) for m, s in ((3, 30), (4, 0), (4, 30), (5, 0), (5, 30), (6, 0), (7, 0), (8, 0))]
rows = []
for m, s in paces:
    p = m * 60 + s
    def hms(t):
        t = round(t); h, r = divmod(t, 3600); mm, ss = divmod(r, 60)
        return f'{h}:{mm:02d}:{ss:02d}' if h else f'{mm}:{ss:02d}'
    rows.append((f'{m}:{s:02d}', hms(p * MI / 1000), g(3600 / p, 1), hms(p * 5), hms(p * 10), hms(p * 21.0975), hms(p * 42.195)))
tbl('RUNNING PACE (per km) → TIMES', ['/km', '/mi', 'km/h', '5K', '10K', 'half', 'marathon'], rows, 'num')
bf = [(0, 'calm', '< 1', '< 1', 'smoke rises straight'), (1, 'light air', '1–3', '1–5', 'smoke drifts'), (2, 'light breeze', '4–6', '6–11', 'leaves rustle'),
      (3, 'gentle breeze', '7–10', '12–19', 'twigs move; flags extend'), (4, 'moderate', '11–16', '20–28', 'dust, small branches'), (5, 'fresh', '17–21', '29–38', 'small trees sway; whitecaps'),
      (6, 'strong', '22–27', '39–49', 'umbrellas hard; wires whistle'), (7, 'near gale', '28–33', '50–61', 'whole trees move'), (8, 'gale', '34–40', '62–74', 'twigs break; walking hard'),
      (9, 'strong gale', '41–47', '75–88', 'slight structural damage'), (10, 'storm', '48–55', '89–102', 'trees uprooted'), (11, 'violent storm', '56–63', '103–117', 'widespread damage'),
      (12, 'hurricane force', '≥ 64', '≥ 118', 'devastation')]
tbl('BEAUFORT SCALE (WMO)', ['F', 'name', 'knots', 'km/h', 'on land'], bf)
w('@see CV-01, SV-14', '')

# ------------------------------------------------------------------ pressure
def p_alt(h): return 1013.25 * (1 - 2.25577e-5 * h) ** 5.25588
def bp_water(p_hpa):
    mmhg = p_hpa * 0.750061683
    return 1730.63 / (8.07131 - math.log10(mmhg)) - 233.426
w('@page CV-06 | PRESSURE & ALTITUDE | Tyres in psi or bar, weather in hPa, blood in mmHg, water boils lower up high.', '@opt index=pressure;psi;bar;tyre pressure;altitude;boiling point')
tbl('FACTORS', ['unit', '= kPa', 'unit', '= kPa'], [('1 bar', '100', '1 psi', g(6.894757, 4)), ('1 atm', '101.325', '1 mmHg', g(0.133322, 4)), ('1 hPa = 1 mbar', '0.1', '1 inHg', g(3.386389, 4)), ('1 kgf/cm²', '98.0665', '1 bar', g(100 / 6.894757, 2) + ' psi')])
w('@cols')
tbl('TYRES PSI → BAR', ['psi', 'bar', 'kPa'], [(x, g(x * 0.06894757, 2), g(x * 6.894757, 0)) for x in (20, 24, 26, 28, 30, 32, 34, 36, 38, 40, 44, 50, 60, 80, 100)])
w('@col')
tbl('STANDARD ATMOSPHERE', ['alt m', 'hPa', 'H₂O boils'], [(h, g(p_alt(h), 0), g(bp_water(p_alt(h)), 1) + ' °C') for h in (0, 500, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4500, 5000, 6000, 7000, 8000, 8849)])
w('@endcols', '~ ISA model (ICAO); boiling point from the Antoine equation. Weather varies pressure ±3 %. Above 3 000 m cooking times roughly double; boil water 3 min to disinfect above 2 000 m (SV-03).',
  '~ Blood pressure in mmHg: 120/80 normal; ≥ 180/120 urgent. Diving: +1 atm per 10 m of seawater.', '@see EM-17, SV-03', '')

# ------------------------------------------------------------------ energy & power
w('@page CV-07 | ENERGY & POWER | A calorie on a food label is a kilocalorie. A horsepower is three different things.', '@opt index=energy;power;calorie;kWh;BTU;horsepower;joule')
tbl('ENERGY', ['unit', '= joules', 'unit', '= joules'], [('1 cal (thermochem.)', '4.184', '1 kcal (food Cal)', '4 184'), ('1 kWh', '3.6 MJ', '1 BTU (IT)', g(1055.056, 1)),
    ('1 Wh', '3 600', '1 therm', '105.5 MJ'), ('1 eV', '1.602 177e−19', '1 t TNT', '4.184 GJ'), ('1 ft·lbf', g(1.3558179, 4), '1 kWh', g(3.6e6 / 1055.056, 0) + ' BTU')])
tbl('POWER', ['unit', '= watts', 'unit', '= watts'], [('1 hp (mech., US/UK)', g(745.699872, 1), '1 PS (metric hp)', g(735.49875, 1)), ('1 BTU/h', g(0.29307107, 4), '1 ton refrig.', g(3516.8528, 0)), ('1 kW', g(1 / 0.745699872, 3) + ' hp', '1 kcal/h', g(1.163, 3))])
tbl('ENERGY DENSITY (TYPICAL)', ['fuel / store', 'MJ/kg', 'per volume'], [
    ('gasoline / petrol', '≈ 46', '≈ 34 MJ/L'), ('diesel', '≈ 45', '≈ 38 MJ/L'), ('propane / butane', '≈ 46–49', 'LPG ≈ 25 MJ/L'), ('ethanol', '≈ 30', '≈ 21 MJ/L'),
    ('hydrogen', '≈ 120–142', '700 bar ≈ 5 MJ/L'), ('wood, dry', '≈ 16–19', ''), ('charcoal', '≈ 28–30', ''), ('coal', '≈ 24–35', ''),
    ('fat (food)', '≈ 37', '9 kcal/g'), ('carbohydrate, protein', '≈ 17', '4 kcal/g'), ('Li-ion battery', '≈ 0.5–1.0', '150–270 Wh/kg'), ('AA alkaline cell', '≈ 0.4', '≈ 3 Wh each')])
w('~ A person at rest ≈ 80–100 W; a hard day of work ≈ 3 500 kcal = 14.6 MJ = 4 kWh. A litre of diesel ≈ 10.6 kWh: that is why oil won.', '@see CV-09, MA-15', '')

# ------------------------------------------------------------------ cooking
TBSP_US = GAL_US / 256 * 1000; TSP_US = TBSP_US / 3; CUP_US = GAL_US / 16 * 1000
w('@page CV-08 | COOKING MEASURES | Cups are volume, recipes are weight, and a stick of butter is 113 g.', '@opt index=cooking;cup;tablespoon;teaspoon;butter;flour')
tbl('VOLUME (US CUSTOMARY)', ['unit', 'mL', 'also'], [('1 tsp', g(TSP_US, 2), '⅓ tbsp'), ('1 tbsp', g(TBSP_US, 2), '3 tsp · ½ fl oz'), ('1 fl oz', g(TBSP_US * 2, 2), '2 tbsp'),
    ('¼ cup', g(CUP_US / 4, 1), '4 tbsp'), ('⅓ cup', g(CUP_US / 3, 1), '5 tbsp + 1 tsp'), ('½ cup', g(CUP_US / 2, 1), '8 tbsp'), ('1 cup', g(CUP_US, 1), '16 tbsp · 8 fl oz'),
    ('1 pint', g(CUP_US * 2, 1), '2 cups'), ('1 quart', g(CUP_US * 4, 1), '4 cups'), ('metric cup (AU/NZ/CA)', '250', ''), ('UK pint', '568.3', '20 UK fl oz'), ('metric tbsp (AU 20 mL)', '15 / 20', '')])
tbl('1 US CUP WEIGHS (APPROX.)', ['ingredient', 'g', 'ingredient', 'g'], [('water, milk', '237–245', 'butter', '227 (2 sticks)'), ('flour, all-purpose', '120–130', 'sugar, granulated', '200'),
    ('sugar, brown packed', '210–220', 'sugar, powdered', '115–125'), ('rice, uncooked', '185–200', 'rolled oats', '80–90'), ('honey, syrup', '320–340', 'oil', '215–220'), ('salt, table', '≈ 290', 'cocoa powder', '85–100')])
w('~ Spoon flour into the cup and level it; scooping packs 20 % more. 1 large egg ≈ 50 g without shell. Doneness: poultry 74 °C (165 °F); ground meat 71 °C (160 °F); beef/lamb steaks 63 °C (145 °F) + rest (USDA).', '@see CV-02, CV-03, CV-04', '')

# ------------------------------------------------------------------ fuel economy
w('@page CV-09 | FUEL ECONOMY | Lower is better in litres per 100 km; higher is better in mpg. Hence the arguments.', '@opt index=fuel economy;mpg;L/100 km;kWh/100 km;EV efficiency')
w('== FORMULAS', '> L/100 km = 235.215 ÷ mpg(US) = 282.481 ÷ mpg(UK) · mpg(UK) = 1.201 × mpg(US)')
rows = [(l, g(235.214583 / l, 1), g(282.480936 / l, 1), g(100 / l, 1)) for l in (3, 4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 9, 10, 11, 12, 14, 16, 20, 25)]
w('@cols')
tbl('L/100 km →', ['L/100', 'mpg US', 'mpg UK', 'km/L'], rows, 'num')
w('@col')
tbl('MPG (US) →', ['mpg US', 'L/100', 'km/L'], [(m, g(235.214583 / m, 1), g(m * MI / 1000 / GAL_US, 2)) for m in (10, 15, 18, 20, 22, 25, 28, 30, 32, 35, 40, 45, 50, 60)], 'num')
w('@endcols')
tbl('ELECTRIC VEHICLES', ['kWh/100 km', 'mi/kWh', 'Wh/mi', 'km/kWh'], [(k, g(100 / k * 1000 / MI, 2), g(k * 10 * MI / 1000, 0), g(100 / k, 1)) for k in (12, 14, 16, 18, 20, 22, 25, 30)], 'num')
w('~ Trip cost = distance × (L/100 km ÷ 100) × price per litre. 1 L of gasoline ≈ 9.4 kWh of heat; an EV turns ≈ 85–90 % of battery energy into motion, an engine ≈ 20–35 %.', '@see CV-07', '')

# ------------------------------------------------------------------ paper, numerals, big numbers
def iso(series, n):
    if series == 'A': w_, h_ = 841, 1189
    elif series == 'B': w_, h_ = 1000, 1414
    else: w_, h_ = 917, 1297
    for _ in range(n): w_, h_ = h_ // 2, w_
    return f'{w_} × {h_}'
w('@page CV-12 | PAPER · NUMERALS · BIG NUMBERS | A4 is one-sixteenth of a square metre, and halves forever.', '@opt index=paper sizes;A4;letter;Roman numerals;short scale;long scale')
w('@cols')
tbl('ISO 216 (mm)', ['', 'A', 'B'], [(n, iso('A', n), iso('B', n)) for n in range(0, 11)])
w('@col')
tbl('NORTH AMERICA (in · mm)', ['size', 'in', 'mm'], [('Letter', '8.5 × 11', '216 × 279'), ('Legal', '8.5 × 14', '216 × 356'), ('Tabloid', '11 × 17', '279 × 432'), ('Executive', '7.25 × 10.5', '184 × 267'), ('Index card', '3 × 5', '76 × 127'), ('Business card', '3.5 × 2', '89 × 51'), ('ID-1 card', '3.370 × 2.125', '85.60 × 53.98'), ('C4 envelope', '', '229 × 324 (A4 flat)'), ('DL envelope', '', '110 × 220 (A4 ⅓)'), ('this book', '', '95 × 165')])
w('@endcols')
w('@cols')
tbl('ROMAN NUMERALS', ['', '', '', ''], [('I', '1', 'XL', '40'), ('V', '5', 'L', '50'), ('X', '10', 'XC', '90'), ('IV', '4', 'C', '100'), ('IX', '9', 'CD', '400'), ('XIV', '14', 'D', '500'), ('XIX', '19', 'CM', '900'), ('MMXXVI', '2026', 'M', '1000')])
w('@col')
tbl('BIG NUMBERS', ['10ⁿ', 'short (EN)', 'long (EU)'], [('6', 'million', 'million'), ('9', 'billion', 'milliard'), ('12', 'trillion', 'billion'), ('15', 'quadrillion', 'billiard'), ('18', 'quintillion', 'trillion')])
w('@endcols', '~ East Asia counts in 10⁴ steps: 万 10⁴ · 億 10⁸ · 兆 10¹². A0 = 1 m²; each A size has sides in ratio 1 : √2, so halving keeps the shape. 80 g/m² A4 sheet weighs 5 g.', '@see CV-00, LG-00', '')

# ------------------------------------------------------------------ torque, wire, threads
w('@page CV-13 | TORQUE · WIRE · THREADS | The engineer\'s drawer: what fits, what carries, how tight.', '@opt index=torque;AWG;wire gauge;metric threads;tap drill;newton')
tbl('FORCE & TORQUE', ['unit', '= SI', 'unit', '= SI'], [('1 lbf', g(4.4482216, 4) + ' N', '1 kgf', '9.806 65 N'), ('1 lbf·ft', g(1.3558179, 4) + ' N·m', '1 N·m', g(1 / 1.3558179, 4) + ' lbf·ft'), ('1 lbf·in', g(0.11298483, 4) + ' N·m', '1 kgf·m', '9.806 65 N·m')])
def awg_d(n): return 0.127 * 92 ** ((36 - n) / 39)
w('@cols')
tbl('AWG WIRE', ['AWG', 'Ø mm', 'mm²'], [(n, g(awg_d(n), 2), g(math.pi / 4 * awg_d(n) ** 2, 2)) for n in (0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30)], 'num')
w('@col')
tbl('ISO METRIC COARSE', ['thread', 'pitch', 'tap drill'], [(f'M{d}', g(p, 2), g(d - p, 1)) for d, p in ((2, .4), (2.5, .45), (3, .5), (4, .7), (5, .8), (6, 1.0), (8, 1.25), (10, 1.5), (12, 1.75), (14, 2.0), (16, 2.0), (20, 2.5), (24, 3.0))], 'num')
w('@endcols', '~ AWG: every 6 gauges halves the diameter; every 3 halves the area. Tap drill = diameter − pitch (≈ 75 % thread). Ampacity depends on insulation, bundling and code: look it up, do not guess.', '@see MA-16, NT-11', '')

# ------------------------------------------------------------------ time
w('@page CV-14 | TIME & CALENDAR | Seconds are defined by caesium; weeks by the Babylonians; weekdays by arithmetic.', '@opt index=time;calendar;leap year;day of week;ISO 8601;Unix time')
tbl('TIME UNITS', ['unit', 'seconds', 'unit', 'seconds'], [('1 min', '60', '1 day', '86 400'), ('1 h', '3 600', '1 week', '604 800'), ('1 year (365 d)', '31 536 000', '1 Julian year', '31 557 600'), ('1 tropical yr', '≈ 365.2422 d', '1 Gregorian yr', '365.2425 d')])
w('## LEAP YEARS', '> Divisible by 4 → leap; by 100 → not; by 400 → leap. 2000 was, 2100 will not be. 2028, 2032, 2036 are.')
w('[] DAY OF THE WEEK, IN YOUR HEAD (DOOMSDAY)',
  '> These dates fall on the same weekday every year: 4/4, 6/6, 8/8, 10/10, 12/12, 5/9, 9/5, 7/11, 11/7, last day of Feb, 3/14. **2026: Saturday. 2027: Sunday. 2028: Tuesday.** Each year +1 day, leap years +2. Count from the nearest doomsday.')
tbl('DOOMSDAY BY YEAR', ['year', 'day', 'year', 'day'], [(2024, 'Thu', 2029, 'Wed'), (2025, 'Fri', 2030, 'Thu'), (2026, 'Sat', 2031, 'Fri'), (2027, 'Sun', 2032, 'Sun'), (2028, 'Tue', 2033, 'Mon')])
w('## ISO 8601 & UNIX', '> Write dates **2026-12-08**, times **14:32Z** or **14:32+01:00**. Unix time counts seconds since 1970-01-01T00:00Z; signed 32-bit overflows at 2038-01-19T03:14:07Z.',
  '~ Week numbers (ISO): week 1 contains the year\'s first Thursday. UTC ≈ GMT; Zulu (Z) = UTC in aviation and the military. Time zones: WD-05.', '@see WD-05', '')
import re
MAP = {'CV-04b': 'CV-05', 'CV-05': 'CV-06', 'CV-06': 'CV-07', 'CV-07': 'CV-08', 'CV-08': 'CV-09', 'CV-09': 'CV-10', 'CV-12': 'CV-11', 'CV-13': 'CV-12', 'CV-14': 'CV-13'}
txt = '\n'.join(out) + '\n'
txt = re.sub(r'CV-(04b|05|06|07|08|09|12|13|14)\b', lambda m: MAP[m.group(0)], txt)
open(os.path.join(ROOT, 'content', 'cv.fm'), 'w').write(txt)
print('ok', sum(1 for l in out if l.startswith('@page')))
