#!/usr/bin/env python3
"""
Daily Hot EV Accessories & Car Scent Hunter cho VF Gear Studio.

Mỗi ngày tự động chạy trên GitHub Actions (08:00 sáng giờ VN):
1. Đọc toàn bộ sản phẩm đang bán trên web (data/products.js) + hàng chờ (new-products-queue.csv)
   để đảm bảo KHÔNG BAO GIỜ đề xuất trùng món.
2. Đọc tin nóng xe điện mới nhất (data/news.json + news-radar.md) và xu hướng mùa vụ Việt Nam.
3. Gọi Gemini 3.5 Flash Lite đề xuất 2 sản phẩm phụ kiện VinFast / nước hoa ô tô ĐANG HOT,
   dễ chốt đơn & hoa hồng cao trên Shopee/TikTok Shop.
4. Tự động ghi vào new-products-queue.csv (kèm sẵn link tìm nhanh trên Shopee) và cập nhật
   san-pham-hot-hom-nay.md. Ngay khi anh dán link `https://s.shopee.vn/...` vào cột
   `link_shopee_aff_cua_anh` trong new-products-queue.csv, GitHub Actions tự đẩy sản phẩm
   lên trang chủ, JSON-LD Product Schema, sitemap.xml và llms.txt trong 20 giây!
"""

import argparse
import csv
import datetime
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRODUCTS_JS = os.path.join(ROOT, "data", "products.js")
NEWS_JSON = os.path.join(ROOT, "data", "news.json")
QUEUE_CSV = os.path.join(ROOT, "new-products-queue.csv")
HOT_MD = os.path.join(ROOT, "san-pham-hot-hom-nay.md")

QUEUE_FIELDS = [
    "ma_de_xuat",
    "trang_thai",
    "ngay_ra",
    "ten_san_pham",
    "danh_muc",
    "dong_xe",
    "gia_ban",
    "gia_goc",
    "badge",
    "highlight",
    "mo_ta",
    "anh_local",
    "tu_khoa_tim_shopee",
    "link_tim_shopee",
    "link_shopee_aff_cua_anh",
    "link_tiktok_cua_anh",
]

VALID_CATEGORIES = [
    "Nước hoa",
    "Nội thất & Thảm",
    "Chống nóng",
    "Sạc xe điện",
    "Công nghệ & An toàn",
    "Chăm sóc xe",
]

VALID_CARS = ["VF 3", "VF 5", "VF 6", "VF 7", "VF 8", "VF 9", "VF e34", "Dùng chung"]

IMAGE_BY_CATEGORY = {
    "Nước hoa": "assets/images/car-perfume.webp",
    "Nội thất & Thảm": "assets/images/interior-kit.webp",
    "Chống nóng": "assets/images/magnetic-sunshade.webp",
    "Sạc xe điện": "assets/images/ev-charger.webp",
    "Công nghệ & An toàn": "assets/images/dashcam-4k.webp",
    "Chăm sóc xe": "assets/images/car-care.webp",
}

ALLOWED_IMAGES = [
    "assets/images/car-perfume.webp",
    "assets/images/smart-diffuser.webp",
    "assets/images/tpe-mats.webp",
    "assets/images/interior-kit.webp",
    "assets/images/magnetic-sunshade.webp",
    "assets/images/car-cover.webp",
    "assets/images/ev-charger.webp",
    "assets/images/dashcam-4k.webp",
    "assets/images/car-care.webp",
    "assets/images/car-vacuum.webp",
    "assets/images/steering-cover.webp",
]


def load_existing_products():
    cmd = (
        "const fs=require('fs'),vm=require('vm');"
        "const ctx={window:{}};"
        f"vm.runInNewContext(fs.readFileSync({json.dumps(PRODUCTS_JS)},'utf8'),ctx);"
        "console.log(JSON.stringify(ctx.window.STORE_DATA.products.map(p=>({id:p.id,name:p.name,category:p.category}))));"
    )
    return json.loads(subprocess.check_output(["node", "-e", cmd], text=True))


def load_queue_rows():
    if not os.path.exists(QUEUE_CSV):
        return []
    with open(QUEUE_CSV, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_recent_news_titles():
    if not os.path.exists(NEWS_JSON):
        return []
    try:
        with open(NEWS_JSON, "r", encoding="utf-8") as f:
            data = json.load(f)
        return [a.get("title", "") for a in data[:5]]
    except Exception:
        return []


def extract_json(raw_text):
    raw_text = raw_text.strip()
    if raw_text.startswith("```"):
        raw_text = re.sub(r"^```(?:json)?\s*", "", raw_text)
        raw_text = re.sub(r"\s*```$", "", raw_text)
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}|\[.*\]", raw_text, re.S)
        if not m:
            raise
        return json.loads(m.group(0))


def call_gemini(prompt, api_key):
    models = [
        "gemini-3.5-flash-lite",
        "gemini-flash-lite-latest",
        "gemini-3.1-flash-lite",
    ]
    last_err = None
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.7,
                "responseMimeType": "application/json",
            },
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            parts = data["candidates"][0]["content"]["parts"]
            text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
            if not text.strip():
                text = parts[-1].get("text", "")
            return extract_json(text), model
        except Exception as exc:
            last_err = f"{model}: {exc}"
            print(f"[warn] Gemini call failed ({last_err})", file=sys.stderr)
    raise RuntimeError(f"All Gemini models failed: {last_err}")


def build_product_hunt_prompt(existing_names, recent_news, count, today_iso):
    existing_list = "\n".join(f"- {n}" for n in existing_names)
    news_list = "\n".join(f"- {t}" for t in recent_news) or "- Xe điện VinFast VF 3, VF 5, VF 6, VF 8 bán chạy cuối năm"
    return f"""Bạn là chuyên gia săn sản phẩm bán chạy (Affiliate Shopee & TikTok Shop) chuyên ngành **phụ kiện ô tô điện VinFast & nước hoa ô tô** tại Việt Nam.

Hôm nay là {today_iso}. Hãy đề xuất **đúng {count} sản phẩm PHỤ KIỆN Ô TÔ / XE ĐIỆN VINFAST hoặc NƯỚC HOA / CHĂM SÓC XE đang cực kỳ hút khách trên Shopee Việt Nam** (dễ chốt đơn, nhu cầu thực tế cao, lắp Plug & Play không ảnh hưởng bảo hành xe điện).

=== BẮT BUỘC KHÔNG TRÙNG VỚI CÁC SẢN PHẨM ĐÃ CÓ SAU ĐÂY ===
{existing_list}

=== TIN NÓNG XE ĐIỆN GẦN ĐÂY ĐỂ BẮT TREND NHU CẦU KHÁCH HÀNG ===
{news_list}

=== GỢI Ý NHÓM SẢN PHẨM THỰC TẾ DỄ BÁN TRÊN SHOPEE VN (CHỈ CHỌN MÓN CHƯA CÓ TRONG DANH SÁCH TRÊN) ===
Ví dụ: Android Box ô tô Carlinkit/Vietmap cho VF 5–VF 8, Ốp chìa khóa hợp kim/TPU VinFast, Đệm hơi / Giường hơi gấp gọn hàng ghế sau ô tô đi chơi xa, Khay đựng đồ khe ghế ô tô da Nappa, Thùng đựng đồ gấp gọn cốp sau ô tô, Bình xịt phủ bóng kính / chống bám nước mưa Soft99 Glaco, Khăn lau xe Microfiber 2 mặt siêu thấm 600GSM, Gạt mưa Silicone khung mềm chuẩn chốt VinFast, Sạc nhanh tẩu thuốc Baseus 65W–100W Type-C PD, Tấm che nắng kính sườn hút chân không / Phim chống chói gương chiếu hậu, Giá treo đồ sau tựa đầu ghế ô tô, Tinh dầu treo xe / Nước hoa ô tô Febreze / Rituals / Yankee Candle, Đèn LED nội thất Ambient Light cắm USB zin, Hộp đựng khăn giấy da treo tấm che nắng, Camera lùi / Gương cầu lồi xóa điểm mù 360 độ, Bọc dây an toàn êm vai, Tấm lót chống trượt taplo, Bộ vá lốp khẩn cấp kèm keo tự vá, Còi / Búa phá kính thoát hiểm kiêm cắt dây an toàn Baseus...

=== YÊU CẦU ĐẦU RA JSON ===
Trả về DUY NHẤT 1 JSON object có khóa `"products"` là mảng gồm đúng {count} object:
{{
  "products": [
    {{
      "ten_san_pham": "Tên sản phẩm rõ ràng, có từ khóa SEO & dòng xe VinFast nếu phù hợp (55-95 ký tự)",
      "danh_muc": "1 trong các giá trị: {json.dumps(VALID_CATEGORIES, ensure_ascii=False)}",
      "dong_xe": ["Chọn từ danh sách: VF 3, VF 5, VF 6, VF 7, VF 8, VF 9, VF e34, Dùng chung"],
      "gia_ban": 249000,
      "gia_goc": 340000,
      "badge": "Nhãn ngắn 2-4 từ nói công dụng (VD: Nên có đi Tết, Hợp mùa mưa). Không ghi bán chạy, số 1, chính hãng, chống trộm, 100%",
      "highlight": "1 dòng tóm tắt 2 ưu điểm nổi bật ngăn cách bởi dấu ·",
      "mo_ta": "2 câu mô tả lợi ích thực tế cho chủ xe điện VinFast, giọng văn tự nhiên đáng tin cậy",
      "anh_local": "Chọn 1 ảnh khớp nhất trong: {json.dumps(ALLOWED_IMAGES)}",
      "tu_khoa_tim_shopee": "Từ khóa ngắn gọn 4-7 từ tìm đúng shop bán chạy nhất trên Shopee VN (VD: khay dung do khe ghe oto da)"
    }}
  ]
}}"""


def write_hot_markdown(rows, today_iso):
    pending = [r for r in rows if (r.get("trang_thai") or "").strip().lower() != "published"]
    published = [r for r in rows if (r.get("trang_thai") or "").strip().lower() == "published"]

    lines = [
        "# Danh Sách Sản Phẩm Hot Rà Tự Động Mỗi Ngày",
        "",
        f"- **Cập nhật gần nhất:** {today_iso}",
        f"- **Đang chờ anh dán link `s.shopee.vn` để tự lên web:** `{len(pending)}` sản phẩm",
        f"- **Đã tự động lên web bán:** `{len(published)}` sản phẩm",
        "",
        "## Cách đưa sản phẩm lên web chỉ trong 30 giây (đảm bảo 100% nhận hoa hồng)",
        "1. Bấm **Tìm trên Shopee ↗** ở sản phẩm bên dưới → chọn shop Shopee Mall / Yêu thích bán chạy nhất → bấm **Chia sẻ → Sao chép liên kết** trong Shopee Affiliate để lấy link dạng `https://s.shopee.vn/...`.",
        "2. Dán link đó vào cột `link_shopee_aff_cua_anh` trong file [`new-products-queue.csv`](new-products-queue.csv) (hoặc gửi thẳng danh sách link cho Antigravity trong chat).",
        "3. Hệ thống GitHub Actions sẽ **tự động thêm sản phẩm vào web, cập nhật Schema SEO & Sitemap, và đăng live sau 20 giây**!",
        "",
        "---",
        "",
        "## Sản phẩm hot mới rà được (chờ gắn link Affiliate)",
        "",
    ]

    if not pending:
        lines.append("_Tất cả sản phẩm đề xuất đã được đăng lên web! Lượt rà tiếp theo lúc 08:00 sáng mai sẽ tìm thêm sản phẩm mới._")
    else:
        for idx, r in enumerate(reversed(pending[-15:]), start=1):
            price_fmt = f"{int(r.get('gia_ban') or 0):,}".replace(",", ".") + "đ"
            lines.extend(
                [
                    f"### {idx}. {r['ten_san_pham']}",
                    f"- **Mã:** `{r['ma_de_xuat']}` | **Danh mục:** {r['danh_muc']} | **Giá tham khảo:** **{price_fmt}** | **Ngày rà:** {r['ngay_ra']}",
                    f"- **Dòng xe:** {r['dong_xe'].replace('|', ', ')}",
                    f"- **Điểm bán hàng:** {r['highlight']}",
                    f"- **Bấm tìm đúng sản phẩm trên Shopee:** [Tìm \"{r['tu_khoa_tim_shopee']}\" trên Shopee ↗]({r['link_tim_shopee']})",
                    "",
                ]
            )

    with open(HOT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines).rstrip() + "\n")


def main():
    parser = argparse.ArgumentParser(description="Hunt 2 new hot EV accessories daily for VF Gear Studio.")
    parser.add_argument("--count", type=int, default=2, help="Number of new hot products to hunt (1-3)")
    args = parser.parse_args()

    count = max(1, min(3, args.count))
    today_vn = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date().isoformat()

    existing_prods = load_existing_products()
    queue_rows = load_queue_rows()

    # Không rà thêm nếu hàng chờ đang tồn quá 20 món chưa xử lý để tránh loãng danh sách
    pending_count = sum(1 for r in queue_rows if (r.get("trang_thai") or "").strip().lower() != "published")
    if pending_count >= 20:
        print(f"[info] Queue already has {pending_count} pending hot products; refreshing markdown only.")
        write_hot_markdown(queue_rows, today_vn)
        return

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("[warn] Missing GEMINI_API_KEY; skipping AI product hunt.", file=sys.stderr)
        write_hot_markdown(queue_rows, today_vn)
        return

    existing_names = [p["name"] for p in existing_prods] + [r.get("ten_san_pham", "") for r in queue_rows]
    existing_lower = {n.strip().lower() for n in existing_names if n.strip()}
    recent_news = load_recent_news_titles()

    prompt = build_product_hunt_prompt(existing_names, recent_news, count, today_vn)
    result, model_used = call_gemini(prompt, api_key)
    items = result.get("products", []) if isinstance(result, dict) else result

    next_seq = len(queue_rows) + 1
    added = []
    for item in items:
        if len(added) >= count:
            break
        name = str(item.get("ten_san_pham", "")).strip()
        if not name or name.lower() in existing_lower:
            continue
        existing_lower.add(name.lower())

        cat = str(item.get("danh_muc", "Nội thất & Thảm")).strip()
        if cat not in VALID_CATEGORIES:
            cat = "Nội thất & Thảm"

        cars_raw = item.get("dong_xe") or ["VF 3", "VF 5", "VF 6", "VF 7", "VF 8", "Dùng chung"]
        if isinstance(cars_raw, str):
            cars_raw = [x.strip() for x in re.split(r"[,|]", cars_raw) if x.strip()]
        cars = [c for c in cars_raw if c in VALID_CARS] or ["VF 3", "VF 5", "Dùng chung"]

        try:
            price = int(re.sub(r"[^\d]", "", str(item.get("gia_ban", 249000))) or "249000")
        except Exception:
            price = 249000
        try:
            old_price = int(re.sub(r"[^\d]", "", str(item.get("gia_goc", int(price * 1.3)))) or str(int(price * 1.3)))
        except Exception:
            old_price = int(price * 1.3)
        if old_price <= price:
            old_price = int(price * 1.25)

        img = str(item.get("anh_local", "")).strip()
        if img not in ALLOWED_IMAGES:
            img = IMAGE_BY_CATEGORY.get(cat, "assets/images/interior-kit.webp")

        kw = str(item.get("tu_khoa_tim_shopee") or name[:50]).strip()
        search_url = "https://shopee.vn/search?keyword=" + urllib.parse.quote(kw)

        row = {
            "ma_de_xuat": f"hot_{next_seq:03d}",
            "trang_thai": "pending",
            "ngay_ra": today_vn,
            "ten_san_pham": name,
            "danh_muc": cat,
            "dong_xe": "|".join(cars),
            "gia_ban": str(price),
            "gia_goc": str(old_price),
            "badge": str(item.get("badge") or "Mới lên kệ").strip(),
            "highlight": str(item.get("highlight") or "Chuẩn form xe điện VinFast · Dễ tự lắp tại nhà").strip(),
            "mo_ta": str(item.get("mo_ta") or name).strip(),
            "anh_local": img,
            "tu_khoa_tim_shopee": kw,
            "link_tim_shopee": search_url,
            "link_shopee_aff_cua_anh": "",
            "link_tiktok_cua_anh": "",
        }
        queue_rows.append(row)
        added.append(row)
        next_seq += 1

    with open(QUEUE_CSV, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=QUEUE_FIELDS)
        writer.writeheader()
        writer.writerows(queue_rows)

    write_hot_markdown(queue_rows, today_vn)

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as f:
            f.write(f"### Daily Hot Product Hunter ({today_vn} · `{model_used}`)\n")
            for r in added:
                f.write(f"- **{r['ten_san_pham']}** (`{r['ma_de_xuat']}`) — [Tìm trên Shopee]({r['link_tim_shopee']})\n")

    print(f"[done] Hunted {len(added)} new hot products via {model_used} -> saved to new-products-queue.csv & san-pham-hot-hom-nay.md")


if __name__ == "__main__":
    main()
