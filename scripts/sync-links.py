#!/usr/bin/env python3
"""
Tự động đồng bộ link Affiliate từ affiliate-links.csv vào:
- data/products.js
- data/config.js
- index.html (phần HTML pre-rendered chuẩn SEO)
"""

import csv
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "affiliate-links.csv")
PRODUCTS_JS = os.path.join(ROOT, "data", "products.js")
CONFIG_JS = os.path.join(ROOT, "data", "config.js")
INDEX_HTML = os.path.join(ROOT, "index.html")


def load_links():
    links = {}
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = (row.get("ma_vi_tri") or "").strip()
            if not key:
                continue
            links[key] = {
                "shopee": (row.get("link_shopee_aff_cua_anh") or "").strip(),
                "tiktok": (row.get("link_tiktok_cua_anh") or "").strip(),
            }
    return links


def replace_nth_field(text, field_name, index_0, new_val):
    if not new_val:
        return text
    pattern = re.compile(rf"({field_name}\s*:\s*')([^']*)(')")
    matches = list(pattern.finditer(text))
    if index_0 >= len(matches):
        return text
    m = matches[index_0]
    return text[: m.start(2)] + new_val + text[m.end(2) :]


def main():
    links = load_links()
    updated = 0

    with open(PRODUCTS_JS, "r", encoding="utf-8") as f:
        prod_js = f.read()

    # Order of shopeeUrl / tiktokUrl occurrences in data/products.js:
    # 0..9 = prod_1..prod_10
    # 10..12 = scents (cedar->prod_1, whitetea->scent_diff, ocean->shop_scent)
    # 13..15 = combos (vf3->combo_vf3, vf56->prod_2, vf789->shop_ev)
    # 16..18 = guides (vf3->prod_4, perfume->prod_1, charger->prod_3)
    slot_map = [
        "prod_1", "prod_2", "prod_3", "prod_4", "prod_5", "prod_6",
        "prod_7", "prod_8", "prod_9", "prod_10",
        "prod_1", "scent_diff", "shop_scent",
        "combo_vf3", "prod_2", "shop_ev",
        "prod_4", "prod_1", "prod_3",
    ]

    for idx, key in enumerate(slot_map):
        entry = links.get(key, {})
        if entry.get("shopee"):
            prod_js = replace_nth_field(prod_js, "shopeeUrl", idx, entry["shopee"])
            updated += 1
        if entry.get("tiktok"):
            prod_js = replace_nth_field(prod_js, "tiktokUrl", idx, entry["tiktok"])
            updated += 1

    with open(PRODUCTS_JS, "w", encoding="utf-8") as f:
        f.write(prod_js)

    # Update config.js store links if shop_scent / shop_ev / tiktok provided
    with open(CONFIG_JS, "r", encoding="utf-8") as f:
        cfg_js = f.read()

    store_shopee = links.get("shop_ev", {}).get("shopee") or links.get("prod_1", {}).get("shopee")
    store_tiktok = next((v["tiktok"] for v in links.values() if v.get("tiktok")), "")

    if store_shopee:
        cfg_js = re.sub(r"(shopeeStoreUrl\s*:\s*')[^']*(')", rf"\g<1>{store_shopee}\g<2>", cfg_js)
    if store_tiktok:
        cfg_js = re.sub(r"(tiktokProfileUrl\s*:\s*')[^']*(')", rf"\g<1>{store_tiktok}\g<2>", cfg_js)

    with open(CONFIG_JS, "w", encoding="utf-8") as f:
        f.write(cfg_js)

    # Update pre-rendered Shopee & TikTok links in index.html so SEO HTML matches JS 1-to-1
    with open(INDEX_HTML, "r", encoding="utf-8") as f:
        html = f.read()

    html_shopee_targets = [
        "prod_1", "prod_2", "prod_3", "prod_4", "prod_5", "prod_6",
        "prod_7", "prod_8", "prod_9", "prod_10",
        "combo_vf3", "prod_2", "shop_ev",
    ]
    shopee_anchor_re = re.compile(
        r'(<a class="btn btn--shopee btn--sm" href=")([^"]*)(" target="_blank" rel="sponsored noopener noreferrer">Mua Shopee ↗</a>)'
    )
    matches = list(shopee_anchor_re.finditer(html))
    for idx in reversed(range(min(len(matches), len(html_shopee_targets)))):
        key = html_shopee_targets[idx]
        url = links.get(key, {}).get("shopee")
        if url:
            m = matches[idx]
            html = html[: m.start(2)] + url + html[m.end(2) :]

    tiktok_anchor_re = re.compile(
        r'(<a class="btn btn--tiktok btn--sm" href=")([^"]*)(" target="_blank" rel="sponsored noopener noreferrer">TikTok Shop ↗</a>)'
    )
    t_matches = list(tiktok_anchor_re.finditer(html))
    for idx in reversed(range(min(len(t_matches), len(html_shopee_targets)))):
        key = html_shopee_targets[idx]
        url = links.get(key, {}).get("tiktok") or store_tiktok
        if url:
            m = t_matches[idx]
            html = html[: m.start(2)] + url + html[m.end(2) :]

    if store_shopee:
        html = re.sub(
            r'(data-shopee-store href=")[^"]*(")',
            rf"\g<1>{store_shopee}\g<2>",
            html,
        )
    if store_tiktok:
        html = re.sub(
            r'(data-tiktok-profile href=")[^"]*(")',
            rf"\g<1>{store_tiktok}\g<2>",
            html,
        )

    with open(INDEX_HTML, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Sync complete. Applied {updated} affiliate link updates.")


if __name__ == "__main__":
    main()
