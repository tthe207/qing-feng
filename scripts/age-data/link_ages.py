"""Link CGED-Q Jinshenlu officials to CBDB birth years and summarise ages by rank.

Usage: python -I link_ages.py <main.tab> <titles.tab> <cbdb_births.csv> <out.json>
One sample per official per rank: age (observation year - birth year) when first listed at that rank.
"""
import csv, json, sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding='utf-8')
csv.field_size_limit(10**7)
main_path, titles_path, births_path, out_path = sys.argv[1:]


def rows(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        r = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
        head = next(r)
        for row in r:
            yield dict(zip(head, row))


def clean(text):
    return (text or '').strip().strip('"')


# CBDB: name -> list of (born, county)
by_name = defaultdict(list)
for r in csv.DictReader(open(births_path, encoding='utf-8')):
    by_name[r['name']].append((int(r['born']), r['county']))

# Rank per record from parsed titles.
rank = {}
for r in rows(titles_path):
    value = clean(r.get('duty_office_rank')) or clean(r.get('base_office_rank'))
    try:
        grade = int(float(value))
    except ValueError:
        continue
    if 1 <= grade <= 9:
        key = (clean(r['阳历年份']).split('.')[0], clean(r['季节号']), clean(r['序号']), clean(r['插补号']))
        rank[key] = grade
print('ranked records', len(rank))

first = {}            # (person, grade) -> (year, born)
obs = defaultdict(list)
stats = Counter()
for r in rows(main_path):
    key = (clean(r['阳历年份']).split('.')[0], clean(r['季节号']), clean(r['序号']), clean(r['插补号']))
    grade = rank.get(key)
    if not grade:
        continue
    stats['ranked'] += 1
    name = clean(r['姓']) + clean(r['名'])
    if len(name) < 2 or name == '空白':
        continue
    candidates = by_name.get(name)
    if not candidates:
        continue
    counties = {clean(r['籍贯县']), clean(r['原籍县'])} - {''}
    local = [c for c in candidates if c[1] and c[1] in counties]
    if len(local) == 1:
        born = local[0][0]; stats['county match'] += 1
    elif len(candidates) == 1 and not (counties and candidates[0][1] and candidates[0][1] not in counties):
        born = candidates[0][0]; stats['unique name'] += 1
    else:
        continue
    year = int(float(clean(r['阳历年份'])))
    age = year - born
    if not 16 <= age <= 95:
        stats['implausible age'] += 1
        continue
    person = clean(r.get('person_id')) or name + '|' + str(born)
    obs[grade].append(age)
    k = (person, grade)
    if k not in first or year < first[k][0]:
        first[k] = (year, born)

hist = defaultdict(Counter)
for (person, grade), (year, born) in first.items():
    hist[grade][year - born] += 1
names = '一二三四五六七八九'
result = {}
for grade in sorted(hist):
    ages = hist[grade]
    n = sum(ages.values())
    mean = sum(a * c for a, c in ages.items()) / n
    om = sum(obs[grade]) / len(obs[grade])
    print(f'{names[grade-1]}品 people {n:5d} mean first-age {mean:5.1f} | observations {len(obs[grade]):6d} mean {om:5.1f}')
    result[names[grade-1] + '品'] = dict(sorted(ages.items()))
print(dict(stats))
json.dump(result, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False)
