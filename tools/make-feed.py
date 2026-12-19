#!/usr/bin/env python3
"""Rebuild feed.xml from the poem pages in this repo.

Usage: python3 tools/make-feed.py

Publication date for each piece is the date its page was first committed,
which is when it went live on the site. Poems renamed since then are followed
across the rename. Run this after adding poems, before push.
"""
import json, os, re, subprocess, sys
from datetime import datetime
from email.utils import format_datetime
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://writingsofawarriorpoetzfox.com'
STUBS = {'brothers-in-arms(For Parker)', 'tactical-leadership-writings'}
EXCERPT = 300

CHANNEL = {
    'title': 'Writings of a Warrior Poet',
    'link': SITE + '/',
    'description': ('Poems from war, silence, fatherhood, and the choice to keep living. '
                    'Written not to impress. Written to endure.'),
    'language': 'en-us',
}


def git(*args):
    return subprocess.run(['git', '-C', ROOT, *args], capture_output=True, text=True).stdout


def add_dates():
    out = git('log', '--diff-filter=A', '--name-only', '--format=@@%aI')
    dates, cur = {}, None
    for line in out.splitlines():
        if line.startswith('@@'):
            cur = line[2:].strip()
        elif line.strip().startswith('poems/') and line.strip().endswith('.html'):
            dates.setdefault(line.strip(), cur)
    # renamed files lose their original add commit, so follow them
    for f in sorted(os.listdir(os.path.join(ROOT, 'poems'))):
        if not f.endswith('.html'):
            continue
        rel = 'poems/' + f
        if rel not in dates:
            hist = git('log', '--follow', '--diff-filter=A', '--format=%aI', '--', rel).strip().splitlines()
            if hist:
                dates[rel] = hist[-1].strip()
            else:
                # not committed yet: it goes live with this build
                dates[rel] = datetime.now().astimezone().replace(microsecond=0).isoformat()
    return dates


def excerpt(text):
    text = re.sub(r'\s+', ' ', text).strip()
    if len(text) > EXCERPT:
        text = text[:EXCERPT].rsplit(' ', 1)[0].rstrip(',.;:') + '.'
    return text


def main():
    dates = add_dates()
    sj = json.load(open(os.path.join(ROOT, 'search.json'), encoding='utf-8'))
    meta = {e['u'].split('/')[-1][:-5]: e for e in sj}
    items = []
    for rel, iso in dates.items():
        slug = rel.split('/')[-1][:-5]
        if slug in STUBS or slug not in meta or not iso:
            continue
        e = meta[slug]
        items.append({
            'title': e['t'], 'url': f'{SITE}/{rel}', 'slug': slug,
            'date': datetime.fromisoformat(iso),
            'coll': e.get('c', ''), 'ex': excerpt(e['x']),
        })
    items.sort(key=lambda i: (-i['date'].timestamp(), i['slug']))
    latest = max(i['date'] for i in items)

    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
           '<channel>',
           f'<title>{CHANNEL["title"]}</title>',
           f'<link>{CHANNEL["link"]}</link>',
           f'<atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>',
           f'<description>{CHANNEL["description"]}</description>',
           f'<language>{CHANNEL["language"]}</language>',
           f'<lastBuildDate>{format_datetime(latest)}</lastBuildDate>',
           '<generator>warriorpoet static feed</generator>']
    for i in items:
        out += ['<item>',
                f'<title>{escape(i["title"])}</title>',
                f'<link>{i["url"]}</link>',
                f'<guid isPermaLink="true">{i["url"]}</guid>',
                f'<pubDate>{format_datetime(i["date"])}</pubDate>']
        if i['coll']:
            out.append(f'<category>{escape(i["coll"])}</category>')
        out += [f'<description>{escape(i["ex"])}</description>', '</item>']
    out += ['</channel>', '</rss>']

    path = os.path.join(ROOT, 'feed.xml')
    open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print(f'feed.xml written: {len(items)} items, latest {latest.date()}')


if __name__ == '__main__':
    main()
