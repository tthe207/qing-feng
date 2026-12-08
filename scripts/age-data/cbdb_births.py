"""Extract Qing-era people with a known birth year from CBDB into a simplified-Chinese CSV.

Usage: python -I cbdb_births.py <cbdb.sqlite3> <out.csv>
Birth year comes from BIOG_MAIN.c_birthyear, else from an exam entry (year - age + 1, sui).
"""
import csv, sqlite3, sys
from opencc import OpenCC

sys.stdout.reconfigure(encoding='utf-8')
t2s = OpenCC('t2s').convert
db, out = sys.argv[1], sys.argv[2]
c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)

people = {}
for pid, name, born, addr in c.execute(
        """select b.c_personid, b.c_name_chn, b.c_birthyear, a.c_name_chn
           from BIOG_MAIN b left join ADDR_CODES a on a.c_addr_id = b.c_index_addr_id
           where b.c_birthyear between 1660 and 1900 and b.c_name_chn is not null"""):
    people[pid] = [name, born, addr, 'birth']

for pid, name, year, age, addr in c.execute(
        """select b.c_personid, b.c_name_chn, e.c_year, e.c_age, a.c_name_chn
           from ENTRY_DATA e join BIOG_MAIN b on b.c_personid = e.c_personid
           left join ADDR_CODES a on a.c_addr_id = b.c_index_addr_id
           where e.c_year between 1680 and 1912 and e.c_age between 10 and 90 and b.c_name_chn is not null"""):
    if pid not in people:
        people[pid] = [name, year - age + 1, addr, 'exam']

with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['cbdb_id', 'name', 'born', 'county', 'born_from'])
    for pid, (name, born, addr, src) in people.items():
        w.writerow([pid, t2s(name), born, t2s(addr or ''), src])
print(len(people), 'people;', sum(v[3] == 'exam' for v in people.values()), 'from exam age')
