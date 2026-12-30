#!/usr/bin/env python3
"""
Bộ sinh & đồng bộ SEO toàn trang cho VF Gear Studio:
1. Đồng bộ link từ affiliate-links.csv vào data/products.js & data/config.js
2. Pre-render 26 sản phẩm + JSON-LD Schema vào trang chủ index.html
3. Sinh tự động 4 chuyên trang chuẩn SEO Google (Silo Topic Clusters):
   - phu-kien-vf3/index.html
   - phu-kien-vf5/index.html
   - nuoc-hoa-o-to/index.html
   - sac-va-cuu-ho-xe-dien/index.html
4. Sinh trang 404.html, sitemap.xml (đủ 5 trang + ảnh) và llms.txt (chuẩn AI Search 2026)
"""

import csv
import datetime
import html as html_lib
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "affiliate-links.csv")
QUEUE_CSV = os.path.join(ROOT, "new-products-queue.csv")
PRODUCTS_JS = os.path.join(ROOT, "data", "products.js")
CONFIG_JS = os.path.join(ROOT, "data", "config.js")
NEWS_JSON = os.path.join(ROOT, "data", "news.json")
INDEX_HTML = os.path.join(ROOT, "index.html")
SITEMAP_XML = os.path.join(ROOT, "sitemap.xml")
LLMS_TXT = os.path.join(ROOT, "llms.txt")
NOT_FOUND_HTML = os.path.join(ROOT, "404.html")
SITE_URL = "https://nguyentaiduc97.github.io/vf-gear-demo/"
HOTLINE_RAW = "0388980943"
HOTLINE_DISPLAY = "0388 980 943"
HOTLINE_E164 = "+84-388-980-943"
TODAY = datetime.date.today().isoformat()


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


def resolve_asset(path, prefix=""):
    if path.startswith("http"):
        return path
    return prefix + path


def render_product_card(p, asset_prefix=""):
    esc = html_lib.escape
    img_src = resolve_asset(p["image"], asset_prefix)
    fallback = esc(resolve_asset(p.get("fallbackImage") or "assets/images/hero-cabin.webp", asset_prefix))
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
              <img src="{esc(img_src)}" alt="{esc(p['name'])}" width="800" height="800" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.onerror=null;this.src='{fallback}'" />
              <span class="badge badge--left">{esc(p['badge'])}</span>
            </div>
            <div class="product-card__body">
              <div>
                <div class="product-card__meta"><span>{esc(p['category'])}</span><span>Giá tham khảo</span></div>
                <h3 class="product-card__title" data-qv="{p['id']}">{esc(p['name'])}</h3>
                <p class="product-card__highlight">{esc(p['highlight'])}</p>
                <div class="car-tags">{tags}</div>
              </div>
              <div class="price-box">
                <div class="price-row"><span class="price-now">~{fmt_vnd(p['price'])}</span></div>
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


def build_product_schema(products, page_url):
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
                    "offers": {
                        "@type": "Offer",
                        "priceCurrency": "VND",
                        "price": str(p["price"]),
                        "availability": "https://schema.org/InStock",
                        "url": page_url,
                    },
                },
            }
        )
    return items


SEO_PAGES = [
    {
        "slug": "phu-kien-vf3",
        "title": "Phụ Kiện VinFast VF 3 Chuẩn Form 2026: Top Món Nên Lắp Khi Mới Nhận Xe",
        "meta_desc": "Tổng hợp phụ kiện VinFast VF 3 chuẩn form 100%: thảm sàn TPE HUVI, hộp bệ tỳ tay, ốp bậc cửa Titan, dán cường lực màn hình, bạt phủ 3 lớp & nước hoa khử mùi xe mới.",
        "breadcrumb": "Phụ kiện VinFast VF 3",
        "eyebrow": "Chuyên trang VinFast VF 3 · Cập nhật 2026",
        "h1": "Phụ kiện VinFast VF 3 chuẩn form — Checklist thiết yếu khi mới nhận xe",
        "lead": "Tuyển chọn những món phụ kiện thực dụng nhất dành riêng cho Mini SUV VinFast VF 3: lắp zin không khoan cắt, bảo vệ nội thất bền đẹp và giữ trọn bảo hành chính hãng.",
        "filter_ids": [2, 4, 11, 18, 19, 21, 8, 10, 20, 1, 7, 23],
        "guide_html": """
        <h2>Mới nhận xe VinFast VF 3 nên lắp phụ kiện theo thứ tự nào để không tốn tiền oan?</h2>
        <p>Với đặc thù là dòng xe điện đô thị gọn nhẹ, khoang nội thất của <strong>VinFast VF 3</strong> được tối giản để tối ưu giá bán. Thay vì độ tràn lan tốn hàng chục triệu đồng, kinh nghiệm từ cộng đồng chủ xe VF 3 cho thấy chỉ cần ưu tiên 3 nhóm phụ kiện sau ngay tuần đầu:</p>
        <div class="table-scroll">
          <table class="spec-table">
            <thead>
              <tr><th>Mức độ ưu tiên</th><th>Phụ kiện VF 3 nên lắp</th><th>Công dụng thực tế</th><th>Ngân sách tham khảo</th></tr>
            </thead>
            <tbody>
              <tr><td><strong>Bắt buộc ngày đầu</strong></td><td>Thảm sàn TPE 3D HUVI + Dán cường lực màn hình 10 inch</td><td>Chống nước, chống bẩn sàn nỉ zin, chống xước dăm màn hình cảm ứng</td><td>~1.400.000đ</td></tr>
              <tr><td><strong>Nên lắp tuần đầu</strong></td><td>Hộp bệ tỳ tay trung tâm + Miếng lót hộc cửa + Ốp bậc cửa Titan</td><td>Thêm hộc để đồ, chống kêu lạch cạch, chống trầy sơn bậc lên xuống</td><td>~870.000đ</td></tr>
              <tr><td><strong>Chống nóng &amp; An toàn</strong></td><td>Rèm che nắng nam châm + Bạt phủ 3 lớp + Bơm lốp 70mai TP10</td><td>Giảm nhiệt khoang xe, phòng sự cố lốp khi đi xa vì VF 3 không có lốp dự phòng</td><td>~1.500.000đ</td></tr>
            </tbody>
          </table>
        </div>
        <h3>Lưu ý giữ nguyên bảo hành xe điện VinFast VF 3</h3>
        <p>Tất cả các món trong danh sách trên đều là dạng <strong>Plug &amp; Play (đặt vừa form, dán keo 3M hoặc cắm cổng zin)</strong>, tuyệt đối không trích dây điện cao áp hay khoan đục thân vỏ, đảm bảo không ảnh hưởng chính sách bảo hành của hãng.</p>
        """,
        "faqs": [
            ("Tổng chi phí lắp đủ phụ kiện thiết yếu cho VinFast VF 3 hết khoảng bao nhiêu?", "Nếu tập trung vào các món thực dụng (thảm sàn TPE, bệ tỳ tay, dán màn hình, ốp bậc cửa, nước hoa khử mùi và rèm nam châm), tổng ngân sách chỉ khoảng 2,5 – 3 triệu đồng."),
            ("Thảm sàn TPE cho VF 3 có bị mùi nhựa khi đậu ngoài nắng không?", "Thảm TPE nguyên sinh cao cấp (như HUVI đúc khuôn) hoàn toàn không có mùi nhựa tái chế khi phơi nắng và rất dễ tháo ra xịt rửa khô trong 2 phút."),
        ],
    },
    {
        "slug": "phu-kien-vf5",
        "title": "Phụ Kiện VinFast VF 5 & Herio Green Chuẩn Form: Bền Đẹp Cho Xe Gia Đình & Dịch Vụ",
        "meta_desc": "Danh sách phụ kiện VinFast VF 5 Plus và Herio Green chuẩn form: thảm sàn TPE 3D, thảm lót cốp MAXXCAR, bạt phủ 3 lớp, rèm che nắng nam châm, bọc vô lăng D-Cut và camera 4K.",
        "breadcrumb": "Phụ kiện VF 5 / Herio Green",
        "eyebrow": "Chuyên trang VinFast VF 5 & Herio Green",
        "h1": "Phụ kiện VinFast VF 5 / Herio Green — Tối ưu cho xe gia đình & chạy dịch vụ",
        "lead": "Bộ phụ kiện chuẩn form giúp khoang xe VF 5 sạch sẽ, mát mẻ, bảo vệ nội thất bền bỉ qua hàng chục nghìn km đi phố và đường dài.",
        "filter_ids": [2, 12, 17, 8, 10, 19, 20, 5, 1, 15, 22, 23],
        "guide_html": """
        <h2>So sánh phụ kiện nên lắp cho VF 5 xe gia đình vs Herio Green chạy dịch vụ</h2>
        <p>Dù dùng chung kích thước thân vỏ, nhu cầu trang bị giữa chủ xe <strong>VinFast VF 5 gia đình</strong> và anh em chạy dịch vụ <strong>Herio Green</strong> có sự khác biệt rõ rệt về độ ưu tiên:</p>
        <div class="table-scroll">
          <table class="spec-table">
            <thead>
              <tr><th>Nhu cầu sử dụng</th><th>Combo phụ kiện ưu tiên</th><th>Lý do nên trang bị sớm</th></tr>
            </thead>
            <tbody>
              <tr><td><strong>VF 5 Xe gia đình</strong></td><td>Thảm TPE + Lót cốp MAXXCAR + Rèm nam châm + Nước hoa Trà Trắng + Cam 4K</td><td>Giữ xe sạch không mùi, chống say xe cho trẻ nhỏ và chống nắng mùa hè hiệu quả.</td></tr>
              <tr><td><strong>Herio Green / Chạy dịch vụ</strong></td><td>Thảm TPE dễ xịt rửa + Gối tựa lưng cao su non + Bọc vô lăng D-Cut + Bơm lốp 70mai</td><td>Lái xe 8–10 tiếng/ngày đỡ mỏi lưng cổ, vệ sinh sàn nhanh giữa các cuốc khách.</td></tr>
            </tbody>
          </table>
        </div>
        <h3>Mẹo chọn thảm lót cốp và bọc vô lăng đúng đời VF 5</h3>
        <p>Vô lăng VinFast VF 5 có thiết kế <strong>D-Cut đáy phẳng (size 36–38cm)</strong>, vì vậy cần chọn đúng dòng bọc vô lăng chữ D để ôm sát tay lái và không bị trượt khi đánh lái gấp.</p>
        """,
        "faqs": [
            ("Phụ kiện VinFast VF 5 có dùng chung được cho Herio Green không?", "Hầu hết phụ kiện nội thất như thảm sàn TPE, thảm taplo, rèm che nắng nam châm, bạt phủ 3 lớp và bọc vô lăng D-Cut của VF 5 đều lắp vừa chuẩn form cho Herio Green."),
            ("Chạy VF 5 dịch vụ nên chọn loại nước hoa ô tô nào để khách dễ chịu?", "Nên chọn sáp thơm Areon Ken hoặc nước hoa tinh dầu Trà Trắng / Cà Phê dịu nhẹ, giúp khử mùi đồ ăn và mồ hôi nhanh mà không làm khách say xe."),
        ],
    },
    {
        "slug": "nuoc-hoa-o-to",
        "title": "Top Nước Hoa Ô Tô Cao Cấp Cho Xe Điện 2026: Khử Mùi Xe Mới, Chống Say Xe",
        "meta_desc": "Đánh giá top nước hoa ô tô, sáp thơm Areon Ken Bulgaria, nước hoa tinh dầu Hetras và máy khuếch tán phun sương AI không cồn, an toàn cho khoang xe điện VinFast.",
        "breadcrumb": "Nước hoa ô tô & Khử mùi",
        "eyebrow": "Cẩm nang hương thơm khoang lái",
        "h1": "Nước hoa ô tô cho xe điện — Khử mùi nhựa mới, thư giãn & chống say xe",
        "lead": "Khoang xe điện VinFast kín gió và vận hành cực êm. Lựa chọn tinh dầu không cồn hoặc sáp thơm nhập khẩu châu Âu giúp khoang xe luôn sang trọng, thoáng mũi suốt 45–60 ngày.",
        "filter_ids": [1, 7, 6, 14, 16, 9],
        "guide_html": """
        <h2>So sánh 4 dòng nước hoa ô tô được chủ xe điện VinFast ưa chuộng nhất</h2>
        <div class="table-scroll">
          <table class="spec-table">
            <thead>
              <tr><th>Dòng sản phẩm</th><th>Cơ chế tỏa hương</th><th>Độ bền mùi</th><th>Phù hợp nhất với</th></tr>
            </thead>
            <tbody>
              <tr><td><strong>Tinh dầu Hetras cao cấp</strong></td><td>Khuếch tán tự nhiên không cồn</td><td>45–60 ngày</td><td>Chủ xe thích mùi dịu nhẹ, sang trọng, không gây say xe</td></tr>
              <tr><td><strong>Máy phun sương AI tự động</strong></td><td>Cảm biến rung bật/tắt theo xe</td><td>60–90 ngày/lọ</td><td>VF 6, VF 7, VF 8, VF 9 thích công nghệ &amp; khử mùi nhanh</td></tr>
              <tr><td><strong>Sáp thơm Areon Ken (Bulgaria)</strong></td><td>Sáp khô đặt hộc ly an toàn</td><td>60–75 ngày</td><td>Xe gia đình, xe dịch vụ (không sợ đổ tràn khi chạy xóc)</td></tr>
              <tr><td><strong>Kẹp cửa gió AREON chính hãng</strong></td><td>Khuếch tán theo luồng gió điều hòa</td><td>40–50 ngày</td><td>Chủ xe thích gọn gàng, không chiếm diện tích taplo</td></tr>
            </tbody>
          </table>
        </div>
        <h3>3 nguyên tắc chọn nước hoa không bị nồng gắt dưới nắng nóng 40°C</h3>
        <p>Thứ nhất, tránh nước hoa pha cồn giá rẻ dễ bay hơi gắt và hại nhựa taplo. Thứ hai, ưu tiên nốt <strong>Trà Trắng / Cam Chanh / Biển Xanh</strong> nếu xe chở trẻ nhỏ hoặc người hay say xe. Thứ ba, kết hợp vệ sinh ghế da bằng <strong>Sonax</strong> định kỳ 2 tháng/lần để khử sạch mùi gốc thay vì chỉ che mùi.</p>
        """,
        "faqs": [
            ("Nước hoa ô tô để trên taplo trời nắng có bị nổ hay chảy không?", "Các dòng nước hoa tinh dầu không cồn vỏ thủy tinh dày, kẹp cửa gió nhôm hoặc sáp khô Areon Ken đều chịu nhiệt khoang xe rất tốt; vẫn nên kết hợp dù che nắng kính lái khi đậu ngoài trời lâu."),
            ("Mùi nước hoa nào giúp chống say xe tốt nhất trên xe điện?", "Các nốt hương tự nhiên mát nhẹ như Trà Trắng, Cam Chanh, Bạc Hà hoặc Sáp Cà Phê Areon Ken là lựa chọn hàng đầu giúp người ngồi sau tỉnh táo và dễ chịu."),
        ],
    },
    {
        "slug": "sac-va-cuu-ho-xe-dien",
        "title": "Sạc Di Động VinFast 7kW & Bộ Cứu Hộ Xe Điện: Bơm Lốp 70mai, Kích Bình 12V Baseus",
        "meta_desc": "Hướng dẫn chọn bộ sạc di động 3.5kW / 7kW GreenCharge cho xe điện VinFast, bộ kích bình ắc quy 12V Baseus, bơm lốp điện tử 70mai TP10 và cảm biến áp suất lốp TPMS.",
        "breadcrumb": "Sạc & Cứu hộ xe điện",
        "eyebrow": "Năng lượng & An toàn đường dài",
        "h1": "Bộ sạc di động 7kW & Trang bị cứu hộ bắt buộc phải có trên xe điện VinFast",
        "lead": "Chủ động sạc qua đêm tại nhà với bộ sạc Type-2 điều chỉnh dòng thông minh, đồng thời an tâm tuyệt đối trên cao tốc với bơm lốp 70mai và kích bình 12V Baseus.",
        "filter_ids": [3, 26, 24, 23, 22, 5, 25],
        "guide_html": """
        <h2>Nên chọn sạc di động 3.5kW hay 7kW cho xe điện VinFast tại nhà?</h2>
        <div class="table-scroll">
          <table class="spec-table">
            <thead>
              <tr><th>Tiêu chí</th><th>Sạc di động 3.5kW (16A)</th><th>Sạc di động 7kW (32A chỉnh dòng 8A–32A)</th></tr>
            </thead>
            <tbody>
              <tr><td><strong>Ổ cắm &amp; Đường dây</strong></td><td>Ổ dân dụng 220V (dây ≥ 2.5mm² + tiếp địa)</td><td>Nên đi CB riêng 40A &amp; dây ≥ 6.0mm² + tiếp địa</td></tr>
              <tr><td><strong>Tốc độ sạc qua đêm (8 tiếng)</strong></td><td>Nạp ~24–26 kWh (~140–180 km)</td><td>Nạp ~50–54 kWh (đầy 0–100% hầu hết VF 5 / VF 6 / VF 7)</td></tr>
              <tr><td><strong>Khuyên dùng cho</strong></td><td>VF 3, VF 5 đi phố dưới 100 km/ngày</td><td>VF 5, VF 6, VF 7, VF 8, VF 9 cần sạc nhanh linh hoạt</td></tr>
            </tbody>
          </table>
        </div>
        <h3>Vì sao chủ xe điện VinFast cần bộ kích bình 12V &amp; bơm lốp mini trong cốp?</h3>
        <p>Khác với nhiều người lầm tưởng, xe điện vẫn dùng <strong>ắc quy phụ 12V</strong> để đánh thức hệ thống máy tính và đóng rơ-le pin cao áp. Nếu bình 12V yếu đột ngột, xe sẽ không khởi động được — 1 bộ <strong>kích bình Baseus 1000A</strong> giúp xử lý trong 30 giây. Tương tự, vì xe điện không có lốp dự phòng nên <strong>bơm lốp điện tử 70mai TP10</strong> và <strong>cảm biến áp suất lốp TPMS</strong> là trang bị cực kỳ đáng tiền.</p>
        """,
        "faqs": [
            ("Dùng sạc di động 7kW chỉnh dòng có hại pin xe VinFast không?", "Không. Sạc AC 3.5kW–7kW là dòng sạc chậm tiêu chuẩn (Type-2) giúp pin giữ nhiệt độ mát và thậm chí tốt cho tuổi thọ pin hơn việc chỉ sạc nhanh DC công suất cao liên tục."),
            ("Bộ kích bình 12V Baseus có kích được cho VF 3, VF 5, VF 8 không?", "Có. Hệ thống bình phụ trên ô tô điện VinFast đều sử dụng điện áp 12V tiêu chuẩn, chỉ cần kẹp đúng cực đỏ (+) và đen (-) là kích hệ thống lên ngay lập tức."),
        ],
    },
]


def render_subpage(page_cfg, all_products, store_shopee):
    esc = html_lib.escape
    prod_by_id = {p["id"]: p for p in all_products}
    products = [prod_by_id[i] for i in page_cfg["filter_ids"] if i in prod_by_id]
    page_url = f"{SITE_URL}{page_cfg['slug']}/"

    schema_obj = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "@id": f"{page_url}#webpage",
                "url": page_url,
                "name": page_cfg["title"],
                "description": page_cfg["meta_desc"],
                "inLanguage": "vi-VN",
                "isPartOf": {"@id": f"{SITE_URL}#website"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Trang chủ", "item": SITE_URL},
                    {"@type": "ListItem", "position": 2, "name": page_cfg["breadcrumb"], "item": page_url},
                ],
            },
            {
                "@type": "ItemList",
                "name": page_cfg["h1"],
                "numberOfItems": len(products),
                "itemListElement": build_product_schema(products, page_url),
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in page_cfg["faqs"]
                ],
            },
        ],
    }

    cards_html = "\n\n".join(render_product_card(p, asset_prefix="../") for p in products)
    faqs_html = "\n".join(
        f"""          <details class="faq-item" open>
            <summary>{esc(q)}</summary>
            <p>{esc(a)}</p>
          </details>"""
        for q, a in page_cfg["faqs"]
    )
    other_links = "\n".join(
        f"""          <a class="seo-hub-card" href="../{p['slug']}/">
            <div>
              <span class="seo-hub-card__kicker">{esc(p['breadcrumb'])}</span>
              <h3>{esc(p['title'].split(':')[0])}</h3>
              <p>{esc(p['meta_desc'][:115])}...</p>
            </div>
            <span class="seo-hub-card__link">Xem chuyên trang →</span>
          </a>"""
        for p in SEO_PAGES
        if p["slug"] != page_cfg["slug"]
    )

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(page_cfg['title'])} | VF Gear Studio</title>
  <meta name="description" content="{esc(page_cfg['meta_desc'])}" />
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />
  <meta name="theme-color" content="#0B0F17" />
  <link rel="canonical" href="{page_url}" />
  <link rel="icon" type="image/svg+xml" href="../favicon.svg" />

  <meta property="og:locale" content="vi_VN" />
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="VF Gear Studio" />
  <meta property="og:title" content="{esc(page_cfg['title'])}" />
  <meta property="og:description" content="{esc(page_cfg['meta_desc'])}" />
  <meta property="og:url" content="{page_url}" />
  <meta property="og:image" content="{SITE_URL}assets/images/hero-cabin.jpg" />
  <meta name="twitter:card" content="summary_large_image" />

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../css/styles.css" />

  <script type="application/ld+json">
  {json.dumps(schema_obj, ensure_ascii=False, indent=2)}
  </script>
</head>
<body>
  <header class="site-header">
    <div class="container header__inner">
      <a href="../" class="brand" aria-label="Về trang chủ VF Gear Studio">
        <img src="../assets/images/logo.svg" alt="Logo VF Gear Studio" class="brand__logo" width="44" height="44" />
        <span class="brand__text">
          <span class="brand__name">VF GEAR <span class="brand__accent">STUDIO</span></span>
          <span class="brand__sub">Phụ kiện VinFast &amp; Nước hoa ô tô</span>
        </span>
      </a>

      <nav class="nav-links" aria-label="Điều hướng chính">
        <a href="../">Trang chủ (26 món)</a>
        <a href="../phu-kien-vf3/">Phụ kiện VF 3</a>
        <a href="../phu-kien-vf5/">Phụ kiện VF 5</a>
        <a href="../nuoc-hoa-o-to/">Nước hoa xe</a>
        <a href="../sac-va-cuu-ho-xe-dien/">Sạc &amp; Cứu hộ</a>
        <a href="../tin-tuc/" style="color:#E0C080;font-weight:700;">Tin tức xe điện</a>
      </nav>

      <div class="header__actions">
        <a class="btn btn--shopee btn--sm" href="{esc(store_shopee)}" target="_blank" rel="sponsored noopener noreferrer">Săn deal Shopee ↗</a>
      </div>
    </div>
  </header>

  <main>
    <section class="sub-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="../">Trang chủ</a>
          <span>/</span>
          <span aria-current="page">{esc(page_cfg['breadcrumb'])}</span>
        </nav>
        <p class="hero__kicker" style="margin-bottom:8px;">{esc(page_cfg['eyebrow'])}</p>
        <h1>{esc(page_cfg['h1'])}</h1>
        <p>{esc(page_cfg['lead'])}</p>
        <div style="display:flex;flex-wrap:wrap;gap:10px;">
          <a href="#san-pham" class="btn btn--gold">Xem {len(products)} sản phẩm gợi ý</a>
          <a href="#kinh-nghiem" class="btn btn--ghost-dark">Đọc bảng so sánh &amp; kinh nghiệm</a>
        </div>
      </div>
    </section>

    <section id="san-pham" class="section">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="section-eyebrow">Tuyển chọn chuẩn form</p>
            <h2>Top {len(products)} sản phẩm bán chạy &amp; đánh giá cao nhất</h2>
          </div>
          <a href="../#catalog" class="btn btn--outline btn--sm">← Xem toàn bộ 26 sản phẩm</a>
        </div>
        <div class="product-grid">
{cards_html}
        </div>
      </div>
    </section>

    <section id="kinh-nghiem" class="section section--warm">
      <div class="container">
        <article class="seo-prose">
          {page_cfg['guide_html'].strip()}
        </article>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="section-eyebrow">Giải đáp nhanh</p>
            <h2>Câu hỏi thường gặp</h2>
          </div>
        </div>
        <div class="faq-list">
{faqs_html}
        </div>
      </div>
    </section>

    <section class="section section--warm">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="section-eyebrow">Khám phá thêm</p>
            <h2>Các chuyên trang phụ kiện VinFast khác</h2>
          </div>
        </div>
        <div class="seo-hub-grid" style="grid-template-columns:repeat(auto-fit,minmax(240px,1fr));">
{other_links}
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container">
      <p style="margin:0 0 10px;font-size:12.5px;line-height:1.6;opacity:.85;">Liên kết Mua Shopee / TikTok Shop trên trang là liên kết tiếp thị: khi bạn mua qua liên kết, VF Gear Studio có thể nhận hoa hồng, giá bạn trả không đổi. Giá, đánh giá và lượt bán xem trực tiếp trên sàn. Sản phẩm là phụ kiện tương thích, không phải hàng chính hãng VinFast.</p>
      <div class="footer-bottom" style="padding-top:0;">
        <span>© 2026 VF Gear Studio — Tư vấn chọn phụ kiện chuẩn form: <a href="tel:{HOTLINE_RAW}" style="color:var(--gold);font-weight:700;">{HOTLINE_DISPLAY}</a> · <a href="https://zalo.me/{HOTLINE_RAW}" target="_blank" rel="noopener noreferrer" style="color:#60A5FA;font-weight:600;">Zalo ↗</a></span>
        <a href="../" style="color:var(--gold);font-weight:600;">← Quay lại trang chủ</a>
      </div>
    </div>
  </footer>

  <div class="contact-fab" aria-label="Liên hệ tư vấn nhanh">
    <a class="contact-fab__btn contact-fab__btn--zalo" href="https://zalo.me/{HOTLINE_RAW}" target="_blank" rel="noopener noreferrer">Zalo tư vấn</a>
    <a class="contact-fab__btn contact-fab__btn--phone" href="tel:{HOTLINE_RAW}">☎ {HOTLINE_DISPLAY}</a>
  </div>
</body>
</html>
"""


def render_404_page():
    return """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Không tìm thấy trang | VF Gear Studio</title>
  <meta name="robots" content="noindex, follow" />
  <link rel="icon" type="image/svg+xml" href="/vf-gear-demo/favicon.svg" />
  <link rel="stylesheet" href="/vf-gear-demo/css/styles.css" />
</head>
<body style="background:#0B0F17;color:#F8FAFC;min-height:100vh;display:grid;place-items:center;padding:24px;">
  <div style="max-width:520px;text-align:center;">
    <img src="/vf-gear-demo/assets/images/logo.svg" alt="VF Gear Studio" width="68" height="68" style="margin:0 auto 18px;" />
    <p style="color:#C8A464;font-size:12px;font-weight:700;letter-spacing:0.14em;text-transform:uppercase;margin:0 0 8px;">Lỗi 404</p>
    <h1 style="margin:0 0 12px;font-size:28px;">Trang bạn tìm không còn tồn tại</h1>
    <p style="color:#94A3B8;font-size:14.5px;margin:0 0 24px;">Mời bạn quay lại danh mục 26 phụ kiện chuẩn form VinFast &amp; nước hoa ô tô đang cập nhật mới nhất.</p>
    <div style="display:flex;flex-wrap:wrap;justify-content:center;gap:10px;">
      <a href="/vf-gear-demo/" class="btn btn--gold">Về trang chủ</a>
      <a href="/vf-gear-demo/tin-tuc/" class="btn btn--ghost-dark">Tin tức xe điện</a>
      <a href="/vf-gear-demo/phu-kien-vf3/" class="btn btn--ghost-dark">Phụ kiện VF 3</a>
      <a href="/vf-gear-demo/nuoc-hoa-o-to/" class="btn btn--ghost-dark">Nước hoa ô tô</a>
    </div>
  </div>
</body>
</html>
"""


def load_news_articles():
    if not os.path.exists(NEWS_JSON):
        return []
    with open(NEWS_JSON, "r", encoding="utf-8") as f:
        articles = json.load(f)
    return sorted(articles, key=lambda a: a.get("publishedAt", ""), reverse=True)


def fmt_date_vi(iso_date):
    try:
        dt = datetime.date.fromisoformat(iso_date[:10])
        return dt.strftime("%d/%m/%Y")
    except Exception:
        return iso_date


def render_news_card(article, asset_prefix="", link_prefix="tin-tuc/"):
    esc = html_lib.escape
    img_src = resolve_asset(article.get("coverImage", "assets/images/hero-cabin.webp"), asset_prefix)
    href = f"{link_prefix}{article['slug']}/"
    return f"""          <a class="news-card" href="{esc(href)}">
            <div class="news-card__media">
              <img src="{esc(img_src)}" alt="{esc(article.get('coverAlt', article['title']))}" width="800" height="500" loading="lazy" decoding="async" />
              <span class="news-card__cat">{esc(article.get('category', 'Tin xe điện'))}</span>
            </div>
            <div class="news-card__body">
              <div>
                <div class="news-card__meta">
                  <span>{esc(fmt_date_vi(article.get('publishedAt', TODAY)))}</span>
                  <span>·</span>
                  <span>{esc(article.get('readTime', '4 phút đọc'))}</span>
                </div>
                <h3 class="news-card__title">{esc(article['title'])}</h3>
                <p class="news-card__excerpt">{esc(article['excerpt'])}</p>
              </div>
              <span class="news-card__more">Đọc phân tích chi tiết →</span>
            </div>
          </a>"""


def render_news_hub(articles, store_shopee):
    esc = html_lib.escape
    page_url = f"{SITE_URL}tin-tuc/"
    cards_html = "\n\n".join(
        render_news_card(a, asset_prefix="../", link_prefix="") for a in articles
    )
    item_list_el = [
        {
            "@type": "ListItem",
            "position": idx,
            "url": f"{SITE_URL}tin-tuc/{a['slug']}/",
            "name": a["title"],
        }
        for idx, a in enumerate(articles, start=1)
    ]
    schema_obj = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "@id": f"{page_url}#webpage",
                "url": page_url,
                "name": "Tin Tức Xe Điện VinFast & Thị Trường Ô Tô Mới Nhất 2026 | VF Gear Studio",
                "description": "Cập nhật tin nóng xe điện VinFast, quy định sạc chung cư, đánh giá xe mới và kinh nghiệm chọn phụ kiện ô tô chuẩn form tiết kiệm chi phí.",
                "inLanguage": "vi-VN",
                "isPartOf": {"@id": f"{SITE_URL}#website"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Trang chủ", "item": SITE_URL},
                    {"@type": "ListItem", "position": 2, "name": "Tin tức xe điện", "item": page_url},
                ],
            },
            {
                "@type": "ItemList",
                "name": "Bài viết tin tức xe điện và ô tô mới nhất",
                "numberOfItems": len(articles),
                "itemListElement": item_list_el,
            },
        ],
    }

    silo_cards = "\n".join(
        f"""          <a class="seo-hub-card" href="../{p['slug']}/">
            <div>
              <span class="seo-hub-card__kicker">{esc(p['breadcrumb'])}</span>
              <h3>{esc(p['title'].split(':')[0])}</h3>
              <p>{esc(p['meta_desc'][:115])}...</p>
            </div>
            <span class="seo-hub-card__link">Xem chuyên trang →</span>
          </a>"""
        for p in SEO_PAGES
    )

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Tin Tức Xe Điện VinFast &amp; Thị Trường Ô Tô Mới Nhất 2026 | VF Gear Studio</title>
  <meta name="description" content="Cập nhật tin nóng xe điện VinFast, quy chuẩn sạc chung cư, xu hướng ô tô điện – hybrid Việt Nam và kinh nghiệm chọn phụ kiện chuẩn form giữ nguyên bảo hành." />
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />
  <meta name="theme-color" content="#0B0F17" />
  <link rel="canonical" href="{page_url}" />
  <link rel="icon" type="image/svg+xml" href="../favicon.svg" />

  <meta property="og:locale" content="vi_VN" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="VF Gear Studio" />
  <meta property="og:title" content="Tin Tức Xe Điện VinFast &amp; Thị Trường Ô Tô Mới Nhất 2026 | VF Gear Studio" />
  <meta property="og:description" content="Cập nhật tin nóng xe điện VinFast, chính sách sạc và kinh nghiệm độ phụ kiện thực dụng cho chủ xe." />
  <meta property="og:url" content="{page_url}" />
  <meta property="og:image" content="{SITE_URL}assets/images/hero-cabin.jpg" />
  <meta name="twitter:card" content="summary_large_image" />

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../css/styles.css" />

  <script type="application/ld+json">
  {json.dumps(schema_obj, ensure_ascii=False, indent=2)}
  </script>
</head>
<body>
  <header class="site-header">
    <div class="container header__inner">
      <a href="../" class="brand" aria-label="Về trang chủ VF Gear Studio">
        <img src="../assets/images/logo.svg" alt="Logo VF Gear Studio" class="brand__logo" width="44" height="44" />
        <span class="brand__text">
          <span class="brand__name">VF GEAR <span class="brand__accent">STUDIO</span></span>
          <span class="brand__sub">Phụ kiện VinFast &amp; Nước hoa ô tô</span>
        </span>
      </a>

      <nav class="nav-links" aria-label="Điều hướng chính">
        <a href="../">Trang chủ (26 món)</a>
        <a href="../phu-kien-vf3/">Phụ kiện VF 3</a>
        <a href="../phu-kien-vf5/">Phụ kiện VF 5</a>
        <a href="../nuoc-hoa-o-to/">Nước hoa xe</a>
        <a href="../sac-va-cuu-ho-xe-dien/">Sạc &amp; Cứu hộ</a>
        <a href="./" style="color:#E0C080;font-weight:700;">Tin tức xe điện</a>
      </nav>

      <div class="header__actions">
        <a class="btn btn--shopee btn--sm" href="{esc(store_shopee)}" target="_blank" rel="sponsored noopener noreferrer">Săn deal Shopee ↗</a>
      </div>
    </div>
  </header>

  <main>
    <section class="sub-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="../">Trang chủ</a>
          <span>/</span>
          <span aria-current="page">Tin tức xe điện &amp; Ô tô</span>
        </nav>
        <p class="hero__kicker" style="margin-bottom:8px;">Bản tin chọn lọc · Cập nhật liên tục 2026</p>
        <h1>Tin nóng xe điện VinFast, thị trường ô tô &amp; kinh nghiệm chủ xe</h1>
        <p>Tổng hợp nhanh các chuyển động mới nhất về xe điện, quy chuẩn trạm sạc, đánh giá mẫu xe mới và gợi ý phụ kiện chuẩn form thực dụng nhất.</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="section-eyebrow">Mới xuất bản</p>
            <h2>Tất cả bài viết ({len(articles)} bài)</h2>
          </div>
          <a href="../#catalog" class="btn btn--outline btn--sm">← Xem 26 phụ kiện chuẩn form</a>
        </div>
        <div class="news-grid">
{cards_html}
        </div>
      </div>
    </section>

    <section class="section section--warm">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="section-eyebrow">Danh mục phụ kiện</p>
            <h2>Chuyên trang phụ kiện chuẩn form theo dòng xe</h2>
          </div>
        </div>
        <div class="seo-hub-grid">
{silo_cards}
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container">
      <p style="margin:0 0 10px;font-size:12.5px;line-height:1.6;opacity:.85;">Liên kết Mua Shopee / TikTok Shop trên trang là liên kết tiếp thị: khi bạn mua qua liên kết, VF Gear Studio có thể nhận hoa hồng, giá bạn trả không đổi. Giá, đánh giá và lượt bán xem trực tiếp trên sàn. Sản phẩm là phụ kiện tương thích, không phải hàng chính hãng VinFast.</p>
      <div class="footer-bottom" style="padding-top:0;">
        <span>© 2026 VF Gear Studio — Tư vấn chọn phụ kiện chuẩn form: <a href="tel:{HOTLINE_RAW}" style="color:var(--gold);font-weight:700;">{HOTLINE_DISPLAY}</a> · <a href="https://zalo.me/{HOTLINE_RAW}" target="_blank" rel="noopener noreferrer" style="color:#60A5FA;font-weight:600;">Zalo ↗</a></span>
        <a href="../" style="color:var(--gold);font-weight:600;">← Quay lại trang chủ</a>
      </div>
    </div>
  </footer>

  <div class="contact-fab" aria-label="Liên hệ tư vấn nhanh">
    <a class="contact-fab__btn contact-fab__btn--zalo" href="https://zalo.me/{HOTLINE_RAW}" target="_blank" rel="noopener noreferrer">Zalo tư vấn</a>
    <a class="contact-fab__btn contact-fab__btn--phone" href="tel:{HOTLINE_RAW}">☎ {HOTLINE_DISPLAY}</a>
  </div>
</body>
</html>
"""


def render_news_article(article, all_articles, all_products, store_shopee):
    esc = html_lib.escape
    page_url = f"{SITE_URL}tin-tuc/{article['slug']}/"
    cover_rel = resolve_asset(article.get("coverImage", "assets/images/hero-cabin.webp"), "../../")
    cover_abs = article.get("coverImage", "assets/images/hero-cabin.webp")
    if not cover_abs.startswith("http"):
        cover_abs = SITE_URL + cover_abs.lstrip("/")

    prod_map = {p["id"]: p for p in all_products}
    rel_prods = [prod_map[i] for i in article.get("relatedProductIds", []) if i in prod_map]
    if not rel_prods:
        rel_prods = all_products[:4]
    prod_cards_html = "\n\n".join(render_product_card(p, asset_prefix="../../") for p in rel_prods)

    takeaways_li = "".join(f"            <li>{esc(t)}</li>\n" for t in article.get("takeaways", []))
    tags_html = "".join(f'<span class="article-tag">#{esc(tag)}</span>' for tag in article.get("tags", []))

    faqs = article.get("faqs", [])
    faqs_html = "\n".join(
        f"""          <details class="faq-item" open>
            <summary>{esc(q)}</summary>
            <p>{esc(a)}</p>
          </details>"""
        for q, a in faqs
    )

    other_articles = [a for a in all_articles if a["slug"] != article["slug"]][:3]
    other_cards_html = "\n\n".join(
        render_news_card(a, asset_prefix="../../", link_prefix="../") for a in other_articles
    )

    graph = [
        {
            "@type": "NewsArticle",
            "@id": f"{page_url}#article",
            "mainEntityOfPage": {"@type": "WebPage", "@id": page_url},
            "headline": article["title"],
            "description": article["metaDesc"],
            "image": [cover_abs],
            "datePublished": article["publishedAt"],
            "dateModified": article.get("updatedAt", article["publishedAt"]),
            "inLanguage": "vi-VN",
            "articleSection": article.get("category", "Tin tức xe điện"),
            "keywords": ", ".join(article.get("tags", [])),
            "author": {
                "@type": "Organization",
                "name": "Ban Biên Tập VF Gear Studio",
                "url": SITE_URL,
            },
            "publisher": {
                "@type": "Organization",
                "name": "VF Gear Studio",
                "url": SITE_URL,
                "logo": {"@type": "ImageObject", "url": f"{SITE_URL}assets/images/logo.svg"},
            },
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Trang chủ", "item": SITE_URL},
                {"@type": "ListItem", "position": 2, "name": "Tin tức xe điện", "item": f"{SITE_URL}tin-tuc/"},
                {"@type": "ListItem", "position": 3, "name": article["title"], "item": page_url},
            ],
        },
    ]
    if faqs:
        graph.append(
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in faqs
                ],
            }
        )

    schema_obj = {"@context": "https://schema.org", "@graph": graph}
    silo_slug = article.get("relatedSiloSlug", "phu-kien-vf3")
    silo_label = article.get("relatedSiloLabel", "Xem chuyên trang phụ kiện liên quan")

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(article['title'])} | VF Gear Studio</title>
  <meta name="description" content="{esc(article['metaDesc'])}" />
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />
  <meta name="theme-color" content="#0B0F17" />
  <link rel="canonical" href="{page_url}" />
  <link rel="icon" type="image/svg+xml" href="../../favicon.svg" />

  <meta property="og:locale" content="vi_VN" />
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="VF Gear Studio" />
  <meta property="og:title" content="{esc(article['title'])}" />
  <meta property="og:description" content="{esc(article['metaDesc'])}" />
  <meta property="og:url" content="{page_url}" />
  <meta property="og:image" content="{cover_abs}" />
  <meta property="article:published_time" content="{esc(article['publishedAt'])}" />
  <meta property="article:modified_time" content="{esc(article.get('updatedAt', article['publishedAt']))}" />
  <meta name="twitter:card" content="summary_large_image" />

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../../css/styles.css" />

  <script type="application/ld+json">
  {json.dumps(schema_obj, ensure_ascii=False, indent=2)}
  </script>
</head>
<body>
  <header class="site-header">
    <div class="container header__inner">
      <a href="../../" class="brand" aria-label="Về trang chủ VF Gear Studio">
        <img src="../../assets/images/logo.svg" alt="Logo VF Gear Studio" class="brand__logo" width="44" height="44" />
        <span class="brand__text">
          <span class="brand__name">VF GEAR <span class="brand__accent">STUDIO</span></span>
          <span class="brand__sub">Phụ kiện VinFast &amp; Nước hoa ô tô</span>
        </span>
      </a>

      <nav class="nav-links" aria-label="Điều hướng chính">
        <a href="../../">Trang chủ</a>
        <a href="../../phu-kien-vf3/">Phụ kiện VF 3</a>
        <a href="../../phu-kien-vf5/">Phụ kiện VF 5</a>
        <a href="../../nuoc-hoa-o-to/">Nước hoa xe</a>
        <a href="../../sac-va-cuu-ho-xe-dien/">Sạc &amp; Cứu hộ</a>
        <a href="../" style="color:#E0C080;font-weight:700;">Tin tức xe điện</a>
      </nav>

      <div class="header__actions">
        <a class="btn btn--shopee btn--sm" href="{esc(store_shopee)}" target="_blank" rel="sponsored noopener noreferrer">Săn deal Shopee ↗</a>
      </div>
    </div>
  </header>

  <main>
    <section class="sub-hero">
      <div class="container">
        <div class="article-shell">
          <nav class="breadcrumb" aria-label="Breadcrumb">
            <a href="../../">Trang chủ</a>
            <span>/</span>
            <a href="../">Tin tức xe điện</a>
            <span>/</span>
            <span aria-current="page">{esc(article.get('category', 'Tin nóng'))}</span>
          </nav>
          <p class="hero__kicker" style="margin-bottom:8px;">{esc(article.get('category', 'Tin nóng xe điện'))}</p>
          <h1>{esc(article['title'])}</h1>
          <div class="article-meta">
            <span>Biên tập: <strong>VF Gear Studio</strong></span>
            <span>·</span>
            <time datetime="{esc(article['publishedAt'])}">Cập nhật: {esc(fmt_date_vi(article['publishedAt']))}</time>
            <span>·</span>
            <span>{esc(article.get('readTime', '4 phút đọc'))}</span>
          </div>
          <p style="margin-bottom:0;">{esc(article['excerpt'])}</p>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="article-shell">
          <figure class="article-cover">
            <img src="{esc(cover_rel)}" alt="{esc(article.get('coverAlt', article['title']))}" width="1200" height="675" fetchpriority="high" />
            <figcaption>{esc(article.get('coverCaption', article.get('coverAlt', article['title'])))}</figcaption>
          </figure>

          <article class="seo-prose">
            <div class="article-takeaways">
              <h2>Điểm tin nhanh (Tóm tắt 30 giây)</h2>
              <ul>
{takeaways_li.rstrip()}
              </ul>
            </div>

{article['bodyHtml'].strip()}

            <div class="article-cta-box">
              <div>
                <h3>Cần tư vấn chọn phụ kiện chuẩn form theo đúng đời xe?</h3>
                <p>Nhắn Zalo hoặc gọi trực tiếp để được gợi ý combo tiết kiệm, lắp zin không ảnh hưởng bảo hành.</p>
              </div>
              <div style="display:flex;flex-wrap:wrap;gap:8px;">
                <a href="tel:{HOTLINE_RAW}" class="btn btn--gold btn--sm">☎ {HOTLINE_DISPLAY}</a>
                <a href="../../{esc(silo_slug)}/" class="btn btn--ghost-dark btn--sm">{esc(silo_label)} →</a>
              </div>
            </div>

            <div class="article-source">
              <strong>Minh bạch biên tập &amp; Nguồn tham khảo:</strong> {esc(article.get('sourceSummary', 'Tổng hợp và phân tích độc lập từ báo chí chuyên ngành ô tô Việt Nam bởi đội ngũ VF Gear Studio.'))}
            </div>

            <div class="article-tags">
              {tags_html}
            </div>
          </article>
        </div>
      </div>
    </section>

    <section id="phu-kien-goi-y" class="section section--warm">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="section-eyebrow">Phụ kiện gợi ý theo bài viết</p>
            <h2>Top {len(rel_prods)} phụ kiện chuẩn form nên trang bị kèm</h2>
          </div>
          <a href="../../{esc(silo_slug)}/" class="btn btn--outline btn--sm">{esc(silo_label)} →</a>
        </div>
        <div class="product-grid">
{prod_cards_html}
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="article-shell">
          <div class="section-head">
            <div>
              <p class="section-eyebrow">Giải đáp nhanh</p>
              <h2>Câu hỏi thường gặp</h2>
            </div>
          </div>
          <div class="faq-list">
{faqs_html}
          </div>
        </div>
      </div>
    </section>

    <section class="section section--warm">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="section-eyebrow">Đọc tiếp</p>
            <h2>Tin nóng xe điện khác</h2>
          </div>
          <a href="../" class="btn btn--outline btn--sm">Xem tất cả tin tức →</a>
        </div>
        <div class="news-grid">
{other_cards_html}
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container">
      <p style="margin:0 0 10px;font-size:12.5px;line-height:1.6;opacity:.85;">Liên kết Mua Shopee / TikTok Shop trên trang là liên kết tiếp thị: khi bạn mua qua liên kết, VF Gear Studio có thể nhận hoa hồng, giá bạn trả không đổi. Giá, đánh giá và lượt bán xem trực tiếp trên sàn. Sản phẩm là phụ kiện tương thích, không phải hàng chính hãng VinFast.</p>
      <div class="footer-bottom" style="padding-top:0;">
        <span>© 2026 VF Gear Studio — Tư vấn chọn phụ kiện chuẩn form: <a href="tel:{HOTLINE_RAW}" style="color:var(--gold);font-weight:700;">{HOTLINE_DISPLAY}</a> · <a href="https://zalo.me/{HOTLINE_RAW}" target="_blank" rel="noopener noreferrer" style="color:#60A5FA;font-weight:600;">Zalo ↗</a></span>
        <a href="../" style="color:var(--gold);font-weight:600;">← Về mục Tin tức</a>
      </div>
    </div>
  </footer>

  <div class="contact-fab" aria-label="Liên hệ tư vấn nhanh">
    <a class="contact-fab__btn contact-fab__btn--zalo" href="https://zalo.me/{HOTLINE_RAW}" target="_blank" rel="noopener noreferrer">Zalo tư vấn</a>
    <a class="contact-fab__btn contact-fab__btn--phone" href="tel:{HOTLINE_RAW}">☎ {HOTLINE_DISPLAY}</a>
  </div>
</body>
</html>
"""


def build_sitemap(products, articles):
    img_tags = []
    for p in products:
        if not p["image"].startswith("http"):
            img_tags.append(
                f"    <image:image>\n"
                f"      <image:loc>{SITE_URL}{p['image']}</image:loc>\n"
                f"      <image:title>{html_lib.escape(p['name'])}</image:title>\n"
                f"    </image:image>"
            )
    sub_urls = "\n".join(
        f"""  <url>
    <loc>{SITE_URL}{p['slug']}/</loc>
    <lastmod>{TODAY}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.9</priority>
  </url>"""
        for p in SEO_PAGES
    )
    news_hub_url = f"""  <url>
    <loc>{SITE_URL}tin-tuc/</loc>
    <lastmod>{TODAY}</lastmod>
    <changefreq>daily</changefreq>
    <priority>0.9</priority>
  </url>"""
    article_urls = []
    for a in articles:
        cov = a.get("coverImage", "assets/images/hero-cabin.webp")
        cov_abs = cov if cov.startswith("http") else f"{SITE_URL}{cov.lstrip('/')}"
        lastmod = a.get("updatedAt", a.get("publishedAt", TODAY))[:10]
        article_urls.append(
            f"""  <url>
    <loc>{SITE_URL}tin-tuc/{a['slug']}/</loc>
    <lastmod>{lastmod}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.8</priority>
    <image:image>
      <image:loc>{cov_abs}</image:loc>
      <image:title>{html_lib.escape(a['title'])}</image:title>
    </image:image>
  </url>"""
        )
    all_news_xml = "\n".join([news_hub_url] + article_urls)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
  <url>
    <loc>{SITE_URL}</loc>
    <lastmod>{TODAY}</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
    <image:image>
      <image:loc>{SITE_URL}assets/images/hero-cabin.webp</image:loc>
      <image:title>VF Gear Studio — Phụ kiện xe điện VinFast và nước hoa ô tô cao cấp</image:title>
    </image:image>
{chr(10).join(img_tags)}
  </url>
{sub_urls}
{all_news_xml}
</urlset>
"""


def build_llms_txt(products, articles):
    n = len(products)
    lines = [
        "# VF Gear Studio",
        "",
        "> Chuyên trang đánh giá, so sánh và tuyển chọn phụ kiện chuẩn form xe điện VinFast (VF 3, VF 5, Herio Green, VF 6, VF 7, VF 8, VF 9, VF e34) và nước hoa ô tô cao cấp tại Việt Nam.",
        f"> Hotline & Zalo tư vấn chọn phụ kiện chuẩn form: {HOTLINE_DISPLAY} (https://zalo.me/{HOTLINE_RAW})",
        "",
        "## Các trang chuyên mục chính",
        f"- [Trang chủ — {n} Phụ kiện VinFast & Nước hoa ô tô]({SITE_URL})",
        f"- [Tin tức xe điện & Thị trường ô tô 2026]({SITE_URL}tin-tuc/)",
    ]
    for p in SEO_PAGES:
        lines.append(f"- [{p['breadcrumb']}]({SITE_URL}{p['slug']}/): {p['meta_desc']}")
    if articles:
        lines.append("")
        lines.append("## Tin tức & Phân tích xe điện mới nhất")
        for a in articles:
            lines.append(
                f"- [{a['title']}]({SITE_URL}tin-tuc/{a['slug']}/) ({a.get('publishedAt', TODAY)[:10]}): {a['metaDesc']}"
            )
    lines.append("")
    lines.append(f"## Danh mục {n} sản phẩm nổi bật")
    for p in products:
        lines.append(
            f"- {p['name']} (giá tham khảo {fmt_vnd(p['price'])}, tương thích: {', '.join(p['cars'])})"
        )
    return "\n".join(lines) + "\n"


def js_str(s):
    return "'" + str(s).replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ").strip() + "'"


def promote_queued_products():
    """Tự động đưa sản phẩm mới từ new-products-queue.csv lên web ngay khi có link s.shopee.vn hoặc TikTok Affiliate."""
    if not os.path.exists(QUEUE_CSV):
        return 0
    with open(QUEUE_CSV, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        rows = list(reader)
    if not rows:
        return 0

    store_data = load_store_data_via_node()
    existing_prods = store_data["products"]
    existing_names = {p["name"].strip().lower() for p in existing_prods}
    next_id = max((int(p["id"]) for p in existing_prods), default=0) + 1

    to_add_blocks = []
    to_add_csv_rows = []
    promoted = 0

    for row in rows:
        status = (row.get("trang_thai") or "").strip().lower()
        if status == "published":
            continue
        shopee = (row.get("link_shopee_aff_cua_anh") or "").strip()
        tiktok = (row.get("link_tiktok_cua_anh") or "").strip()
        valid_shopee = shopee.startswith("https://s.shopee.vn/") or shopee.startswith("https://shope.ee/")
        valid_tiktok = tiktok.startswith("https://vt.tiktok.com/") or tiktok.startswith("https://www.tiktok.com/")
        if not valid_shopee and not valid_tiktok:
            continue

        name = (row.get("ten_san_pham") or "").strip()
        if not name or name.lower() in existing_names:
            row["trang_thai"] = "published"
            continue

        pid = next_id
        next_id += 1
        existing_names.add(name.lower())

        category = (row.get("danh_muc") or "Nội thất & Thảm").strip()
        cars = [c.strip() for c in (row.get("dong_xe") or "VF 3|VF 5|VF 6|VF 7|VF 8").split("|") if c.strip()]
        if not cars:
            cars = ["VF 3", "VF 5", "Dùng chung"]
        try:
            price = int(re.sub(r"[^\d]", "", str(row.get("gia_ban") or "299000")) or "299000")
        except Exception:
            price = 299000
        try:
            old_price = int(re.sub(r"[^\d]", "", str(row.get("gia_goc") or str(int(price * 1.28)))) or str(int(price * 1.28)))
        except Exception:
            old_price = int(price * 1.28)
        if old_price <= price:
            old_price = int(price * 1.25)

        badge = (row.get("badge") or "Mới lên kệ").strip()
        highlight = (row.get("highlight") or "Chuẩn form xe điện VinFast · Lắp zin không khoan cắt").strip()
        desc = (row.get("mo_ta") or highlight).strip()
        img = (row.get("anh_local") or "assets/images/interior-kit.webp").strip()
        if not img.startswith("assets/images/") and not img.startswith("http"):
            img = "assets/images/interior-kit.webp"
        fallback = img if img.startswith("assets/images/") else "assets/images/interior-kit.webp"
        cars_js = ", ".join(js_str(c) for c in cars)

        block = f"""    {{
      id: {pid},
      sku: {js_str(f'VFG-HOT-{pid:02d}')},
      name: {js_str(name)},
      category: {js_str(category)},
      cars: [{cars_js}],
      price: {price},
      oldPrice: {old_price},
      sold: '',
      rating: 0,
      reviews: 0,
      badge: {js_str(badge)},
      highlight: {js_str(highlight)},
      image: {js_str(img)},
      fallbackImage: {js_str(fallback)},
      variants: ['Bản tiêu chuẩn chuẩn form'],
      shopeeUrl: {js_str(shopee)},
      tiktokUrl: {js_str(tiktok)},
      desc: {js_str(desc)}
    }}"""
        to_add_blocks.append(block)
        search_url = (row.get("link_tim_shopee") or "").strip()
        to_add_csv_rows.append([f"prod_{pid}", name, search_url, shopee, tiktok])
        row["trang_thai"] = "published"
        promoted += 1

    if to_add_blocks:
        with open(PRODUCTS_JS, "r", encoding="utf-8") as f:
            prod_js = f.read()
        anchor_re = re.compile(r"(\n  \],\s*\n\s*scents:\s*\[)")
        m = anchor_re.search(prod_js)
        assert m, "Could not locate end of products array in data/products.js"
        insertion = ",\n" + ",\n".join(to_add_blocks)
        prod_js = prod_js[: m.start()] + insertion + prod_js[m.start() :]
        with open(PRODUCTS_JS, "w", encoding="utf-8") as f:
            f.write(prod_js)

        # Append to affiliate-links.csv so future edits stay synced
        with open(CSV_PATH, "a", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            for csv_row in to_add_csv_rows:
                writer.writerow(csv_row)

        # Update queue statuses
        with open(QUEUE_CSV, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    return promoted


def main():
    promoted_count = promote_queued_products()
    links = load_csv_links()
    current_store = load_store_data_via_node()
    prod_ids = [int(p["id"]) for p in current_store["products"]]

    # 1. Sync CSV links into data/products.js (hỗ trợ không giới hạn số sản phẩm)
    with open(PRODUCTS_JS, "r", encoding="utf-8") as f:
        prod_js = f.read()

    slot_map = (
        [f"prod_{pid}" for pid in prod_ids]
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

    # 2. Sync config.js store links & dynamic product count announcement
    with open(CONFIG_JS, "r", encoding="utf-8") as f:
        cfg_js = f.read()

    store_shopee = links.get("shop_ev", {}).get("shopee") or links.get("prod_1", {}).get("shopee") or "https://s.shopee.vn/1CkKlxStx"
    store_tiktok = next((v["tiktok"] for v in links.values() if v.get("tiktok")), "")
    if store_shopee:
        cfg_js = re.sub(r"(shopeeStoreUrl\s*:\s*')[^']*(')", rf"\g<1>{store_shopee}\g<2>", cfg_js)
    if store_tiktok:
        cfg_js = re.sub(r"(tiktokProfileUrl\s*:\s*')[^']*(')", rf"\g<1>{store_tiktok}\g<2>", cfg_js)
    cfg_js = re.sub(r"(Tổng hợp )\d+( phụ kiện chuẩn form)", rf"\g<1>{len(prod_ids)}\g<2>", cfg_js)
    with open(CONFIG_JS, "w", encoding="utf-8") as f:
        f.write(cfg_js)

    # 3. Parse full STORE_DATA and news articles
    store_data = load_store_data_via_node()
    products = store_data["products"]
    combos = store_data["combos"]
    articles = load_news_articles()

    with open(INDEX_HTML, "r", encoding="utf-8") as f:
        html = f.read()

    ld_re = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
    m_ld = ld_re.search(html)
    assert m_ld, "JSON-LD script not found in index.html"
    ld_obj = json.loads(m_ld.group(2))
    for node in ld_obj["@graph"]:
        if node.get("@type") == "Organization":
            node["logo"] = f"{SITE_URL}assets/images/logo.svg"
            node["contactPoint"] = {
                "@type": "ContactPoint",
                "telephone": HOTLINE_E164,
                "contactType": "customer service",
                "areaServed": "VN",
                "availableLanguage": ["Vietnamese"],
            }
        if node.get("@type") == "ItemList":
            node["numberOfItems"] = len(products)
            node["itemListElement"] = build_product_schema(products, f"{SITE_URL}#catalog")
    new_ld = "\n  " + json.dumps(ld_obj, ensure_ascii=False, indent=2).replace("\n", "\n  ") + "\n  "
    html = html[: m_ld.start(2)] + new_ld + html[m_ld.end(2) :]

    html = re.sub(
        r'(<a href="#catalog">)\d+( Sản phẩm</a>)',
        rf"\g<1>{len(products)}\g<2>",
        html,
    )
    html = re.sub(
        r'(<span id="resultCount">)[^<]*(</span>)',
        rf"\g<1>Hiển thị {len(products)} phụ kiện tuyển chọn\g<2>",
        html,
    )

    grid_re = re.compile(
        r'(<div id="productGrid" class="product-grid">)(.*?)(</div>\s*</div>\s*</section>\s*<!-- Dark Luxury Car Scent)',
        re.S,
    )
    m_grid = grid_re.search(html)
    assert m_grid, "productGrid block not found in index.html"
    cards_html = "\n" + "\n\n".join(render_product_card(p) for p in products) + "\n        "
    html = html[: m_grid.start(2)] + cards_html + html[m_grid.end(2) :]

    combo_re = re.compile(
        r'(<div class="combo-grid">)(.*?)(</div>\s*</div>\s*</section>\s*<!-- SEO Editorial Buying Guides)',
        re.S,
    )
    m_combo = combo_re.search(html)
    assert m_combo, "combo-grid block not found in index.html"
    combos_html = "\n" + render_combo_cards(combos) + "\n        "
    html = html[: m_combo.start(2)] + combos_html + html[m_combo.end(2) :]

    news_re = re.compile(r'(<!-- AUTO-NEWS-GRID-START -->)(.*?)(<!-- AUTO-NEWS-GRID-END -->)', re.S)
    m_news = news_re.search(html)
    if m_news and articles:
        latest_cards = "\n" + "\n\n".join(
            render_news_card(a, asset_prefix="", link_prefix="tin-tuc/") for a in articles[:3]
        ) + "\n          "
        html = html[: m_news.start(2)] + latest_cards + html[m_news.end(2) :]

    if store_shopee:
        html = re.sub(r'(data-shopee-store href=")[^"]*(")', rf"\g<1>{store_shopee}\g<2>", html)

    with open(INDEX_HTML, "w", encoding="utf-8") as f:
        f.write(html)

    # 4. Generate 4 dedicated SEO landing pages
    for page_cfg in SEO_PAGES:
        folder = os.path.join(ROOT, page_cfg["slug"])
        os.makedirs(folder, exist_ok=True)
        out_path = os.path.join(folder, "index.html")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(render_subpage(page_cfg, products, store_shopee))

    # 5. Generate News Hub (tin-tuc/index.html) + SEO Article pages (tin-tuc/<slug>/index.html)
    news_dir = os.path.join(ROOT, "tin-tuc")
    os.makedirs(news_dir, exist_ok=True)
    with open(os.path.join(news_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_news_hub(articles, store_shopee))
    for art in articles:
        art_dir = os.path.join(news_dir, art["slug"])
        os.makedirs(art_dir, exist_ok=True)
        with open(os.path.join(art_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_news_article(art, articles, products, store_shopee))

    # 6. Generate 404.html, sitemap.xml, and llms.txt
    with open(NOT_FOUND_HTML, "w", encoding="utf-8") as f:
        f.write(render_404_page())
    with open(SITEMAP_XML, "w", encoding="utf-8") as f:
        f.write(build_sitemap(products, articles))
    with open(LLMS_TXT, "w", encoding="utf-8") as f:
        f.write(build_llms_txt(products, articles))

    print(
        f"Full SEO build complete: 1 homepage + {len(SEO_PAGES)} SEO subpages + tin-tuc hub + {len(articles)} news articles + 404 + sitemap.xml + llms.txt ({len(products)} products, {promoted_count} newly promoted, {updated} link syncs)."
    )


if __name__ == "__main__":
    main()
