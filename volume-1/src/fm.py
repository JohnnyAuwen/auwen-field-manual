"""Parser for .fm page source (AUWEN field-manual markup).

  @page CODE | TITLE | kicker            starts a page (one physical page)
  @jp 救急                                optional Japanese title gloss
  @see EM-04, EM-07                       footer cross-references
  @fig name key=val ...                   diagram from figs.py
  @raw <html>                             raw HTML line
  @cols / @col / @endcols                 two-column block
  ## HEADING   then '> ' lines            key box (light)
  !! HEADING   then '> ' lines            WARNING box (red)
  [] HEADING   then '> ' lines            outlined box
  == HEADING   then '> ' lines            formula box
  1. text                                 numbered step
  - text                                  bullet
  |h a | b | c                            table header ; '| a | b' rows ; '|# caption'
  ~ text                                  small gray note
  ? text                                  quip (the grin)
  plain text                              paragraph
Inline: **bold**  *italic*  `mono`  {r:red text}  {g:gray}  {n:no-break}
"""
import re, html

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<i>\1</i>', s)
    s = re.sub(r'`(.+?)`', r'<code>\1</code>', s)
    s = re.sub(r'\{r:(.+?)\}', r'<span class="r">\1</span>', s)
    s = re.sub(r'\{g:(.+?)\}', r'<span class="g">\1</span>', s)
    s = re.sub(r'\{n:(.+?)\}', r'<span style="white-space:nowrap">\1</span>', s)
    s = re.sub(r'\{jp:(.+?)\}', r'<span lang="ja">\1</span>', s)
    return s

def parse(text):
    pages, cur = [], None
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith('@page '):
            parts = [p.strip() for p in line[6:].split('|')]
            parts += [''] * (3 - len(parts))
            cur = dict(code=parts[0], title=parts[1], kick=parts[2], lines=[], see=[], jp='', opts={})
            pages.append(cur); continue
        if cur is None:
            continue
        if line.startswith('@see '):
            cur['see'] = [x.strip() for x in line[5:].split(',') if x.strip()]; continue
        if line.startswith('@jp '):
            cur['jp'] = line[4:].strip(); continue
        if line.startswith('@opt '):
            k, _, v = line[5:].partition('='); cur['opts'][k.strip()] = v.strip(); continue
        cur['lines'].append(line)
    return pages

def render_body(lines, figs=None):
    out, i, n = [], 0, len(lines)
    def flush_list(tag, cls, items):
        out.append(f'<{tag} class="{cls}">' + ''.join(f'<li>{inline(x)}</li>' for x in items) + f'</{tag}>')
    while i < n:
        l = lines[i]
        if not l.strip():
            i += 1; continue
        if l.startswith('@raw '):
            out.append(l[5:]); i += 1; continue
        if l.startswith('@fig '):
            parts = l[5:].split()
            name, kw = parts[0], dict(p.split('=', 1) for p in parts[1:] if '=' in p)
            out.append(figs(name, **kw)); i += 1; continue
        if l.strip() == '@cols':
            out.append('<div class="cols2"><div>'); i += 1; continue
        if l.strip() == '@cols3':
            out.append('<div class="cols2 c3"><div>'); i += 1; continue
        if l.strip() == '@col':
            out.append('</div><div>'); i += 1; continue
        if l.strip() == '@endcols':
            out.append('</div></div>'); i += 1; continue
        if l.startswith('### '):
            out.append(f'<p class="sub">{inline(l[4:].strip())}</p>'); i += 1; continue
        m = re.match(r'^(##|!!|\[\]|==) ?(.*)$', l)
        if m:
            kind = {'##': 'key', '!!': 'warn', '[]': 'plain', '==': 'formula'}[m.group(1)]
            head = m.group(2).strip()
            body, i = [], i + 1
            while i < n and lines[i].startswith('>'):
                body.append(lines[i][1:].strip()); i += 1
            inner = []
            for b in body:
                if re.match(r'^\d+\. ', b): inner.append(('ol', b.split('. ', 1)[1]))
                elif b.startswith('- '): inner.append(('ul', b[2:]))
                else: inner.append(('p', b))
            h = f'<span class="bh">{inline(head)}</span>' if head else ''
            buf, j = [], 0
            while j < len(inner):
                t, v = inner[j]
                if t in ('ol', 'ul'):
                    items = []
                    while j < len(inner) and inner[j][0] == t:
                        items.append(inner[j][1]); j += 1
                    buf.append(f'<{t} class="{"steps" if t=="ol" else "dots"}">' + ''.join(f'<li>{inline(x)}</li>' for x in items) + f'</{t}>')
                else:
                    buf.append(f'<p>{inline(v)}</p>' if kind != 'formula' else f'<div>{inline(v)}</div>'); j += 1
            out.append(f'<div class="box {kind}">{h}{"".join(buf)}</div>'); continue
        if re.match(r'^\d+\. ', l):
            items = []
            while i < n and re.match(r'^\d+\. ', lines[i]):
                items.append(lines[i].split('. ', 1)[1]); i += 1
            flush_list('ol', 'steps', items); continue
        if l.startswith('- '):
            items = []
            while i < n and lines[i].startswith('- '):
                items.append(lines[i][2:]); i += 1
            flush_list('ul', 'dots', items); continue
        if l.startswith('|'):
            rows, cap, cls = [], '', ''
            while i < n and lines[i].startswith('|'):
                if lines[i].startswith('|#') and any(not r.startswith(('|#','|.')) for r in rows):
                    break
                rows.append(lines[i]); i += 1
            h = ['<table>']
            body_rows = []
            for r in rows:
                if r.startswith('|#'):
                    cap = r[2:].strip(); continue
                if r.startswith('|.'):
                    cls = r[2:].strip(); continue
                cells = [c.strip() for c in r[2:].split(' | ')] if not r.startswith('|h') else [c.strip() for c in r[2:].split(' | ')]
                body_rows.append((r.startswith('|h'), cells))
            if not body_rows:
                if cap: out.append(f'<p class="sub">{inline(cap)}</p>')
                continue
            ncol = max(len(c) for _, c in body_rows)
            h = [f'<table class="{cls}">' + (f'<caption>{inline(cap)}</caption>' if cap else '')]
            for is_h, cells in body_rows:
                tag = 'th' if is_h else 'td'
                tds = []
                for k, c in enumerate(cells):
                    attrs = ''
                    if c.startswith('>'): attrs = ' class="n"'; c = c[1:].strip()
                    if c.startswith('!'): attrs = ' class="hl"'; c = c[1:].strip()
                    span = ''
                    if k == len(cells) - 1 and len(cells) < ncol: span = f' colspan="{ncol - len(cells) + 1}"'
                    tds.append(f'<{tag}{attrs}{span}>{inline(c)}</{tag}>')
                h.append('<tr>' + ''.join(tds) + '</tr>')
            h.append('</table>'); out.append(''.join(h)); continue
        if l.startswith('~ '):
            out.append(f'<p class="note">{inline(l[2:])}</p>'); i += 1; continue
        if l.startswith('? '):
            out.append(f'<p class="quip">{inline(l[2:])}</p>'); i += 1; continue
        out.append(f'<p>{inline(l)}</p>'); i += 1
    return '\n'.join(out)
