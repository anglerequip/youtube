"""Re-capture the sketch phone screens (Dec 2026, reviewer: phone text unreadable, fingers over it).
Live anglermind.com, a narrower phone viewport so the text is larger on the prop, the sentence that carries the fact
marked in yellow (a browser highlight on the live page, the words are untouched) and scrolled to the middle of the
screen, so the camera can push in on it.
  set PLAYWRIGHT_BROWSERS_PATH=D:/CounterPhysical/pw-browsers
  venv/Scripts/python.exe skits/capture_screens7.py skits/screens7"""
import os, sys, json, time
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); log = {}

MARK = r"""(needle) => {
  const w = document.createTreeWalker(document.querySelector('main') || document.body, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) { const i = n.data.indexOf(needle); if (i < 0) continue;
    const d = n.data; let a = i, b = i + needle.length;
    while (a > 0 && !/[.!?]\s/.test(d.slice(a - 2, a))) a--;
    while (b < d.length && !/[.!?]/.test(d[b - 1] || '')) b++;
    const r = document.createRange(); r.setStart(n, a); r.setEnd(n, Math.min(b, d.length));
    const m = document.createElement('mark'); m.id = 'am-fact';
    m.style.cssText = 'background:#ffe14d;color:inherit;padding:0 2px;border-radius:3px;box-decoration-break:clone;-webkit-box-decoration-break:clone';
    r.surroundContents(m); m.scrollIntoView({block: 'center'}); return d.slice(a, b); }
  return null; }"""


def shot(page, name, text):
    page.get_by_text(text, exact=False).first.scroll_into_view_if_needed(); time.sleep(0.4)
    got = page.evaluate(MARK, text); time.sleep(0.6)
    if not got:
        raise SystemExit(f'{name}: text not found as one text node: {text!r}')
    page.screenshot(path=os.path.join(OUT, name + '.png')); log[name] = {'url': page.url, 'marked': got}
    print('shot', name, '|', got)


JOBS = [
    ('https://anglermind.com/guides/salmon-fishing', [('salmon_01_quick', 'Atlantic salmon stop feeding when'),
                                                      ('salmon_02_fat', 'From the moment it enters fresh water')]),
    ('https://anglermind.com/guides/clonk-fishing-for-wels-catfish', [('clonk_01_what', 'A clonk is a handle with a shaped'),
                                                                      ('clonk_02_warm', 'Clonking is a warm-water technique')]),
    ('https://anglermind.com/guides/asp-fishing', [('asp_01_carp', 'From roughly 30cm upwards'),
                                                   ('asp_02_slow', 'a slow lure gets a long look')]),
    ('https://anglermind.com/guides/best-pike-lure-colours', [('red_01', 'Red drops out of visible colour')]),
    ('https://anglermind.com/guides/braid-mono-or-fluorocarbon', [('teeth_01', 'Pike teeth go through braid')]),
    ('https://anglermind.com/guides/spinning-reel-sizes', [('reel_01', 'There is no governing body for reel sizing'),
                                                           ('reel_02', '3000 can hold what another calls')]),
    ('https://anglermind.com/guides/brown-trout-fishing', [('brown_01', 'passes about 40cm')]),
    ('https://anglermind.com/guides/best-lures-zander-muddy-water', [('muddy_01', 'Perch loses its main sense'),
                                                                     ('muddy_02', 'Fish that would be sulking')]),
    ('https://anglermind.com/guides/best-depth-for-european-perch', [('small_01', 'Bigger perch sit deeper than small ones'),
                                                                     ('small_02', 'steady run of 15cm')]),
    ('https://anglermind.com/guides/pike-fishing-cloudy-weather', [('cloudy_01', 'On a bright day a pike is doing two things'),
                                                                   ('cloudy_02', 'Overcast is one of the best conditions')]),
    ('https://anglermind.com/guides/cod-fishing', [('cod_01', 'comfortable in water that most anglers')]),
    ('https://anglermind.com/guides/sea-trout-fishing-at-night', [('seatrout_01', 'rest in the pools by day')]),
]

with sync_playwright() as pw:
    br = pw.chromium.launch()
    ctx = br.new_context(viewport={'width': 330, 'height': 660}, device_scale_factor=3.5, locale='en-US', color_scheme='light')
    for url, shots in JOBS:
        for name, text in shots:
            page = ctx.new_page()          # a fresh page per shot so only one sentence is marked
            page.goto(url, wait_until='networkidle'); time.sleep(1.5)
            shot(page, name, text)
            page.close()
    br.close()
json.dump(log, open(os.path.join(OUT, 'screens7.json'), 'w'), indent=1)
