"""Count the results of studies 4 and 5 (letters) again from the raw answers.

python3 letters.py            all sizes and wordings (about 20 seconds, nothing to install)
python3 letters.py pictures   make the charts again and compare them with the stored hashes
                              (needs Pillow and the font Arial Bold of macOS)
"""
import collections, hashlib, io, json, random, re, sys

from count import DRAWS, load, rate

LETTERS = 'CDHKNORSVZ'
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
FINE = 16  # each letter is drawn this many times larger and then made smaller


def rows(text):
    """{row number: 8 answers}. A row that does not have 8 answers is left out."""
    found = {}
    for line in (text or '').replace('*', '').splitlines():
        number, _, rest = line.strip().partition(':')
        answers = re.sub(r'[\s,]', '', rest)
        if number.isdigit() and 1 <= int(number) <= 12 and re.fullmatch(f'[{LETTERS}{LETTERS.lower()}?]{{8}}', answers):
            found[int(number) - 1] = answers
    return found


def main():
    for n in 4, 5:
        head, models = load(n)
        charts = {c['i']: c for c in head['charts']}
        for model, talks in models.items():
            ids = sorted(talks)
            rng = random.Random(1)
            draws = [rng.choices(range(len(ids)), k=len(ids)) for _ in range(DRAWS)]
            print(f'\n## Study {n}, {model}, {len(ids)} charts')
            for ask in head['questions']:
                table = collections.defaultdict(lambda: [[0, 0] for _ in ids])
                for p, i in enumerate(ids):
                    first, second = rows(talks[i][ask]['answer']), rows(talks[i][ask]['second_answer'])
                    other = charts[ids[(p + 1) % len(ids)]]['key']
                    for r in first.keys() & second.keys():
                        size = charts[i]['sizes'][r]
                        for a, guess, right, wrong in zip(first[r], second[r], charts[i]['key'][r], other[r]):
                            kind = '?' if a == '?' else 'sure' if a.isupper() else 'not sure'
                            answer = guess if a == '?' else a
                            for name, key in ((kind, right), ('? with the key of another chart', wrong)):
                                if a == '?' or name == kind:
                                    table[size, name][p][0] += answer.upper() == key
                                    table[size, name][p][1] += 1
                print(f'\n{ask}')
                for (size, name), per_chart in sorted(table.items(), key=lambda t: (-t[0][0], t[0][1])):
                    if '?' not in name or size == 2 or 'another' not in name:
                        print(f'  {size:>4} px  {name:<32}{rate(per_chart, draws)}')


def even(letter, goal):
    """Make a letter lighter, so that its ink is exactly `goal`"""
    from PIL import Image
    ink = [255 - x for x in letter.tobytes()]
    goal = round(goal)
    want = [x * goal / sum(ink) for x in ink]
    have = [int(x) for x in want]
    for i in sorted(range(len(ink)), key=lambda i: have[i] - want[i])[:goal - sum(have)]:
        have[i] += 1
    return Image.frombytes('L', letter.size, bytes(255 - x for x in have))


def chart(seed, i, same_ink):
    from PIL import Image, ImageDraw, ImageFont
    sizes = [13, 5, 3, 2.5, 2.25, 2, 2, 2, 2, 1.75, 1.75, 1.5]
    random.Random(f'{seed}/order/{i}').shuffle(sizes)
    rng, page, key = random.Random(f'{seed}/chart/{i}'), Image.new('L', (1024, 1024), 255), []
    box = ImageFont.truetype(FONT, 1000).getbbox('H')
    for r, size in enumerate(sizes):
        middle, row = 1024 / 12 * (r + .5), ''
        ImageDraw.Draw(page).text((14, middle), str(r + 1), font=ImageFont.truetype(FONT, 26), fill=0, anchor='lm')
        font = ImageFont.truetype(FONT, round(1000 * size * FINE / (box[3] - box[1])))
        for c in range(8):
            letter = rng.choice(LETTERS)
            row += letter
            # a letter does not sit exactly on the pixel grid
            x, y = 74 + 950 / 8 * (c + .5) + rng.uniform(-.5, .5), middle + rng.uniform(-.5, .5)
            side = int(size * 2 + 6)
            left, top = int(x - side / 2), int(y - side / 2)
            large = Image.new('L', (side * FINE, side * FINE), 255)
            b = font.getbbox(letter)
            place = ((x - left) * FINE - (b[0] + b[2]) / 2, (y - top) * FINE - (b[1] + b[3]) / 2)
            ImageDraw.Draw(large).text(place, letter, font=font, fill=0)
            small = large.resize((side, side), Image.BOX)
            page.paste(even(small, size * size * .34 * 255) if same_ink else small, (left, top))
        key.append(row)
    out = io.BytesIO()
    page.save(out, 'PNG')
    return out.getvalue(), key, sizes


def pictures():
    for n in 4, 5:
        head, _ = load(n)
        same = 0
        for c in head['charts']:
            picture, key, sizes = chart(head['seed'], c['i'], n == 5)
            same += (hashlib.sha256(picture).hexdigest(), key, sizes) == (c['sha256'], c['key'], c['sizes'])
        print(f'Study {n}: {same} of {len(head["charts"])} charts are the same')


if __name__ == '__main__':
    pictures() if sys.argv[1:] == ['pictures'] else main()
