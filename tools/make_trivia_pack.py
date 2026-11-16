#!/usr/bin/env python3
"""Build packs/trivia.json for Kitty Games from the Open Trivia Database.

Run this on your own computer (it needs internet). Python standard library only.

    python3 make_trivia_pack.py --out ../www/packs/trivia.json --per-category 100
    python3 make_trivia_pack.py --list          # show the available categories
    python3 make_trivia_pack.py --all           # every category, not just the school-friendly set

The questions come from opentdb.com and are licensed CC BY-SA 4.0. The pack records
that source and the game shows the credit in Settings. The API allows one request
per 5 seconds and 50 questions per request, so a big pack takes a few minutes.
"""
import argparse
import html
import json
import os
import random
import sys
import time
import urllib.parse
import urllib.request

API = 'https://opentdb.com'
SOURCE = 'Open Trivia Database (opentdb.com), CC BY-SA 4.0'
SCHOOL = ('General Knowledge', 'Science', 'Mathematics', 'Geography', 'History',
          'Animals', 'Art', 'Mythology', 'Sports', 'Books')

_last = 0.0


def get(url):
    """GET a JSON document, never faster than one request per 5.5 seconds."""
    global _last
    wait = 5.5 - (time.time() - _last)
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={'User-Agent': 'kitty-games-pack-builder'})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    _last = time.time()
    return data


def clean_name(name):
    return name.split(':', 1)[-1].strip()


def convert(item, cat_name):
    """Turn one API result into a Kitty Games question, or None if it is unsuitable."""
    q = html.unescape(item.get('question', '')).strip()
    right = html.unescape(item.get('correct_answer', '')).strip()
    wrong = [html.unescape(x).strip() for x in item.get('incorrect_answers', [])]
    if item.get('type') != 'multiple' or len(wrong) != 3:
        return None
    opts = wrong + [right]
    if len(q) > 160 or any(not o or len(o) > 60 for o in opts) or len(set(opts)) != 4:
        return None
    random.shuffle(opts)
    return {'c': cat_name, 'q': q, 'o': opts, 'a': opts.index(right),
            'e': 'The answer is %s.' % right}


def fetch_category(cat, want, token, seen):
    got = []
    amount = min(50, want)
    stale = 0       # batches in a row that added nothing new
    tries = 0
    while len(got) < want and amount >= 1 and stale < 3 and tries < 200:
        tries += 1
        params = {'amount': min(amount, want - len(got)), 'category': cat['id'],
                  'type': 'multiple', 'token': token}
        d = get(API + '/api.php?' + urllib.parse.urlencode(params))
        code = d.get('response_code')
        if code == 0:
            before = len(got)
            for item in d.get('results', []):
                c = convert(item, clean_name(cat['name']))
                if c and c['q'] not in seen:
                    seen.add(c['q'])
                    got.append(c)
            stale = 0 if len(got) > before else stale + 1
        elif code == 5:          # rate limited
            time.sleep(6)
        elif code == 1:          # not enough questions: ask for fewer
            amount //= 2
        else:                    # 3 bad token, 4 token exhausted, 2 bad parameter
            break
    return got


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', default='trivia.json')
    ap.add_argument('--per-category', type=int, default=100)
    ap.add_argument('--all', action='store_true', help='include every category')
    ap.add_argument('--list', action='store_true', help='list categories and exit')
    args = ap.parse_args()

    cats = get(API + '/api_category.php')['trivia_categories']
    if args.list:
        for c in cats:
            print(c['id'], c['name'])
        return
    if not args.all:
        cats = [c for c in cats if clean_name(c['name']).startswith(SCHOOL)]

    token = get(API + '/api_token.php?command=request').get('token', '')
    seen, items = set(), []
    for c in cats:
        print('Fetching', c['name'], '...', flush=True)
        items += fetch_category(c, args.per_category, token, seen)
        print('  total so far:', len(items), flush=True)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, 'w', encoding='utf8') as f:
        json.dump({'source': SOURCE, 'items': items}, f, ensure_ascii=False)
    print('Wrote %d questions to %s' % (len(items), args.out))


if __name__ == '__main__':
    sys.exit(main())
