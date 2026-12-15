#!/usr/bin/env python3
"""
Tự động đồng bộ link Affiliate từ affiliate-links.csv vào data/products.js & data/config.js,
đồng thời pre-render toàn bộ 26 sản phẩm + JSON-LD Product Schema vào index.html cho SEO Google.
"""

import csv
import html as html_lib
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "affiliate-links.csv")
PRODUCTS_JS = os.path.join(ROOT, "data", "products.js")
CONFIG_JS = os.path.join(ROOT, "data", "config.js")
INDEX_HTML = os.path.join(ROOT, "index.html")
SITE_URL = "https://nguyentaiduc97.github.io/vf-gear-demo/"


def load_csv_links():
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
    pattern = re.compile(rf"({field_name}\s*:\s*')([^']*)(')")
    matches = list(pattern.finditer(text))
    if index_0 >= len(matches):
        return text
    m = matches[index_0]
    return text[: m.start(2)] + new_val + text[m.end(2) :]


def load_store_data_via_node():
    script = (
        "global.window={};"
        f"require({json.dumps(PRODUCTS_JS)});"
        "console.log(JSON.stringify(global.window.STORE_DATA));"
    )
    out = subprocess.check_output(["node", "-e", script], text=True)
    return json.loads(out)


def fmt_vnd(n):
    return f"{int(n):,}".replace(",", ".") + "đ"


def render_product_card(p):
    discount = round((1 - p["price"] / p["oldPrice"]) * 100)
    esc = html_lib.escape
    fallback = esc(p.get("fallbackImage") or "assets/images/hero-cabin.webp")
    tags = "".join(f'<span class="car-tag">{esc(c)}</span>' for c in p["cars"][:4])
    if len(p["cars"]) > 4:
        tags += f'<span class="car-tag">+{len(p["cars"]) - 4}</span>'
    btns = []
    if p.get("shopeeUrl"):
        btns.append(
            f'<a class="btn btn--shopee btn--sm" href="{esc(p["shopeeUrl"])}" target="_blank" rel="sponsored noopener noreferrer">Mua Shopee ↗</a>'
        )
    if p.get("tiktokUrl"):
        btns.append(
            f'<a class="btn btn--tiktok btn--sm" href="{esc(p["tiktokUrl"])}" target="_blank" rel="sponsored noopener noreferrer">TikTok Shop ↗</a>'
        )
    single_cls = " card-actions--single" if len(btns) == 1 else ""
    return f"""          <article class="product-card">
            <div class="product-card__media" data-qv="{p['id']}">
              <img src="{esc(p['image'])}" alt="{esc(p['name'])}" width="800" height="800" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.onerror=null;this.src='{fallback}'" />
              <span class="badge badge--left">{esc(p['badge'])}</span>
              <span class="badge badge--right">-{discount}%</span>
            </div>
            <div class="product-card__body">
              <div>
                <div class="product-card__meta"><span>{esc(p['category'])}</span><span><span class="rating-star">★ {p['rating']}</span> · Đã bán {esc(str(p['sold']))}</span></div>
                <h3 class="product-card__title" data-qv="{p['id']}">{esc(p['name'])}</h3>
                <p class="product-card__highlight">{esc(p['highlight'])}</p>
                <div class="car-tags">{tags}</div>
              </div>
              <div class="price-box">
                <div class="price-row"><span class="price-now">{fmt_vnd(p['price'])}</span><span class="price-old">{fmt_vnd(p['oldPrice'])}</span></div>
                <div class="card-actions{single_cls}">
                  {"".join(btns)}
                </div>
              </div>
            </div>
          </article>"""


def render_combo_cards(combos):
    esc = html_lib.escape
    cards = []
    for c in combos:
        feat = " combo-card--featured" if c.get("featured") else ""
        badge_prefix = "Phổ biến nhất · " if c.get("featured") else ""
        sub_color = "#94a3b8" if c.get("featured") else "var(--text-muted)"
        price_color = "color:#fff;" if c.get("featured") else ""
        items_html = "".join(
            f'                <li><span class="combo-check">✓</span><span>{esc(it)}</span></li>\n'
            for it in c["items"]
        )
        btns = []
        if c.get("shopeeUrl"):
            btns.append(
                f'<a class="btn btn--shopee btn--sm" href="{esc(c["shopeeUrl"])}" target="_blank" rel="sponsored noopener noreferrer">Mua Shopee ↗</a>'
            )
        if c.get("tiktokUrl"):
            btns.append(
                f'<a class="btn btn--tiktok btn--sm" href="{esc(c["tiktokUrl"])}" target="_blank" rel="sponsored noopener noreferrer">TikTok Shop ↗</a>'
            )
        single_cls = " card-actions--single" if len(btns) == 1 else ""
        cards.append(f"""          <article class="combo-card{feat}">
            <div>
              <span class="combo-badge">{badge_prefix}{esc(c['save'])}</span>
              <h3>{esc(c['title'])}</h3>
              <p>{esc(c['subtitle'])}</p>
              <ul class="combo-list">
{items_html.rstrip()}
              </ul>
            </div>
            <div class="combo-foot">
              <div style="margin-bottom:12px;">
                <small style="color:{sub_color};display:block;font-size:12px;">Tham khảo trọn bộ</small>
                <strong style="font-size:20px;{price_color}">{fmt_vnd(c['price'])}</strong>
              </div>
              <div class="card-actions{single_cls}" style="margin-top:0;">
                {"".join(btns)}
              </div>
            </div>
          </article>""")
    return "\n\n".join(cards)


def build_product_schema(products):
    items = []
    for idx, p in enumerate(products, start=1):
        img = p["image"]
        if not img.startswith("http"):
            img = SITE_URL + img.lstrip("/")
        items.append(
            {
                "@type": "ListItem",
                "position": idx,
                "item": {
                    "@type": "Product",
                    "name": p["name"],
                    "sku": p["sku"],
                    "image": img,
                    "description": p["desc"],
                    "brand": {"@type": "Brand", "name": "VF Gear Studio"},
                    "aggregateRating": {
                        "@type": "AggregateRating",
                        "ratingValue": str(p["rating"]),
                        "reviewCount": str(p["reviews"]),
                    },
                    "offers": {
                        "@type": "Offer",
                        "priceCurrency": "VND",
                        "price": str(p["price"]),
                        "availability": "https://schema.org/InStock",
                        "url": f"{SITE_URL}#catalog",
                    },
                },
            }
        )
    return items


def main():
    links = load_csv_links()

    # 1. Sync CSV links into data/products.js
    with open(PRODUCTS_JS, "r", encoding="utf-8") as f:
        prod_js = f.read()

    slot_map = (
        [f"prod_{i}" for i in range(1, 27)]
        + ["prod_1", "scent_diff", "shop_scent"]
        + ["combo_vf3", "prod_2", "shop_ev"]
        + ["prod_4", "prod_1", "prod_3"]
    )
    updated = 0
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

    # 2. Sync config.js store links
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

    # 3. Parse full STORE_DATA and pre-render SEO HTML + JSON-LD into index.html
    store_data = load_store_data_via_node()
    products = store_data["products"]
    combos = store_data["combos"]

    with open(INDEX_HTML, "r", encoding="utf-8") as f:
        html = f.read()

    # Update JSON-LD ItemList
    ld_re = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
    m_ld = ld_re.search(html)
    assert m_ld, "JSON-LD script not found in index.html"
    ld_obj = json.loads(m_ld.group(2))
    for node in ld_obj["@graph"]:
        if node.get("@type") == "ItemList":
            node["numberOfItems"] = len(products)
            node["itemListElement"] = build_product_schema(products)
    new_ld = "\n  " + json.dumps(ld_obj, ensure_ascii=False, indent=2).replace("\n", "\n  ") + "\n  "
    html = html[: m_ld.start(2)] + new_ld + html[m_ld.end(2) :]

    # Update resultCount text
    html = re.sub(
        r'(<span id="resultCount">)[^<]*(</span>)',
        rf"\g<1>Hiển thị {len(products)} phụ kiện tuyển chọn\g<2>",
        html,
    )

    # Replace pre-rendered productGrid content
    grid_re = re.compile(
        r'(<div id="productGrid" class="product-grid">)(.*?)(</div>\s*</div>\s*</section>\s*<!-- Dark Luxury Car Scent)',
        re.S,
    )
    m_grid = grid_re.search(html)
    assert m_grid, "productGrid block not found in index.html"
    cards_html = "\n" + "\n\n".join(render_product_card(p) for p in products) + "\n        "
    html = html[: m_grid.start(2)] + cards_html + html[m_grid.end(2) :]

    # Replace pre-rendered combo-grid content
    combo_re = re.compile(
        r'(<div class="combo-grid">)(.*?)(</div>\s*</div>\s*</section>\s*<!-- SEO Editorial Buying Guides)',
        re.S,
    )
    m_combo = combo_re.search(html)
    assert m_combo, "combo-grid block not found in index.html"
    combos_html = "\n" + render_combo_cards(combos) + "\n        "
    html = html[: m_combo.start(2)] + combos_html + html[m_combo.end(2) :]

    if store_shopee:
        html = re.sub(r'(data-shopee-store href=")[^"]*(")', rf"\g<1>{store_shopee}\g<2>", html)
    if store_tiktok:
        html = re.sub(r'(data-tiktok-profile href=")[^"]*(")', rf"\g<1>{store_tiktok}\g<2>", html)

    with open(INDEX_HTML, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Sync & SEO build complete: {len(products)} products, {len(combos)} combos, {updated} link syncs.")


if __name__ == "__main__":
    main()
