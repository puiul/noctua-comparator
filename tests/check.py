#!/usr/bin/env python3
"""Smoke test for index.html at 1920x1080 (headless Chromium via Playwright).

Run from the repo root:  python3 tests/check.py
Needs:  pip install playwright && playwright install chromium
cdn.noctua.at is blocked during the run, so it works offline; pictures are not checked.
Exits non-zero on any failure.
"""
import asyncio, pathlib, sys
from playwright.async_api import async_playwright

PAGE = (pathlib.Path(__file__).resolve().parent.parent / "index.html").as_uri()
VIEW = {"width": 1920, "height": 1080}
fails = []

def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport=VIEW)
        await pg.route("https://cdn.noctua.at/**", lambda r: r.abort())
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(PAGE)
        await pg.wait_for_timeout(300)

        # default fan view: 12 V, 4-pin PWM, current only (v0.35)
        on = await pg.evaluate("[...document.querySelectorAll('#filters .chip.on')].map(c=>c.dataset.k+'='+c.dataset.v).sort().join(',')")
        check(on == "conn=4-pin PWM,status=Current,volt=12", f"fans: default filter is 12 V PWM current ({on})")

        for tab in ("fans", "coolers"):
            await pg.click(f'[data-tab="{tab}"]')
            await pg.click(".clrAll")
            await pg.wait_for_timeout(200)
            names = await pg.eval_on_selector_all("thead .pname", "e=>e.map(x=>x.textContent.trim())")
            check(len(names) > 0, f"{tab}: {len(names)} product columns")
            h = await pg.evaluate("document.getElementById('wrap').scrollHeight")
            check(h <= VIEW["height"], f"{tab}: table height {h} px fits {VIEW['height']}")
            prices = await pg.evaluate("""(()=>{const tr=[...document.querySelectorAll('tbody tr')]
                .find(t=>t.querySelector('[data-sort="price"]'));
                return tr?[...tr.querySelectorAll('td')].slice(1).filter(td=>td.innerText.trim()&&td.innerText.trim()!=='–').length:-1})()""")
            check(prices > 0, f"{tab}: price row has {prices} values")
            await pg.click("#rowsAll")
            cut = await pg.evaluate("[...document.querySelectorAll('.rhlab')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.title)")
            check(not cut, f"{tab}: no truncated row labels {cut if cut else ''}")
            badge = await pg.evaluate("document.body.innerText.includes('${')")
            check(not badge, f"{tab}: no raw template code in the page")

        # filter sanity: price max 60 must leave a non-empty, smaller cooler set
        await pg.click('[data-tab="coolers"]'); await pg.click(".clrAll")
        all_n = len(await pg.eval_on_selector_all("thead .pname", "e=>e"))
        await pg.fill('input[data-r="price"][data-e="max"]', "60")
        await pg.press('input[data-r="price"][data-e="max"]', "Tab")
        n = len(await pg.eval_on_selector_all("thead .pname", "e=>e"))
        check(0 < n < all_n, f"coolers: price <= 60 filter leaves {n} of {all_n}")

        # greyed chips: with Type = AIO included, Fan size 92 mm (no AIO has it) is disabled,
        # other Type chips stay enabled (OR within a group), and a greyed chip ignores clicks
        await pg.click(".clrAll")
        await pg.click('.chip[data-k="type"][data-v="AIO"]')
        off = await pg.evaluate("""(()=>{const c=document.querySelector('.chip[data-k="fanSize"][data-v="92"]');return c&&c.classList.contains('off')})()""")
        check(off, "coolers: Type=AIO greys out Fan size 92 mm")
        same = await pg.evaluate("""[...document.querySelectorAll('.chip[data-k="type"]')].filter(c=>c.classList.contains('off')).length""")
        check(same == 0, f"coolers: no Type chip greyed by its own group ({same})")
        await pg.click(".clrAll")
        live = await pg.evaluate("document.querySelectorAll('#filters .chip.off').length")
        check(live == 0, f"coolers: no chip greyed with all filters cleared ({live})")

        check(not errs, f"no JS errors {errs if errs else ''}")
        await b.close()
    print(f"\n{len(fails)} failure(s)")
    sys.exit(1 if fails else 0)

asyncio.run(main())
