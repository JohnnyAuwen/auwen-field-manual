"""Generate content/nt.fm. Sources: IANA registries (ports, special-purpose addresses), IETF RFCs, IEEE 802.3/802.11, TIA-568."""
import math, os, re, ipaddress
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = []
def w(*a): out.extend(a)
def esc(c): return str(c).replace(' | ', ' ¦ ')
def tbl(cap, hdr, rows, cls=None, right=()):
    if cap: w(f'|# {cap}')
    if cls: w(f'|. {cls}')
    if hdr and any(h.strip() for h in hdr): w('|h ' + ' | '.join(hdr))
    for r in rows: w('| ' + ' | '.join(('>' if i in right else '') + esc(c) for i, c in enumerate(r)))

w('@page NT-00 | NETWORK & IT | Bits, then wires, then addresses, then the commands that fix it at 3 a.m.', '@jp 網', '@opt kind=opener',
  '@opt joke=There are 10 kinds of people. You know the rest.', '@raw <div class="opener-num">NT</div>',
  'First principles: a computer only knows two states. Group eight of them into a byte, number the bytes, put a header on them and send them down a wire: that is networking. This section goes bits → sizes → cables → radio → addresses → ports → protocols → text encodings → the commands.')
rows = [(n, f'{n:X}', f'{n:04b}', f'{n:o}', n + 16, f'{n+16:X}', f'{n+16:05b}') for n in range(16)]
tbl('BASES 0–31', ['dec', 'hex', 'bin', 'oct', 'dec', 'hex', 'bin'], rows, 'mono', right=(0, 4))
w('~ Hex digit = 4 bits (a nibble); 2 hex digits = 1 byte. 0xFF = 255. Two\'s complement: −x = invert bits + 1.', '@see NT-01, MA-03', '')

w('@page NT-01 | DATA SIZES & TRANSFER TIMES | A gigabyte is either 10⁹ or 2³⁰ bytes, and the box says the smaller one.', '@opt index=data sizes;bytes;kibibyte;transfer time;bandwidth')
tbl('UNITS', ['SI (disks, networks)', 'bytes', 'IEC (RAM, OS)', 'bytes'], [('kB', '10³', 'KiB', '2¹⁰ = 1 024'), ('MB', '10⁶', 'MiB', '2²⁰ = 1 048 576'), ('GB', '10⁹', 'GiB', '2³⁰ ≈ 1.074 × 10⁹'),
    ('TB', '10¹²', 'TiB', '2⁴⁰ ≈ 1.100 × 10¹²'), ('PB', '10¹⁵', 'PiB', '2⁵⁰ ≈ 1.126 × 10¹⁵')])
w('~ Network speeds are in **bits** per second: 100 Mbit/s ≈ 12.5 MB/s. A "1 TB" disk shows as 931 GiB. b = bit, B = byte.')
sizes = [('1 MB', 1e6), ('25 MB photo set', 25e6), ('100 MB', 1e8), ('1 GB', 1e9), ('4.7 GB DVD', 4.7e9), ('25 GB', 25e9), ('100 GB', 1e11), ('1 TB', 1e12)]
speeds = [('1 Mb', 1e6), ('10 Mb', 1e7), ('50 Mb', 5e7), ('100 Mb', 1e8), ('500 Mb', 5e8), ('1 Gb', 1e9), ('10 Gb', 1e10)]
def fmt(t):
    if t < 1: return '< 1 s'
    if t < 60: return f'{t:.0f} s'
    if t < 3600: return f'{t/60:.0f} min'
    if t < 86400: return f'{t/3600:.1f} h'
    return f'{t/86400:.1f} d'
w('|# TRANSFER TIME AT FULL LINE RATE (REAL ≈ 80–90 %)', '|. num', '|h size ↓ / link → | ' + ' | '.join(s for s, _ in speeds))
for nm, b in sizes:
    w(f'| {nm} | ' + ' | '.join('>' + fmt(b * 8 / v) for _, v in speeds))
tbl('TYPICAL LINKS', ['link', 'down / up (typ.)'], [('4G LTE', '10–50 / 5–20 Mbit/s'), ('5G (sub-6)', '100–900 / 20–100 Mbit/s'), ('Starlink (2025–26)', '≈ 50–250 / 10–30 Mbit/s'), ('Wi-Fi 6 (real)', '300–1 000 Mbit/s'),
    ('Gigabit Ethernet', '≈ 940 Mbit/s TCP payload'), ('USB 2 · USB 3.2 Gen 1', '480 Mbit/s · 5 Gbit/s'), ('HDD · SATA SSD · NVMe', '≈ 150–250 MB/s · ≈ 550 MB/s · 3–7 GB/s')])
w('@see NT-00, NT-07', '')

w('@page NT-02 | IPv4 SUBNETS (CIDR) | Every prefix, one line each. Usable hosts = 2^(32 − n) − 2.', '@opt index=subnet;CIDR;netmask;IPv4;wildcard mask')
rows = []
for n in range(0, 33):
    net = ipaddress.IPv4Network(f'0.0.0.0/{n}')
    total = 2 ** (32 - n)
    hosts = total - 2 if n < 31 else (2 if n == 31 else 1)
    rows.append((f'/{n}', str(net.netmask), str(net.hostmask), f'{total:,}'.replace(',', '\u2009'), f'{hosts:,}'.replace(',', '\u2009')))
tbl('', ['prefix', 'netmask', 'wildcard', 'addresses', 'hosts'], rows, 'mono', right=(3, 4))
w('~ /31 point-to-point: 2 usable (RFC 3021). Block size = 256 − mask octet.', '@see NT-03', '')

w('@page NT-03 | SPECIAL ADDRESSES · IPv6 | The ranges that never route, the ones that mean "me", and the ones you should never see.', '@opt index=private IP;RFC 1918;IPv6;loopback;link-local;CGNAT;DNS resolvers')
tbl('IPv4 SPECIAL-PURPOSE (IANA)', ['range', 'use'], [('10.0.0.0/8', 'private (RFC 1918)'), ('172.16.0.0/12', 'private: 172.16–172.31'), ('192.168.0.0/16', 'private'), ('100.64.0.0/10', 'carrier-grade NAT (RFC 6598)'),
    ('127.0.0.0/8', 'loopback (127.0.0.1)'), ('169.254.0.0/16', 'link-local: DHCP failed'), ('224.0.0.0/4', 'multicast'), 
    ('255.255.255.255/32', 'limited broadcast'), ('192.0.2.0/24 etc.', 'documentation (RFC 5737)'), ('198.18.0.0/15', 'benchmarking')], 'code')
tbl('IPv6', ['prefix', 'use'], [('::1/128', 'loopback'), ('fe80::/10', 'link-local (every interface)'), ('fc00::/7 (fd00::/8)', 'unique local (private)'), ('2000::/3', 'global unicast'),
    ('ff00::/8', 'multicast (ff02::1 all nodes)'), ('2001:db8::/32', 'documentation'), ('64:ff9b::/96', 'NAT64'), ('/64', 'one LAN · /48 or /56 per site')], 'code')
tbl('PUBLIC DNS RESOLVERS', ['', 'IPv4', 'IPv6'], [('Cloudflare', '1.1.1.1 · 1.0.0.1', '2606:4700:4700::1111'), ('Google', '8.8.8.8 · 8.8.4.4', '2001:4860:4860::8888'), ('Quad9', '9.9.9.9', '2620:fe::fe')], 'code')
w('~ IPv6: 8 groups of 16 bits; drop leading zeros; one run of zero groups becomes ::.', '@see NT-02, NT-05', '')

ports = [(20, 'tcp', 'FTP data'), (21, 'tcp', 'FTP control'), (22, 'tcp', 'SSH, SCP, SFTP'), (23, 'tcp', 'Telnet (cleartext!)'), (25, 'tcp', 'SMTP relay'), (53, 'tcp/udp', 'DNS'),
         (67, 'udp', 'DHCP server'), (68, 'udp', 'DHCP client'), (69, 'udp', 'TFTP'), (80, 'tcp', 'HTTP'), (88, 'tcp/udp', 'Kerberos'), (110, 'tcp', 'POP3'), (123, 'udp', 'NTP'),
         (137, 'udp', 'NetBIOS name'), (143, 'tcp', 'IMAP'), (161, 'udp', 'SNMP (162 traps)'), (179, 'tcp', 'BGP'), (389, 'tcp/udp', 'LDAP'), (443, 'tcp/udp', 'HTTPS, HTTP/3 (QUIC)'),
         (445, 'tcp', 'SMB / CIFS'), (465, 'tcp', 'SMTP submission, TLS'), (500, 'udp', 'IPsec IKE'), (514, 'udp', 'syslog'), (587, 'tcp', 'SMTP submission'), (636, 'tcp', 'LDAPS'),
         (853, 'tcp', 'DNS over TLS'), (993, 'tcp', 'IMAPS'), (995, 'tcp', 'POP3S'), (1194, 'udp', 'OpenVPN'), (1433, 'tcp', 'MS SQL Server'), (1883, 'tcp', 'MQTT (8883 TLS)'),
         (3306, 'tcp', 'MySQL / MariaDB'), (3389, 'tcp', 'RDP'), (4500, 'udp', 'IPsec NAT-T'), (5060, 'tcp/udp', 'SIP (5061 TLS)'), (5353, 'udp', 'mDNS / Bonjour'), (5432, 'tcp', 'PostgreSQL'),
         (5900, 'tcp', 'VNC'), (6379, 'tcp', 'Redis'), (6443, 'tcp', 'Kubernetes API'), (8080, 'tcp', 'HTTP alternate'), (8443, 'tcp', 'HTTPS alternate'), (9100, 'tcp', 'raw printing (JetDirect)'),
         (27017, 'tcp', 'MongoDB'), (51820, 'udp', 'WireGuard (default)')]
w('@page NT-04 | PORTS | Well-known and worth knowing. 0–1023 system, 1024–49151 registered, above that ephemeral.', '@opt index=ports;TCP;UDP;SSH;HTTPS;DNS;RDP')
half = (len(ports) + 1) // 2
w('@cols')
tbl('', ['port', 'proto', 'service'], [(p, t, s) for p, t, s in ports[:half]], 'code', right=(0,))
w('@col')
tbl('', ['port', 'proto', 'service'], [(p, t, s) for p, t, s in ports[half:]], 'code', right=(0,))
w('@endcols', '~ Source: IANA Service Name and Transport Protocol Port Number Registry. WireGuard 51820 is a convention, not an IANA assignment.', '@see NT-05, NT-13', '')

w('@page NT-05 | HTTP & DNS | What the server said, and where the name pointed.', '@opt index=HTTP status codes;HTTP methods;DNS records;MX;CNAME;TXT')
codes = [('200', 'OK'), ('201', 'Created'), ('204', 'No Content'), ('206', 'Partial Content'), ('301', 'Moved Permanently'), ('302', 'Found (temporary)'), ('304', 'Not Modified'),
         ('307', 'Temporary Redirect (keep method)'), ('308', 'Permanent Redirect (keep method)'), ('400', 'Bad Request'), ('401', 'Unauthorized: log in'), ('403', 'Forbidden: logged in, still no'),
         ('404', 'Not Found'), ('405', 'Method Not Allowed'), ('408', 'Request Timeout'), ('409', 'Conflict'), ('410', 'Gone'), ('413', 'Content Too Large'), ('418', 'I\'m a teapot (RFC 2324)'),
         ('429', 'Too Many Requests'), ('500', 'Internal Server Error'), ('502', 'Bad Gateway'), ('503', 'Service Unavailable'), ('504', 'Gateway Timeout')]
w('@cols')
tbl('HTTP STATUS', ['code', 'meaning'], codes[:12], 'code')
w('@col')
tbl('', ['code', 'meaning'], codes[12:], 'code')
w('@endcols')
tbl('METHODS', ['method', 'safe', 'idempotent', 'use'], [('GET', 'yes', 'yes', 'read'), ('HEAD', 'yes', 'yes', 'headers only'), ('POST', 'no', 'no', 'create, act'), ('PUT', 'no', 'yes', 'replace'),
    ('PATCH', 'no', 'no', 'modify part'), ('DELETE', 'no', 'yes', 'remove'), ('OPTIONS', 'yes', 'yes', 'what is allowed (CORS)')], 'code')
tbl('DNS RECORDS', ['type', 'holds'], [('A · AAAA', 'IPv4 · IPv6 address'), ('CNAME', 'alias to another name (not at the zone apex)'), ('MX', 'mail server + priority (lower first)'), ('TXT', 'text: SPF, DKIM, DMARC, verification'),
    ('NS · SOA', 'authoritative servers · zone serial, timers'), ('PTR', 'reverse lookup (in-addr.arpa)'), ('SRV', 'service host + port'), ('CAA', 'which CAs may issue certificates')], 'code')
w('@see NT-04, NT-13', '')

w('@page NT-06 | LAYERS, PACKETS, MTU | Where a problem lives tells you who to blame.', '@opt index=OSI model;TCP/IP;MTU;TCP handshake;packet headers')
tbl('OSI ↔ TCP/IP', ['#', 'OSI', 'unit', 'examples', 'TCP/IP'], [('7', 'application', 'data', 'HTTP, DNS, SSH, SMTP', 'application'), ('6', 'presentation', '', 'TLS, encodings', ''), ('5', 'session', '', 'sockets, RPC', ''),
    ('4', 'transport', 'segment', 'TCP, UDP, QUIC', 'transport'), ('3', 'network', 'packet', 'IPv4, IPv6, ICMP', 'internet'), ('2', 'data link', 'frame', 'Ethernet, Wi-Fi, ARP, VLAN', 'link'), ('1', 'physical', 'bit', 'copper, fibre, radio', '')])
w('~ Mnemonic (1→7): **P**lease **D**o **N**ot **T**hrow **S**ausage **P**izza **A**way.')
tbl('SIZES', ['thing', 'bytes'], [('Ethernet MTU (payload)', '1 500'), ('Ethernet frame max (+ header, FCS)', '1 518 (1 522 with VLAN tag)'), ('jumbo frame (typical)', '9 000'), ('PPPoE MTU', '1 492'),
    ('IPv6 minimum MTU', '1 280'), ('IPv4 header · IPv6 header', '20–60 · 40'), ('TCP header · UDP header', '20–60 · 8'), ('TCP MSS on Ethernet', '1 460 (IPv4) · 1 440 (IPv6)')], 'code', right=(1,))
tbl('TCP', ['', ''], [('handshake', 'SYN → SYN-ACK → ACK'), ('close', 'FIN → ACK, FIN → ACK (or RST)'), ('flags', 'SYN ACK FIN RST PSH URG (+ ECE CWR)'), ('states to know', 'LISTEN, ESTABLISHED, TIME_WAIT, CLOSE_WAIT')], 'code')
w('~ ICMP "fragmentation needed" blocked by a firewall = black-hole MTU: small pages load, big ones hang. Test: ping -M do -s 1472 (Linux) / ping -f -l 1472 (Windows).', '@see NT-07, NT-13', '')

w('@page NT-07 | CABLES & CONNECTORS | Twisted pairs, fibre, USB, and the console port you forgot existed.', '@opt index=Ethernet;RJ45;T568B;Cat6;PoE;fibre;USB;serial console')
pins = [(1, 'white/green', 'white/orange', 'TX+'), (2, 'green', 'orange', 'TX−'), (3, 'white/orange', 'white/green', 'RX+'), (4, 'blue', 'blue', '(1G)'), (5, 'white/blue', 'white/blue', '(1G)'),
        (6, 'orange', 'green', 'RX−'), (7, 'white/brown', 'white/brown', '(1G)'), (8, 'brown', 'brown', '(1G)')]
tbl('RJ45 PINOUT (CLIP DOWN, PINS AWAY, PIN 1 LEFT)', ['pin', 'T568A', 'T568B', '10/100'], pins, 'mono')
w('~ Same standard both ends = straight-through (normal). A one end + B other = crossover (rarely needed: Auto-MDI-X). T568B is more common in the US; both work equally.')
tbl('TWISTED PAIR', ['category', 'max speed', 'max length'], [('Cat 5e', '1 Gbit/s (2.5G)', '100 m'), ('Cat 6', '10 Gbit/s', '≈ 37–55 m at 10G; 100 m at 1G'), ('Cat 6A', '10 Gbit/s', '100 m'), ('Cat 8', '25/40 Gbit/s', '30 m')])
tbl('POWER OVER ETHERNET', ['standard', 'at the switch', 'at the device'], [('802.3af (PoE)', '15.4 W', '12.95 W'), ('802.3at (PoE+)', '30 W', '25.5 W'), ('802.3bt type 3', '60 W', '51 W'), ('802.3bt type 4', '90 W', '71 W')], right=(1, 2))
tbl('OTHER LINKS', ['', ''], [('fibre', 'OS2 single-mode (yellow): km · OM3/OM4 multimode (aqua): 300–400 m at 10G'), ('USB', '2.0 480 Mbit/s · 3.2 Gen 1/2/2×2: 5/10/20 · USB4: 40/80 Gbit/s'),
    ('serial console', '9600 8N1, no flow control (Cisco default); RJ45 "rollover" or USB-C')])
w('@see NT-06, NT-08', '')

w('@page NT-08 | WI-FI | Channels, generations, and why 1, 6 and 11.', '@opt index=Wi-Fi;802.11;channels;2.4 GHz;5 GHz;6 GHz;DFS')
gens = [('Wi-Fi 4', '802.11n', '2009', '2.4 / 5', '600 Mbit/s'), ('Wi-Fi 5', '802.11ac', '2013', '5', '6.9 Gbit/s'), ('Wi-Fi 6', '802.11ax', '2019', '2.4 / 5', '9.6 Gbit/s'),
        ('Wi-Fi 6E', '802.11ax', '2020', '+ 6', '9.6 Gbit/s'), ('Wi-Fi 7', '802.11be', '2024', '2.4 / 5 / 6', '46 Gbit/s')]
tbl('GENERATIONS (MAX PHY RATE)', ['name', 'IEEE', 'year', 'GHz', 'max'], gens)
w('@cols')
tbl('2.4 GHz', ['ch', 'MHz'], [(c, 2412 + 5 * (c - 1) if c < 14 else 2484) for c in range(1, 15)], 'code', right=(0, 1))
w('@col')
c5 = [36, 40, 44, 48, 52, 56, 60, 64, 100, 112, 120, 128, 136, 144, 149, 153, 157, 161, 165]
tbl('5 GHz (SELECTED)', ['ch', 'MHz', 'note'], [(c, 5000 + 5 * c, 'DFS' if 52 <= c <= 144 else '') for c in c5], 'code', right=(0, 1))
w('@endcols', '~ 2.4 GHz channels are 5 MHz apart but 20 MHz wide: only **1, 6, 11** do not overlap (ch 14: Japan, 802.11b only). DFS channels must vacate for radar. 6 GHz: ch = (MHz − 5 950)/5; preferred 20 MHz channels 1, 5, 9 … 233. Allowed channels vary by country.', '@see NT-07, MA-14', '')

w('@page NT-09 | ASCII | Seven bits that still run the world. Printable characters 32–126.', '@opt index=ASCII;control characters;character codes')
ctrl = [(0, 'NUL', '\\0'), (7, 'BEL', '\\a'), (8, 'BS', '\\b'), (9, 'TAB', '\\t'), (10, 'LF', '\\n'), (13, 'CR', '\\r'), (27, 'ESC', '\\e'), (127, 'DEL', '')]
def ch(n): return 'SP' if n == 32 else chr(n)
cols = 4; per = (95 + cols - 1) // cols
w('|# PRINTABLE (DEC · HEX · CHAR)', '|. mono ascii')
w('|h ' + ' | '.join(['dec', 'hx', 'ch'] * cols))
for r in range(per):
    cells = []
    for c in range(cols):
        n = 32 + r + c * per
        if n <= 126: cells += ['>' + str(n), f'{n:02X}', esc(ch(n))]
        else: cells += ['', '', '']
    w('| ' + ' | '.join(cells))
tbl('CONTROL CODES', ['dec', 'name', 'escape', 'dec', 'name', 'escape'], [ctrl[i] + ctrl[i + 4] for i in range(4)], 'code')
w('~ Ctrl + letter = letter code − 64 (Ctrl-C = 3 ETX, Ctrl-D = 4 EOT, Ctrl-[ = ESC). Case bit: A 0x41, a 0x61 (± 0x20). Digit value = code − 48. Line endings: Unix LF, Windows CR LF, old Mac CR.', '@see NT-10', '')

w('@page NT-10 | UTF-8 · BASE64 · ESCAPES | How text becomes bytes, and how bytes travel as text.', '@opt index=UTF-8;Unicode;Base64;URL encoding;percent-encoding;HTML entities')
tbl('UTF-8 BYTE LAYOUT', ['code points', 'bytes', 'pattern'], [('U+0000–007F', '1', '0xxxxxxx'), ('U+0080–07FF', '2', '110xxxxx 10xxxxxx'), ('U+0800–FFFF', '3', '1110xxxx 10xxxxxx 10xxxxxx'),
    ('U+10000–10FFFF', '4', '11110xxx 10xxxxxx ×3')], 'code')
ex = [('A', 'A'), ('é', 'é'), ('€', '€'), ('語', '語'), ('😀', '😀')]
tbl('EXAMPLES', ['char', 'code point', 'UTF-8 bytes'], [(n, f'U+{ord(c):04X}', ' '.join(f'{b:02X}' for b in c.encode())) for n, c in ex[:4]] + [('emoji (U+1F600)', 'U+1F600', ' '.join(f'{b:02X}' for b in '😀'.encode()))], 'code')
w('~ BOM: EF BB BF (avoid in UTF-8). UTF-16 uses surrogate pairs above U+FFFF. "Mojibake" like Ã© = UTF-8 read as Latin-1.')
tbl('BASE64', ['value', 'chars'], [('0–25', 'A–Z'), ('26–51', 'a–z'), ('52–61', '0–9'), ('62 · 63', '+ / (URL-safe: - _)'), ('pad', '= : 3 bytes → 4 chars (+33 %)')], 'code')
tbl('PERCENT (URL) & HTML', ['char', 'URL', 'HTML'], [('space', '%20 (or + in forms)', '&nbsp; (non-breaking)'), ('&', '%26', '&amp;'), ('<  >', '%3C %3E', '&lt; &gt;'), ('"  \'', '%22 %27', '&quot; &#39;'),
    ('#  %', '%23 %25', ''), ('/  ?  =', '%2F %3F %3D', '')], 'code')
w('@see NT-09', '')

w('@page NT-11 | SHELL: LINUX & macOS | The forty commands that cover 90 % of a bad night.', '@opt index=Linux;shell;bash;commands;chmod;permissions;tar;grep;find')
cmds = [('ls -la', 'list all, long'), ('cd - · pwd', 'back · where am I'), ('cp -r · mv · rm -r', 'copy, move, delete'), ('mkdir -p a/b/c', 'make nested dirs'), ('less · head -n 20 · tail -f', 'read, follow log'),
        ('grep -rni "text" .', 'search recursive'), ('find . -name "*.log" -mtime -1', 'find by name/age'), ('du -sh * · df -h', 'space used · free'), ('ps aux · top · htop', 'processes'),
        ('kill PID · kill -9 PID', 'stop · force stop'), ('chmod 644 · chmod +x', 'permissions'), ('chown user:group f', 'owner'), ('sudo !!', 'rerun last as root'), ('history · Ctrl-R', 'past commands'),
        ('tar czf a.tgz dir', 'pack + gzip'), ('tar xzf a.tgz', 'unpack'), ('zip -r a.zip dir · unzip', 'zip'), ('ssh user@host', 'remote shell'), ('scp f user@host:/path', 'copy over SSH'),
        ('rsync -avP src/ dst/', 'sync, resumable'), ('curl -O URL · wget URL', 'download'), ('systemctl status svc', 'service state'), ('journalctl -u svc -f', 'service log'),
        ('ip a · ip r', 'addresses · routes'), ('ss -tulpn', 'listening ports'), ('uname -a · lsb_release -a', 'kernel · distro'), ('free -h · uptime', 'RAM · load'), ('lsblk · mount', 'disks'),
        ('cmd > f · >> f · 2>&1', 'redirect, append, stderr'), ('a | b · a && b · a ; b', 'pipe · if ok · then'), ('man cmd · cmd --help', 'manual')]
tbl('', ['command', 'does'], cmds, 'mono')
w('@cols')
tbl('chmod OCTAL', ['n', 'rwx'], [(7, 'rwx'), (6, 'rw-'), (5, 'r-x'), (4, 'r--'), (0, '---')], 'code')
w('@col')
tbl('COMMON', ['mode', 'for'], [('644', 'files'), ('755', 'dirs, scripts'), ('600', 'SSH private key'), ('700', '~/.ssh')], 'code')
w('@endcols', '@see NT-12, NT-13', '')

w('@page NT-12 | REGEX · GIT · SSH KEYS | Patterns, history and identity.', '@opt index=regex;regular expressions;git;ssh-keygen;SSH keys')
tbl('REGULAR EXPRESSIONS', ['pattern', 'matches'], [('.', 'any char except newline'), ('\\d \\w \\s', 'digit · word char · whitespace (\\D \\W \\S = not)'), ('[abc] [^abc] [a-z]', 'set · not in set · range'),
    ('^ $ \\b', 'start · end · word boundary'), ('* + ?', '0+ · 1+ · 0 or 1 (add ? for lazy)'), ('{3} {2,5}', 'exactly 3 · 2 to 5'), ('(…) (?:…) \\1', 'group · non-capturing · backreference'),
    ('a|b', 'a or b'), ('(?=…) (?!…)', 'lookahead · negative lookahead'), ('\\. \\* \\\\', 'escape a special char')], 'code')
w('~ Email-ish: ^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$ · IPv4-ish: \\b(\\d{1,3}\\.){3}\\d{1,3}\\b · ISO date: \\d{4}-\\d{2}-\\d{2}')
tbl('GIT', ['command', 'does'], [('git clone URL', 'copy a repo'), ('git status · git diff', 'what changed'), ('git add -p · git commit -m "…"', 'stage hunks · record'), ('git switch -c name', 'new branch'),
    ('git pull --rebase · git push', 'sync'), ('git log --oneline --graph', 'history'), ('git stash · git stash pop', 'shelve work'), ('git restore file', 'discard local edits'), ('git reflog', 'find "lost" commits'),
    ('git revert SHA', 'undo safely (new commit)')], 'code')
tbl('SSH KEYS', ['command', 'does'], [('ssh-keygen -t ed25519 -C "me"', 'new key pair'), ('ssh-copy-id user@host', 'install public key'), ('ssh -L 8080:localhost:80 host', 'local port forward'),
    ('~/.ssh/config: Host x / HostName / User', 'shortcuts')], 'code')
w('@see NT-11', '')

w('@page NT-13 | TROUBLESHOOTING LADDER | Bottom up. Stop at the first rung that fails.', '@opt index=troubleshooting;ping;traceroute;DNS;ipconfig;nslookup;network down')
tbl('', ['#', 'check', 'Linux / macOS', 'Windows'], [('1', 'link lights, cable, Wi-Fi joined?', '`ip link` · `networksetup`', '`netsh wlan show interfaces`'), ('2', 'got an address? (169.254 = no DHCP)', '`ip a` · `ifconfig`', '`ipconfig /all`'), ('3', 'reach the gateway', '`ip r → ping 192.168.x.1`', '`ping <gateway>`'), ('4', 'reach the internet by IP', '`ping 1.1.1.1`', '`ping 1.1.1.1`'), ('5', 'DNS resolves?', '`dig example.com` · `nslookup`', '`nslookup example.com`'), ('6', 'path / where it dies', '`traceroute` · `mtr`', '`tracert` · `pathping`'), ('7', 'port open?', '`nc -zv host 443`', '`Test-NetConnection host -Port 443`'), ('8', 'the app itself', '`curl -v https://host`', '`curl.exe -v https://host`'), ('↺', 'renew / flush', '`sudo dhclient -r && sudo dhclient`', '`ipconfig /release /renew /flushdns`')], 'cond')
w('## THE CLASSICS', '> **IP works, names fail:** DNS → set 1.1.1.1. **Some sites hang:** MTU (NT-06). **Works wired, not Wi-Fi:** channel/interference (NT-08). **Everything slow at 8 p.m.:** your neighbours are streaming. **It was working yesterday:** something changed; find it. **Nothing at all:** turn it off and on again; it works for a reason (state is reset).',
  '? Have you tried turning it off and on again? It is not a joke; it is cache invalidation by other means.', '@see NT-03, NT-04, NT-06', '')
open(os.path.join(ROOT, 'content', 'nt.fm'), 'w').write('\n'.join(out) + '\n')
print('ok', sum(1 for l in out if l.startswith('@page')))
