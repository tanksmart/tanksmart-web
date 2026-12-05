#!/usr/bin/env python3
"""Weekly price history in prices-history.json.

  python3 tools/history.py append    add this week's prices from index.html (run after each update)
  python3 tools/history.py backfill  rebuild the file from the git history of index.html

One entry per date in "Prices last updated" (English notice). Only real prices are stored,
nothing is estimated or filled in. Standard library only.
"""
import json, os, re, subprocess, sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'prices-history.json')


def parse(src):
    m = re.search(r'var prices\s*=\s*\{(.*?)\n\};', src, re.S)
    if not m:
        return None, None
    data = {}
    for row in re.finditer(r'"([^"]+)":\s*\{[^}]*?b95:\s*([0-9.]+)[^}]*?diesel:\s*([0-9.]+)', m.group(1)):
        data[row.group(1)] = {'b95': float(row.group(2)), 'diesel': float(row.group(3))}
    d = re.search(r"noticePrices:'Prices last updated: (\d{1,2} \w{3} \d{4})", src)
    if not d:
        return None, data
    try:
        date = datetime.strptime(d.group(1), '%d %b %Y').strftime('%Y-%m-%d')
    except ValueError:
        return None, data
    return date, data


def load():
    if os.path.exists(OUT):
        return json.load(open(OUT, encoding='utf-8'))
    return {'note': 'Weekly national averages shown on TankSmart, EUR per litre. One entry per update date.', 'weeks': []}


def save(h):
    h['weeks'].sort(key=lambda w: w['date'])
    # one entry per week; a week with exactly the same prices as the week before was not a real update: keep only the first
    kept = []
    for w in h['weeks']:
        if kept and kept[-1]['prices'] == w['prices']:
            continue
        if kept and (datetime.strptime(w['date'], '%Y-%m-%d') - datetime.strptime(kept[-1]['date'], '%Y-%m-%d')).days < 4:
            kept[-1] = w  # two updates in the same week (a correction): the later one counts
            continue
        kept.append(w)
    h['weeks'] = kept
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(h, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')


def append():
    h = load()
    date, data = parse(open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read())
    if not date or not data:
        print('history: no date or prices found'); return 1
    h['weeks'] = [w for w in h['weeks'] if w['date'] != date] + [{'date': date, 'prices': data}]
    save(h)
    print('history: %s saved, %d weeks' % (date, len(h['weeks'])))
    return 0


def backfill():
    revs = subprocess.check_output(['git', 'log', '--format=%H', '--reverse', '--', 'index.html'], cwd=ROOT, text=True).split()
    weeks = {}
    for r in revs:
        try:
            src = subprocess.check_output(['git', 'show', '%s:index.html' % r], cwd=ROOT, text=True)
        except subprocess.CalledProcessError:
            continue
        date, data = parse(src)
        if date and data and len(data) >= 30:
            weeks[date] = data  # the last commit for a date wins (later fixes)
    h = load()
    h['weeks'] = [{'date': d, 'prices': p} for d, p in weeks.items()]
    save(h)
    print('history: backfilled %d weeks: %s' % (len(weeks), ', '.join(sorted(weeks))))
    return 0


if __name__ == '__main__':
    sys.exit(backfill() if sys.argv[1:] == ['backfill'] else append())
