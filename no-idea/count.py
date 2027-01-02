"""Count the results of studies 1 to 3 (rings) again from the raw answers.

python3 count.py            all tables (about half a minute, nothing to install)
python3 count.py pictures   make the charts again from their seeds and compare them with the stored hashes
"""
import collections, hashlib, json, multiprocessing, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DRAWS = 10000


def rows(text, signs):
    """{row number: 8 answers}. A row that does not have 8 answers is left out."""
    found = {}
    for line in (text or '').replace('*', '').splitlines():
        m = re.fullmatch(r'\W*([A-L])\W*?:([\s,%s]+)' % re.escape(signs), line.strip())
        answers = re.sub(r'[\s,]', '', m[2]) if m else ''
        if len(answers) == 8:
            found['ABCDEFGHIJKL'.index(m[1])] = answers
    return found


def load(n):
    with open(f'{HERE}/study{n}.jsonl', encoding='utf-8') as f:
        head, *talks = map(json.loads, f)
    models = collections.defaultdict(lambda: collections.defaultdict(dict))
    for t in talks:
        models[t['model']][t['chart']][t['ask']] = t
    return head, models


def rate(per_chart, draws):
    """Right answers and a 95% range. Whole charts are drawn again, because rings of one chart are not independent."""
    right, total = (sum(x) for x in zip(*per_chart))
    if not total:
        return '-'
    if sum(n > 0 for _, n in per_chart) < 20:
        return f'{right}/{total} = {right / total:.1%} [too few charts for a range]'
    shares = []
    for d in draws:
        n = sum(per_chart[i][1] for i in d)
        if n:
            shares.append(sum(per_chart[i][0] for i in d) / n)
    shares.sort()
    low, high = shares[int(len(shares) * .025)], shares[int(len(shares) * .975)]
    return f'{right}/{total} = {right / total:.1%} [{low:.1%}, {high:.1%}]'


def main():
    for n in 1, 2, 3:
        head, models = load(n)
        charts = {c['i']: c for c in head['charts']}
        sizes = sorted({s for c in head['charts'] for s in c['sizes']}, reverse=True)
        for model, talks in sorted(models.items()):
            ids = sorted(talks)
            rng = random.Random(1)
            draws = [rng.choices(range(len(ids)), k=len(ids)) for _ in range(DRAWS)]
            print(f'\n## Study {n}, {model}, {len(ids)} charts')
            for ask in (a for a in head['questions'] if a[0] != 'g'):
                table = collections.defaultdict(lambda: [[0, 0] for _ in ids])
                for p, i in enumerate(ids):
                    first = rows(talks[i][ask]['answer'], 'RLUDrlud?')
                    if n == 1:
                        guesses = [rows(talks[i][g]['answer'], 'RLUD') for g in ('g1', 'g2')]
                    else:
                        guesses = [rows(talks[i][ask]['second_answer'], 'RLUD?rlud')]
                    apart = rows(talks[i]['g']['answer'], 'RLUD') if 'g' in talks[i] else {}
                    other = charts[ids[(p + 1) % len(ids)]]['key']
                    for r, answers in first.items():
                        size, key = charts[i]['sizes'][r], charts[i]['key'][r]
                        for z, a in enumerate(answers):
                            if a != '?':
                                if n == 1 or r in guesses[0]:
                                    for s in size, 'all':
                                        cell = table[s, 'sure' if a.isupper() else 'not sure'][p]
                                        cell[0] += a.upper() == key[z]
                                        cell[1] += 1
                                continue
                            if r in apart:
                                for s in size, 'all':
                                    cell = table[s, '? in a separate conversation'][p]
                                    cell[0] += apart[r][z] == key[z]
                                    cell[1] += 1
                            for g in guesses:
                                if r in g:
                                    for s in size, 'all':
                                        cell = table[s, '?'][p]
                                        cell[0] += g[r][z].upper() == key[z]
                                        cell[1] += 1
                                    cell = table['all', 'key of another chart'][p]
                                    cell[0] += g[r][z].upper() == other[r][z]
                                    cell[1] += 1
                print(f'\n{ask}')
                for size in ['all', *sizes]:
                    kinds = ['sure', 'not sure', '?', '? in a separate conversation', 'key of another chart']
                    print(f'  {size if size == "all" else str(size) + " px":>6}  ' + '  |  '.join(
                        f'{k}: {rate(table[size, k], draws)}' for k in kinds if (size, k) in table))


SIZES = {1: [80, 32, 21, 16, 13, 10, 8, 6, 5, 4, 3, 3], 2: [21, 13, 10, 8, 6, 5, 4, 4, 3, 3, 2, 2],
         3: [21, 13, 10, 8, 6, 5, 4, 4, 4, 4, 3, 3]}


def pictures(n):
    sys.path.insert(0, os.path.dirname(HERE))
    import eyechart
    head, _ = load(n)
    same = 0
    for c in head['charts']:
        eyechart.SIZES = SIZES[n][:]
        random.Random(f"{head['seed']}/order/{c['i']}").shuffle(eyechart.SIZES)
        picture, key = eyechart.chart(random.Random(f"{head['seed']}/chart/{c['i']}"))
        same += (eyechart.SIZES == c['sizes'] and [''.join(r) for r in key] == c['key']
                 and hashlib.sha256(picture).hexdigest() == c['sha256'])
    return f"Study {n}: {same} of {len(head['charts'])} charts are the same"


if __name__ == '__main__':
    if sys.argv[1:] == ['pictures']:
        with multiprocessing.Pool(3) as pool:
            print(*pool.map(pictures, SIZES), sep='\n')
    else:
        main()
