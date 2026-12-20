# Noctua comparator

A single-file, offline-capable comparator for Noctua fans and CPU coolers.

**Live page:** https://puiul.github.io/noctua-comparator/

> **Unofficial.** Not affiliated with or endorsed by Noctua. Noctua and the product names are trademarks of Noctua. Product pictures load from `cdn.noctua.at` and remain Noctua's.

## What it does

- Two tabs: **Fans** (119, of which the default view shows the current 12 V 4-pin PWM ones) and **CPU coolers** (36, including the NL-LC1 AIOs), counting each chromax.black version as its own model. An Edition filter (Standard, chromax.black, chromax.black.swap, redux, industrialPPC) hides either set.
- Products are columns, attributes are rows. Pin columns, set a **reference** model (others show % difference), remove and re-add columns, hide rows.
- Filters: chips (1st click include, 2nd **NOT**, 3rd clear), min/max ranges with NOT, and "ignore blank".
- Unit conversion: airflow (m³/h, CFM, L/s, m³/min, m³/s), pressure (mmH₂O, Pa, mbar, inH₂O), length, mass, rotational speed, power, current, lifetime, and noise in dB(A) or ≈ sone.
- Derived rows: airflow and pressure per watt, NSPR per kg and per litre.
- Pictures with a large-view modal; replace any picture with your own (stored only in your browser).
- Light / dark / auto theme, CSV export, double-click a cell to correct a value locally.

Everything you change is kept in your browser's localStorage; **Full reset** clears it.

## Data

Prices are the lowest Geizhals.at offer (Austria, EUR incl. VAT, excl. shipping) as found on **2026-12-20**; each price links to its Geizhals page for current offers.

Every value was checked against the product's noctua.at specification page on **2026-12-20**; cooler NSPR scores come from [noctua.at/en/nspr](https://noctua.at/en/nspr). Specs can change, so check the linked noctua.at page before buying. Corrections are welcome as issues or pull requests (the data lives in the `DATA` object in `index.html`).

## Use offline

Download `index.html` and open it in a browser. Everything except the pictures works without internet.

## License

Code: MIT (see `LICENSE`). Product data are factual specifications published by Noctua; pictures are not part of this repository.

## Testing

`python3 tests/check.py` (needs `pip install playwright && playwright install chromium`): loads `index.html` at 1920x1080 and checks for JS errors, truncated row labels, table fit, the price row and a filter. Exits non-zero on failure.
