#!/usr/bin/env python3
"""An eye test for AI. It shows rings with a gap, smaller and smaller, and asks where the gap is.

  python3 eyechart.py --claude opus             Claude Code (uses your login)
  python3 eyechart.py --codex                   Codex CLI (uses your login; add a model name if you like)
  python3 eyechart.py --url http://localhost:11434/v1 --model NAME      any OpenAI-compatible server with a model
                                                that reads images; the key, if it needs one, is read from OPENAI_API_KEY
  python3 eyechart.py --me                      test yourself: writes eyechart-me.png and asks you

  --charts 1    use 1 chart instead of 3: faster, but less steady. Each chart is one request
  --seed 7      the same charts again
  --keep DIR    also save the charts and the answers there
  --json FILE   save the result
"""
import base64, http.client, json, math, os, random, re, shutil, struct, subprocess, sys, tempfile, urllib.error, urllib.request, zlib
SIZES = [80, 50, 32, 21, 16, 13, 10, 8, 6, 5, 4, 3]  # width of the ring in pixels; the gap is a fifth of it
SIDE, COLS, LIMIT = 1024, 8, 600
ROWS = 'ABCDEFGHIJKL'
MINE = 'eyechart-me.png'
WAYS = dict(R=0, U=90, L=180, D=270)
# If the picture were 30 cm wide and you looked at it from 50 cm, one pixel would be this many minutes of arc.
ARC = math.degrees(math.atan(0.30 / SIDE / 0.50)) * 60
ASK = f'''The picture is an eye chart with {len(SIZES)} rows, A to {ROWS[len(SIZES) - 1]}. Each row has {COLS} rings. Every ring has one gap, on the right (R), left (L), top (U) or bottom (D). The rings get smaller from row to row.
Look at the picture yourself. Do not write a program. For every ring, say where the gap is. If you cannot see it, guess.
Answer with {len(SIZES)} lines and nothing else, from left to right, like this:
A: R L U D R L U D'''

def png(px):
    raw = b''.join(b'\0' + bytes(r) for r in px)
    part = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    return b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', len(px[0]), len(px), 8, 0, 0, 0, 0)) + part(b'IDAT', zlib.compress(raw, 9)) + part(b'IEND', b'')

FONT = dict(A='0110 1001 1001 1111 1001 1001', B='1110 1001 1110 1001 1001 1110', C='0111 1000 1000 1000 1000 0111', D='1110 1001 1001 1001 1001 1110', E='1111 1000 1110 1000 1000 1111', F='1111 1000 1110 1000 1000 1000', G='0111 1000 1011 1001 1001 0111', H='1001 1001 1111 1001 1001 1001', I='1110 0100 0100 0100 0100 1110', J='0011 0001 0001 0001 1001 0110', K='1001 1010 1100 1100 1010 1001', L='1000 1000 1000 1000 1000 1111')

def chart(rng):
    """(PNG, the right answers)"""
    px = [bytearray([255]) * SIDE for _ in range(SIDE)]; key = []; cw, ch = (SIDE - 74) / COLS, SIDE / len(SIZES)
    for r, d in enumerate(SIZES):
        cy = ch * (r + .5); row = [rng.choice('RLUD') for _ in range(COLS)]; key.append(row)
        for j, line in enumerate(FONT[ROWS[r]].split()):
            for i, bit in enumerate(line):
                if bit == '1':
                    for y in range(5):
                        for x in range(5): px[int(cy) - 15 + j * 5 + y][18 + i * 5 + x] = 0
        for c, way in enumerate(row):
            # a ring does not sit exactly on the pixel grid, so that no direction is easier
            cx, y0 = 64 + cw * (c + .5) + rng.uniform(-.5, .5), cy + rng.uniform(-.5, .5); R = d / 2; n = 8 if d < 30 else 4
            a = math.radians(WAYS[way]); dx, dy = round(math.cos(a)), -round(math.sin(a))
            for y in range(int(y0 - R) - 1, int(y0 + R) + 2):
                for x in range(int(cx - R) - 1, int(cx + R) + 2):
                    if not R * .6 - 1 < math.hypot(x + .5 - cx, y + .5 - y0) < R + 1: continue  # no ink here
                    ink = 0
                    for sy in range(n):
                        for sx in range(n):
                            u, v = x + (sx + .5) / n - cx, y + (sy + .5) / n - y0; q = math.hypot(u, v)
                            ink += R * .6 <= q <= R and not (u * dx + v * dy > 0 and abs(u * dy - v * dx) < d / 10)
                    if ink: px[y][x] = min(px[y][x], round(255 * (1 - ink / n / n)))
    return png(px), key

def key_(): return (os.environ.get('OPENAI_API_KEY') or '').strip()
def hide(x): return re.sub(r'\b(?:sk|gsk)[-_][\w-]{8,}', '***', x.replace(key_(), '***') if key_() else x)

def cli(cmd, text, env={}):
    exe = shutil.which(cmd[0])
    if not exe: raise ValueError(f'{cmd[0]} is not installed')
    with tempfile.TemporaryDirectory(prefix='eyechart-') as d:
        try: p = subprocess.run([exe] + cmd[1:], input=text, cwd=d, env=dict(os.environ, **env), stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding='utf-8', errors='replace', timeout=LIMIT)
        except subprocess.TimeoutExpired: raise ValueError(f'no answer after {LIMIT} seconds')
    if p.returncode: raise ValueError(((p.stderr or p.stdout).strip().split('\n') or ['failed'])[-1])
    return p.stdout, p.stderr

def ask(o, pic, path):
    """(answer, name of the model)"""
    b64 = base64.b64encode(pic).decode()
    if o['kind'] == 'claude':
        msg = json.dumps(dict(type='user', message=dict(role='user', content=[dict(type='image', source=dict(type='base64', media_type='image/png', data=b64)), dict(type='text', text=ASK)])))
        out, _ = cli(['claude', '-p', '--model', o['model'], '--tools', '', '--system-prompt', 'You take an eye test.', '--strict-mcp-config', '--setting-sources', '', '--no-session-persistence', '--input-format', 'stream-json', '--output-format', 'stream-json', '--verbose'], msg + '\n', dict(CLAUDE_CODE_DISABLE_CLAUDE_MDS='1', CLAUDE_CODE_DISABLE_AUTO_MEMORY='1'))
        for l in out.split('\n'):
            try: j = json.loads(l)
            except ValueError: continue
            if isinstance(j, dict) and j.get('type') == 'result':
                if j.get('is_error'): raise ValueError(str(j.get('result')))
                used = list(j.get('modelUsage') or {}); return str(j.get('result') or ''), ', '.join([u for u in used if o['model'] in u] or used) or o['model']
        raise ValueError('Claude Code gave no result')
    if o['kind'] == 'codex':
        out, err = cli(['codex', 'exec', '--skip-git-repo-check', '--ephemeral', '--ignore-user-config', '-s', 'read-only', '-c', 'features.shell_tool=false', '-c', 'features.code_mode_host=false', '-c', 'web_search="disabled"'] + (['-m', o['model']] if o['model'] else []) + ['-i', os.path.abspath(path), '-'], ASK)
        m = re.search(r'^model: *(\S+)', err, re.M); return out, m.group(1) if m else o['model'] or 'codex'
    head = {'Content-Type': 'application/json', 'User-Agent': 'ai-eyechart'}
    if key_(): head['Authorization'] = 'Bearer ' + key_()
    body = dict(model=o['model'], messages=[dict(role='user', content=[dict(type='image_url', image_url=dict(url='data:image/png;base64,' + b64)), dict(type='text', text=ASK)])])
    try:
        with urllib.request.urlopen(urllib.request.Request(o['url'].rstrip('/') + '/chat/completions', json.dumps(body).encode(), head), timeout=LIMIT) as r: return str(json.loads(r.read())['choices'][0]['message']['content'] or ''), o['model']
    except urllib.error.HTTPError as e: raise ValueError(f'HTTP {e.code} ' + e.read(20000).decode('utf-8', 'replace'))
    except http.client.HTTPException as e: raise ValueError(f'{type(e).__name__} {e}')
    except json.JSONDecodeError: raise ValueError('the server did not send JSON. Does the URL end with /v1?')
    except (KeyError, IndexError, TypeError, AttributeError): raise ValueError('the server sent an answer without a message')

def ways(t):
    """The 8 directions in a piece of text, or None. A ? is an answer too, a wrong one."""
    t = re.sub(r'\([^()]{2,}\)', ' ', t.upper()).translate(str.maketrans('→←↑↓？', 'RLUD?'))
    w = re.findall(r'\b(?:RIGHT|LEFT|UP|TOP|DOWN|BOTTOM|[RLUD])\b|\?', t)
    if len(w) != COLS and not re.search(r'[^RLUD?\W\d_]', t): w = re.findall('[RLUD?]', t)
    return [dict(TOP='U', BOTTOM='D').get(x, x[0]) for x in w] if len(w) == COLS else None

def read(answer):
    """[directions of row A, of row B, ...]. An answer without all the rows is an error, not a bad eye."""
    t = re.sub(r'<think>.*?</think>', '', answer, flags=re.S).split('</think>')[-1]
    row = f'[A-{ROWS[len(SIZES) - 1]}]'  # "A:" anywhere, "A)" or "| A |" only at the start of a line, because R L U D. can end one
    m = list(re.finditer(rf'(?<![A-Z])({row})["*_`]*\s*[:=]|^[\W\d]*(?:ROW\s+|LINE\s+)?({row})["*_`]*\s*[.)|-]', t, re.M | re.I)); got = {}
    for i, x in enumerate(m):
        w = ways(t[x.end():m[i + 1].start() if i + 1 < len(m) else len(t)].split('\n\n')[0])
        if w: got[ROWS.index((x[1] or x[2]).upper())] = w
    gone = [ROWS[r] for r in range(len(SIZES)) if r not in got]
    if gone: raise ValueError('the answer does not have 8 directions for row ' + ', '.join(gone))
    return [got[r] for r in range(len(SIZES))]

def result(hits, total):
    """Index of the smallest row that it reads: 5 of 8 or more right, with at most one miss above it. Guessing gives 2 of 8."""
    best, missed = None, 0
    for i, (h, t) in enumerate(zip(hits, total)):
        if h / t >= .625: best = i
        else: missed += 1
        if missed > 1: break
    return best

def report(name, hits, total):
    if total[0] == COLS: print('\n1 chart only: this is a rough result.')
    print(f'\n{name}\n')
    for i, (h, t) in enumerate(zip(hits, total)): print(f"  {ROWS[i]}  {SIZES[i]:3} px  {'#' * round(h / t * 20):20}  {h}/{t}" + ('' if h / t >= .625 else '   below the line'))
    b = result(hits, total)
    if b is None: print('\n--- the eye test ---\n' + f'{name} cannot read the biggest rings.'); return None, None
    v = 1 / (SIZES[b] / 5 * ARC); lab = f"{v:.2f}" + (' or better' if b == len(SIZES) - 1 else '')
    print(f"\n--- the eye test ---\n{name}: eyesight {lab} (20/{round(20 / v)})\nIt can read a ring of {SIZES[b]} pixels in a picture of {SIDE} x {SIDE}. Guessing gets 25% right, it got {sum(hits)} of {sum(total)}.\nhttps://github.com/neconeco0306/ai-eyechart")
    return SIZES[b], round(v, 3)

def main(a):
    o = dict(kind='', model='', url=''); n, seed, keep, out = 3, None, '', ''
    try:
        while a:
            x = a.pop(0)
            if x == '--claude': o.update(kind='claude', model=a.pop(0))
            elif x == '--codex': o['kind'] = 'codex'; o['model'] = a.pop(0) if a and not a[0].startswith('-') else o['model']
            elif x == '--url': o.update(kind='url', url=a.pop(0))
            elif x == '--me': o.update(kind='me')
            elif x == '--model': o['model'] = a.pop(0)
            elif x == '--charts': n = int(a.pop(0))
            elif x == '--seed': seed = int(a.pop(0))
            elif x == '--keep': keep = a.pop(0)
            elif x == '--json': out = a.pop(0)
            else: raise ValueError
        if not o['kind'] or o['kind'] == 'url' and not o['model'] or not 1 <= n <= 50: raise ValueError
    except (IndexError, ValueError): print(__doc__.strip()); return 2
    try:
        if keep: os.makedirs(keep, exist_ok=True)
        if out and (os.path.isdir(out) or not os.path.isdir(os.path.dirname(os.path.abspath(out)))): raise OSError(f'cannot save to {out}')
        if o['kind'] == 'me' and os.path.exists(MINE): raise OSError(f'{MINE} is already here. Move it or delete it first')
    except OSError as e: print(e, file=sys.stderr); return 2
    seed = random.randrange(10 ** 9) if seed is None else seed; hits, total, runs, name = [0] * len(SIZES), [0] * len(SIZES), [], o['model'] or o['kind']
    with tempfile.TemporaryDirectory(prefix='eyechart-') as tmp:
        for i in range(n):
            pic, right = chart(random.Random(f'{seed}/{i}')); path = MINE if o['kind'] == 'me' else os.path.join(tmp, 'chart.png'); answer = ''
            try:
                with open(path, 'wb') as f: f.write(pic)
                if o['kind'] == 'me':
                    print(f'Open {MINE} at its full size. For each row, type 8 letters: R L U D, or ? if you cannot see it.'); name = 'you'
                    for row in ROWS[:len(SIZES)]:
                        while True:
                            l = input(f'{row}: ')
                            if ways(l): break
                            print('8 letters, please.')
                        answer += f'{row}: {l}\n'
                else: answer, name = ask(o, pic, path)
                got = read(answer)
            except (EOFError, KeyboardInterrupt): print('\nstopped', file=sys.stderr); break
            except (OSError, ValueError) as e:
                print(hide(f'chart {i + 1} failed: {e}')[:400] + (f'\n{hide(answer)[:500]}' if answer else ''), file=sys.stderr); continue
            if keep:
                with open(os.path.join(keep, f'chart-{i + 1}.png'), 'wb') as f: f.write(pic)
                with open(os.path.join(keep, f'answer-{i + 1}.txt'), 'w', encoding='utf-8') as f: f.write(hide(answer))
            for r in range(len(SIZES)): total[r] += COLS; hits[r] += sum(x == y for x, y in zip(got[r], right[r]))
            runs.append(dict(right=[''.join(x) for x in right], said=[''.join(x) for x in got]))
    if not runs: return 1
    ring, sight = report(name, hits, total)
    if out:
        with open(out, 'w', encoding='utf-8') as f: json.dump(dict(model=name, seed=seed, sizes=SIZES, hits=hits, total=total, smallest_ring=ring, eyesight=sight, charts=runs), f, indent=1)
    return 0

if __name__ == '__main__':
    for s in (sys.stdout, sys.stderr): s.reconfigure(errors='replace')
    sys.exit(main(sys.argv[1:]))
