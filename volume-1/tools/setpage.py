"""Replace one @page block in content/<sec>.fm with text from stdin. Usage: setpage.py CODE < block"""
import sys, re, os
code = sys.argv[1]; sec = code.split('-')[0].lower()
fn = os.path.join(os.path.dirname(__file__), '..', 'content', f'{sec}.fm')
s = open(fn, encoding='utf-8').read(); new = sys.stdin.read().strip('\n') + '\n'
m = re.search(r'^@page ' + re.escape(code) + r' \|.*?(?=^@page |\Z)', s, flags=re.S | re.M)
if m: s = s[:m.start()] + new + ('\n' if m.end() < len(s) else '') + s[m.end():]
else: s = s.rstrip('\n') + '\n\n' + new
open(fn, 'w', encoding='utf-8').write(s)
