#!/usr/bin/env python3
"""Genera assets/stats.svg con datos de la API de GitHub, con el estilo del README.

Necesita un token en GITHUB_TOKEN (en la GitHub Action se usa el del workflow;
en local: GITHUB_TOKEN=$(gh auth token) python3 scripts/build_stats.py).
"""
import datetime as dt
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from build_svgs import ACCENT, ASSETS, BASE_CSS, EASE, INK, MUTED, PAGE, E, fonts, rise  # noqa: E402

LOGIN = 'Ameth-Toledo'
MONTHS = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']

QUERY = '''
query($login: String!, $cursor: String) {
  user(login: $login) {
    followers { totalCount }
    pullRequests { totalCount }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar { totalContributions weeks { contributionDays { contributionCount date } } }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100, after: $cursor) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes { stargazerCount primaryLanguage { name } }
    }
  }
}'''


def gql(variables):
    token = os.environ.get('GITHUB_TOKEN')
    if not token:
        sys.exit('Falta GITHUB_TOKEN')
    req = urllib.request.Request('https://api.github.com/graphql', method='POST',
                                 data=json.dumps({'query': QUERY, 'variables': variables}).encode(),
                                 headers={'Authorization': f'bearer {token}', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if 'errors' in data:
        sys.exit(f'Error de GitHub: {data["errors"]}')
    return data['data']['user']


def collect():
    user, cursor, repos = None, None, []
    while True:
        page = gql({'login': LOGIN, 'cursor': cursor})
        user = user or page
        repos += page['repositories']['nodes']
        info = page['repositories']['pageInfo']
        if not info['hasNextPage']:
            break
        cursor = info['endCursor']
    # Lenguaje principal de cada repo propio: refleja en qué se trabaja, no cuántos bytes pesa cada repo
    langs = {}
    for r in repos:
        if r['primaryLanguage']:
            name = r['primaryLanguage']['name']
            langs[name] = langs.get(name, 0) + 1
    cc = user['contributionsCollection']
    return {
        'contributions': cc['contributionCalendar']['totalContributions'],
        'commits': cc['totalCommitContributions'] + cc['restrictedContributionsCount'],
        'repos': user['repositories']['totalCount'],
        'stars': sum(r['stargazerCount'] for r in repos),
        'prs': user['pullRequests']['totalCount'],
        'followers': user['followers']['totalCount'],
        'langs': sorted(langs.items(), key=lambda kv: -kv[1]),
        'weeks': [[d['contributionCount'] for d in w['contributionDays']] for w in cc['contributionCalendar']['weeks']],
        'first_day': cc['contributionCalendar']['weeks'][0]['contributionDays'][0]['date'],
    }


def svg(d):
    W, H = 1280, 520
    today = dt.date.today()
    fmt = lambda n: f'{n:,}'.replace(',', ' ')

    head = (f'<text x="40" y="52" class="m up" font-size="11" letter-spacing="1.6" fill="{INK}">GitHub'
            f'<tspan fill="{ACCENT}"> / </tspan>@{E(LOGIN)}</text>'
            f'<text x="1240" y="52" text-anchor="end" class="m up" font-size="11" letter-spacing="1.6" fill="{MUTED}">'
            f'Actualizado {today.day:02d} {MONTHS[today.month - 1]} {today.year}</text>'
            f'<rect x="40" y="70" width="1200" height="1" fill="{INK}" opacity=".1"/>')

    # --- cifras: 3 x 2
    stats = [('Contribuciones', 'último año', d['contributions']), ('Commits', 'último año', d['commits']),
             ('Repositorios', 'propios', d['repos']), ('Pull requests', 'en total', d['prs']),
             ('Estrellas', 'recibidas', d['stars']), ('Seguidores', 'en GitHub', d['followers'])]
    nums = ''
    for i, (label, sub, value) in enumerate(stats):
        x, y = 40 + (i % 3) * 225, 150 + (i // 3) * 104
        nums += (f'<g opacity="0">{rise(0.1 + i * 0.08)}'
                 f'<text x="{x}" y="{y}" class="d" font-size="52" fill="{ACCENT if i == 0 else INK}">{fmt(value)}</text>'
                 f'<text x="{x}" y="{y + 26}" class="s up" font-size="10.5" font-weight="600" letter-spacing="2" fill="{INK}">{E(label)}'
                 f'<tspan class="m" font-weight="400" fill="{MUTED}" letter-spacing="1"> {E(sub)}</tspan></text></g>')

    # --- lenguajes por bytes de código en repos propios
    top = d['langs'][:5]
    total = sum(v for _, v in d['langs']) or 1
    lx, lw = 700, 540
    langs = f'<text x="{lx}" y="104" class="s up" font-size="10.5" font-weight="600" letter-spacing="2.4" fill="{MUTED}">Lenguajes principales<tspan class="m" font-weight="400" letter-spacing="1"> por repositorio</tspan></text>'
    for i, (name, size) in enumerate(top):
        y = 142 + i * 38
        pct = size / total * 100
        bw = max(4, lw * size / top[0][1])
        langs += (f'<text x="{lx}" y="{y}" class="s" font-size="15" font-weight="500" fill="{INK}">{E(name)}</text>'
                  f'<text x="{lx + lw}" y="{y}" text-anchor="end" class="m" font-size="11" letter-spacing="1" fill="{MUTED}">{size} repos · {pct:.0f}%</text>'
                  f'<rect x="{lx}" y="{y + 9}" width="{lw}" height="5" rx="2.5" fill="{INK}" opacity=".08"/>'
                  f'<rect x="{lx}" y="{y + 9}" width="0" height="5" rx="2.5" fill="{ACCENT if i == 0 else INK}">'
                  f'<animate attributeName="width" from="0" to="{bw:.1f}" begin="{0.3 + i * 0.08}s" dur="1.2s" fill="freeze" {EASE} keyTimes="0;1"/></rect>')

    # --- calendario de contribuciones (último año)
    weeks = d['weeks'][-53:]
    peak = max((c for w in weeks for c in w), default=0) or 1
    cell, step, gx, gy = 17, 22.6, 40, 340
    shades = ['#ebe5da', '#ffc9bd', '#ff9a85', '#ff6e52', ACCENT]
    grid = (f'<text x="40" y="{gy - 16}" class="s up" font-size="10.5" font-weight="600" letter-spacing="2.4" fill="{MUTED}">'
            f'Contribuciones del último año</text>')
    first = dt.date.fromisoformat(d['first_day'])
    last_month = None
    for wi, week in enumerate(weeks):
        x = gx + wi * step
        month = (first + dt.timedelta(weeks=len(d['weeks']) - len(weeks) + wi)).month
        if month != last_month and wi < len(weeks) - 2:
            grid += (f'<text x="{x:.1f}" y="{gy + 7 * step + 14}" class="m up" font-size="9.5" letter-spacing="1" '
                     f'fill="{MUTED}">{MONTHS[month - 1]}</text>')
            last_month = month
        col = ''
        for di, c in enumerate(week):
            lvl = 0 if c == 0 else min(4, 1 + int(3 * c / peak + 0.5))
            col += f'<rect x="{x:.1f}" y="{gy + di * step:.1f}" width="{cell}" height="{cell}" rx="4" fill="{shades[lvl]}"/>'
        grid += (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{0.4 + wi * 0.018:.3f}s" '
                 f'dur=".5s" fill="freeze"/>{col}</g>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Estadísticas de GitHub de {E(LOGIN)}: {d['contributions']} contribuciones en el último año">
<title>Estadísticas de GitHub</title>
<style>{fonts("Inter", "Figtree", "Plex")}{BASE_CSS}</style>
<rect width="{W}" height="{H}" rx="18" fill="{PAGE}"/>
{head}{nums}{langs}{grid}
</svg>'''


def main():
    data = collect()
    (ASSETS / 'stats.svg').write_text(svg(data), encoding='utf-8')
    print('stats.svg', {k: v for k, v in data.items() if k not in ('weeks', 'langs')}, data['langs'][:6])


if __name__ == '__main__':
    main()
