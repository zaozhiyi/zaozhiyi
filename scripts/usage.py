"""Draw a compact GitHub profile chart using only public Tokscale totals."""
import json
from datetime import date, timedelta
from pathlib import Path
from urllib.request import Request, urlopen


def render(data):
    if data['user']['username'].lower() != 'zaozhiyi':
        raise ValueError('Unexpected Tokscale profile')
    total = int(data['stats']['totalTokens'])
    end = date.fromisoformat(data['dateRange']['end'])
    daily = {date.fromisoformat(c['date']): int(c['totals']['tokens'])
             for c in data['contributions']}
    start = end - timedelta(days=29)
    series = [daily.get(start + timedelta(days=i), 0) for i in range(30)]
    peak = max(series)
    if total <= 0 or peak <= 0 or min(series) < 0 or sum(series) > total:
        raise ValueError('Incomplete Tokscale totals')
    bars = []
    for i, value in enumerate(series):
        h = max(2, round(value / peak * 83))
        color = '#741f2b' if value == peak else '#ad5960' if value else '#e4d6cb'
        bars.append(f'<rect x="{368 + i * 17}" y="{143 - h}" width="11" height="{h}" rx="2" fill="{color}"/>')
    chart = '\n'.join(bars)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 910 198" width="910" height="198" role="img" aria-labelledby="title">
<title id="title">Tokscale · {total:,} tokens through {end} · {sum(series):,} in the last 30 days</title>
<rect width="910" height="198" fill="#f7f1e7"/>
<g fill="#721e2a" font-family="Helvetica Neue, Arial, sans-serif">
<g font-size="17" letter-spacing="2">
<text x="31" y="39">TOTAL TOKENS</text>
<text x="368" y="39">LAST 30 DAYS</text>
</g>
<text x="26" y="133" font-family="Baskerville, Times New Roman, serif" font-size="92" letter-spacing="-4">{total/1e9:.2f}B</text>
<text x="871" y="40" text-anchor="end" font-family="Baskerville, Times New Roman, serif" font-size="32">{sum(series)/1e9:.2f}B</text>
<path d="M328 28V172" stroke="#d4b7ae"/>
{chart}
<g font-size="17" fill="#76544c">
<text x="31" y="175">Tokscale  ·  {end}</text>
<text x="368" y="175">{start:%b %d}</text>
<text x="872" y="175" text-anchor="end">{end:%b %d}</text>
</g>
</g>
</svg>
"""


if __name__ == '__main__':
    request = Request('https://tokscale.ai/api/users/zaozhiyi',
                      headers={'User-Agent': 'Zhoeyi-GitHub-Profile/1.0'})
    with urlopen(request, timeout=30) as response:
        svg = render(json.load(response))
    Path('usage.svg').write_text(svg, encoding='utf-8')
