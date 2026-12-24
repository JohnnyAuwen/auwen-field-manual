"""NV-12: full-moon dates 2027–2040 and day length by latitude, computed with PyEphem (VSOP87/ELP; ±1 min)."""
import ephem, datetime, math
from zoneinfo import ZoneInfo
M = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
rows = ['|h year | ' + ' | '.join(M)]
for y in range(2027, 2041):
    cells = {m: [] for m in range(1, 13)}
    d = ephem.Date(f'{y}/1/1')
    while True:
        d = ephem.next_full_moon(d)
        t = d.datetime()
        if t.year > y: break
        cells[t.month].append(t)
    out = []
    for m in range(1, 13):
        ds = cells[m]
        out.append(' '.join((f'**{t.day}**' if i == 1 else str(t.day)) for i, t in enumerate(ds)))   # 2nd full moon in a month (blue moon) bold
    rows.append(f'| {y} | ' + ' | '.join(out))
fm = '\n'.join(rows)
# eclipses: next total solar eclipses are well known; skip (not computed here)
# day length (hours) on the 21st of each month at latitudes
lats = [0, 10, 20, 30, 40, 50, 60, 70]
drow = ['|h lat N | ' + ' | '.join(M)]
for la in lats:
    o = ephem.Observer(); o.lat = str(la); o.lon = '0'; o.pressure = 0; o.horizon = '-0:34'
    vals = []
    for m in range(1, 13):
        o.date = f'2027/{m}/21 12:00'
        s = ephem.Sun()
        try:
            r = o.previous_rising(s); st = o.next_setting(s)
            h = (st - r) * 24
            vals.append(f'{int(h)}:{int(round((h % 1) * 60)) % 60:02d}' if round((h % 1) * 60) < 60 else f'{int(h) + 1}:00')
        except ephem.AlwaysUpError: vals.append('24:00')
        except ephem.NeverUpError: vals.append('0:00')
    drow.append(f'| {la}° | ' + ' | '.join(vals))
dl = '\n'.join(drow)
open('qa/sky_moon.fm', 'w').write(fm); open('qa/sky_day.fm', 'w').write(dl)
print(fm[:400]); print(dl)
