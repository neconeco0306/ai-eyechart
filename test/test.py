"""python3 test/test.py   No AI is called: a small server on this computer plays the model."""
import base64, http.server, json, os, random, subprocess, sys, tempfile, threading, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); TOOL = os.path.join(HERE, '..', 'eyechart.py'); sys.path.insert(0, os.path.join(HERE, '..'))
import eyechart as e
N = len(e.SIZES)

def pixels(p):
    """Decode the PNG again without the code that wrote it."""
    i, d = 8, b''
    while i < len(p):
        n = int.from_bytes(p[i:i + 4], 'big'); t = p[i + 4:i + 8]
        if t == b'IDAT': d += p[i + 8:i + 8 + n]
        i += n + 12
    raw = zlib.decompress(d); w = e.SIDE + 1
    return [raw[y * w + 1:(y + 1) * w] for y in range(e.SIDE)]

def look(p):
    """The middle of the ink of every ring, from the pixels alone. The ink is missing at the gap, so the middle moves away from it."""
    px = pixels(p); cw, ch = (e.SIDE - 74) / e.COLS, e.SIDE / N; out = []
    for r in range(N):
        row = []
        for c in range(e.COLS):
            x0, y0 = int(64 + cw * c), int(ch * r); box = [(x, y, 255 - px[y][x]) for y in range(y0, int(y0 + ch)) for x in range(x0, int(x0 + cw)) if px[y][x] < 255]
            ink = sum(k for *_, k in box); mx, my = sum(x * k for x, _, k in box) / ink, sum(y * k for _, y, k in box) / ink
            row.append((mx, my))
        out.append(row)
    return out

# 1. the charts are right: the middle of the ink is moved away from the gap, for every ring and every size
for seed in range(3):
    rng = random.Random(f't{seed}'); state = rng.getstate(); pic, key = e.chart(rng); rng.setstate(state); seen = look(pic); cw, ch = (e.SIDE - 74) / e.COLS, e.SIDE / N
    for r in range(N):
        for _ in range(e.COLS): rng.choice('RLUD')
        for c in range(e.COLS):
            cx, cy = 64 + cw * (c + .5) + rng.uniform(-.5, .5), ch * (r + .5) + rng.uniform(-.5, .5); mx, my = seen[r][c]; dx, dy = mx + .5 - cx, my + .5 - cy
            got = ('L' if dx > 0 else 'R') if abs(dx) > abs(dy) else ('U' if dy > 0 else 'D')
            assert got == key[r][c], (seed, r, c, got, key[r][c])
assert e.chart(random.Random('a')) == e.chart(random.Random('a')) and e.chart(random.Random('a'))[1] != e.chart(random.Random('b'))[1]

# 2. reading answers
good = 'R L U D R L U D'; w = good.split()
for t in [f'A: {good}', f'**A:** {good}', f'- Row A: {good}', f'A: {good.replace(" ", ", ")}', 'A: RLUDRLUD', 'a) right left up down right left top bottom', f'<think>A: {"U " * 8}</think>\nA: {good}', f'Here is the chart.\nA: {good}\nB: R L']: assert e.read(t) == {0: w}, (t, e.read(t))
for t in ['', 'I cannot see the picture.', 'A: R L U', 'A: ' + 'R ' * 9]:
    try: e.read(t); raise SystemExit(f'read {t!r}')
    except ValueError: pass

# 3. the result
T = [24] * N
assert e.result(T, T) == N - 1 and e.result([0] * N, T) is None and e.result([24] * 5 + [6] * (N - 5), T) == 4
assert e.result([24, 6, 24, 24] + [6] * (N - 4), T) == 3 and e.result([24, 6, 6, 24] + [6] * (N - 4), T) == 0

# 4. the whole way, with a server that knows the answers down to one row and then always says R
class S(http.server.BaseHTTPRequestHandler):
    good, mode, i = 6, 'ok', 0
    def do_POST(s):
        b = json.loads(s.rfile.read(int(s.headers['Content-Length']))); pic = base64.b64decode(b['messages'][0]['content'][0]['image_url']['url'].split(',')[1]); p2, key = e.chart(random.Random(f'5/{S.i}')); S.i += 1
        assert pic == p2 and s.headers['Authorization'] == 'Bearer sk-secret123456'
        t = '\n'.join(e.ROWS[r] + ': ' + ' '.join(key[r] if r < S.good else ['R'] * 8) for r in range(N))
        code = 200 if S.mode == 'ok' else 401; out = json.dumps(dict(choices=[dict(message=dict(content=t))])) if code == 200 else 'bad key sk-secret123456'
        s.send_response(code); s.end_headers(); s.wfile.write(out.encode())
    def log_message(s, *a): pass
srv = http.server.HTTPServer(('127.0.0.1', 0), S); threading.Thread(target=srv.serve_forever, daemon=True).start()
def run(*a, inp=''): return subprocess.run([sys.executable, TOOL] + list(a), input=inp, capture_output=True, encoding='utf-8', cwd=tmp, env=dict(os.environ, OPENAI_API_KEY='sk-secret123456', PYTHONIOENCODING='utf-8'))
with tempfile.TemporaryDirectory() as tmp:
    U = ['--url', f'http://127.0.0.1:{srv.server_port}/v1', '--model', 'fake', '--seed', '5', '--charts', '2']
    p = run(*U, '--json', 'r.json', '--keep', 'k'); assert p.returncode == 0, p.stderr
    j = json.load(open(os.path.join(tmp, 'r.json'))); assert j['smallest_ring'] == e.SIZES[5] and j['hits'][:6] == [16] * 6 and 'eyesight 0.19' in p.stdout, p.stdout
    assert sorted(os.listdir(os.path.join(tmp, 'k'))) == ['answer-1.txt', 'answer-2.txt', 'chart-1.png', 'chart-2.png']
    S.mode, S.i = 'bad', 0; p = run(*U); assert p.returncode == 1 and '401' in p.stderr and 'secret' not in p.stdout + p.stderr, p.stderr
    key = e.chart(random.Random('5/0'))[1]; p = run('--me', '--seed', '5', '--charts', '1', inp='\n'.join(''.join(k) for k in key[:4]) + '\n\n'); assert f'ring of {e.SIZES[3]} pixels' in p.stdout, p.stdout + p.stderr
    assert run().returncode == 2 and run('--url', 'x').returncode == 2 and run('--claude').returncode == 2
print('ok')
