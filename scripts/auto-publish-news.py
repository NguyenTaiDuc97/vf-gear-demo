#!/usr/bin/env python3
"""
Autonomous Daily EV & Automotive SEO News Publisher cho VF Gear Studio.

Quy trình tự động hoàn toàn (chạy mỗi ngày trên GitHub Actions hoặc chạy tay):
1. Quét tin nóng xe điện VinFast & thị trường ô tô Việt Nam từ RSS uy tín
   (VnExpress, Dân Trí, Tuổi Trẻ, Thanh Niên, Google News VN).
2. Chấm điểm độ nóng SEO, lọc trùng tiêu đề & URL với data/news.json.
3. Trích xuất thông tin sự kiện thực tế từ bài nguồn (khi truy cập được).
4. Gọi AI (ưu tiên GEMINI_API_KEY miễn phí trên Google AI Studio; hỗ trợ dự phòng OPENAI_API_KEY)
   để viết lại 100% nguyên bản chuẩn SEO Google 2026 (E-E-A-T, bảng so sánh, FAQ,
   link nội bộ Silo và gắn 4 sản phẩm Shopee Affiliate khớp chủ đề).
5. Kiểm duyệt chặt cấu trúc JSON, lưu vào data/news.json và tự chạy scripts/sync-links.py
   để build trang tin-tuc/, cập nhật trang chủ, sitemap.xml và llms.txt.
"""

import argparse
import datetime
import html as html_lib
import json
import os
import re
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

# Import radar helper từ scripts/news-hunter.py
import importlib.util

_nh_spec = importlib.util.spec_from_file_location(
    "news_hunter", os.path.join(SCRIPTS_DIR, "news-hunter.py")
)
news_hunter = importlib.util.module_from_spec(_nh_spec)
_nh_spec.loader.exec_module(news_hunter)

NEWS_JSON = os.path.join(ROOT, "data", "news.json")
PRODUCTS_JS = os.path.join(ROOT, "data", "products.js")
SYNC_SCRIPT = os.path.join(SCRIPTS_DIR, "sync-links.py")

COVER_BY_SILO = {
    "phu-kien-vf3": "assets/images/interior-kit.webp",
    "phu-kien-vf5": "assets/images/banner-studio.webp",
    "nuoc-hoa-o-to": "assets/images/banner-scent.webp",
    "sac-va-cuu-ho-xe-dien": "assets/images/ev-charger.webp",
}

ALLOWED_COVERS = [
    "assets/images/hero-cabin.webp",
    "assets/images/banner-studio.webp",
    "assets/images/banner-scent.webp",
    "assets/images/ev-charger.webp",
    "assets/images/tpe-mats.webp",
    "assets/images/interior-kit.webp",
    "assets/images/dashcam-4k.webp",
    "assets/images/car-perfume.webp",
    "assets/images/smart-diffuser.webp",
    "assets/images/magnetic-sunshade.webp",
    "assets/images/car-cover.webp",
]

SILO_LABELS = {
    "phu-kien-vf3": "Xem chuyên trang phụ kiện VinFast VF 3",
    "phu-kien-vf5": "Xem chuyên trang phụ kiện VF 5 & SUV điện",
    "nuoc-hoa-o-to": "Xem bộ nước hoa & khử mùi xe điện",
    "sac-va-cuu-ho-xe-dien": "Xem bộ sạc 7kW & cứu hộ xe điện",
}


def slugify_vi(text):
    text = text.replace("đ", "d").replace("Đ", "d")
    norm = unicodedata.normalize("NFKD", text)
    ascii_str = norm.encode("ascii", "ignore").decode("ascii").lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_str).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return slug[:72].strip("-") or "tin-xe-dien-moi-nhat"


def load_products_catalog():
    cmd = (
        "const fs=require('fs'),vm=require('vm');"
        "const ctx={window:{}};"
        f"vm.runInNewContext(fs.readFileSync({json.dumps(PRODUCTS_JS)},'utf8'),ctx);"
        "console.log(JSON.stringify(ctx.window.STORE_DATA.products.map("
        "p=>({id:p.id,name:p.name,category:p.category,cars:p.cars,price:p.price}))));"
    )
    out = subprocess.check_output(["node", "-e", cmd], text=True)
    return json.loads(out)


def load_existing_news():
    if not os.path.exists(NEWS_JSON):
        return []
    with open(NEWS_JSON, "r", encoding="utf-8") as f:
        return json.load(f)


def fetch_article_context(url, timeout=10):
    """Lấy tối đa ~2.200 ký tự văn bản sạch từ bài báo gốc để kiểm chứng số liệu (không bao giờ sao chép)."""
    if not url or "news.google.com/rss/articles/" in url:
        return ""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
            "Accept-Language": "vi-VN,vi;q=0.9",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            ctype = resp.headers.get("Content-Type", "")
            if "text/html" not in ctype:
                return ""
            raw = resp.read(250_000).decode("utf-8", errors="ignore")
        # Bỏ script/style/nav/footer
        cleaned = re.sub(r"<(script|style|noscript|header|footer|nav|aside)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
        paras = re.findall(r"<p[^>]*>(.*?)</p>", cleaned, flags=re.S | re.I)
        text_parts = []
        for p in paras:
            t = html_lib.unescape(re.sub(r"<[^>]+>", " ", p))
            t = re.sub(r"\s+", " ", t).strip()
            if len(t) >= 45:
                text_parts.append(t)
            if sum(len(x) for x in text_parts) > 2200:
                break
        return "\n".join(text_parts)[:2400]
    except Exception:
        return ""


def build_seo_prompt(story, source_text, products, today_iso):
    prod_lines = "\n".join(
        f"- ID {p['id']}: {p['name']} ({p['category']}, xe: {', '.join(p['cars'][:5])}, giá {p['price']:,}đ)"
        for p in products
    )
    context_block = source_text or story["summary"]
    return f"""Bạn là biên tập viên cao cấp kiêm chuyên gia SEO Google 2026 (E-E-A-T) của website phụ kiện xe điện VinFast & nước hoa ô tô **VF Gear Studio** (Việt Nam).

Hôm nay là ngày {today_iso}. Hãy chuyển hóa tin nóng dưới đây thành **1 bài viết phân tích & kinh nghiệm chuẩn SEO 100% NGUYÊN BẢN** bằng tiếng Việt tự nhiên, sắc sảo, hữu ích cho chủ xe ô tô / xe điện Việt Nam.

=== THÔNG TIN SỰ KIỆN NGUỒN (CHỈ DÙNG ĐỂ LẤY SỰ KIỆN & SỐ LIỆU XÁC THỰC — TUYỆT ĐỐI KHÔNG COPY-PASTE) ===
- Tiêu đề gốc: {story['title']}
- Nguồn báo: {story['source']}
- Ngày đăng gốc: {story.get('pubDate', today_iso)}
- Tóm tắt / trích đoạn sự kiện:
{context_block}

=== DANH SÁCH SẢN PHẨM AFFILIATE HIỆN CÓ TRÊN WEB (CHỌN ĐÚNG 4 ID PHÙ HỢP NHẤT) ===
{prod_lines}

=== YÊU CẦU BẮT BUỘC CHUẨN SEO GOOGLE 2026 ===
1. **100% nguyên bản, không bịa đặt số liệu**: Chỉ dùng số liệu có trong thông tin nguồn ở trên; nếu nguồn không nêu giá hoặc thông số cụ thể thì phân tích theo góc nhìn thực tế cho người dùng, tuyệt đối không bịa con số.
2. **Độ dài & cấu trúc bodyHtml (650–900 từ)**:
   - Dùng thẻ HTML sạch: `<h2>`, `<h3>`, `<p>`, `<ul>`/`<ol>`/`<li>`, `<strong>`. KHÔNG dùng `<h1>` trong `bodyHtml`.
   - Bắt buộc có **1 bảng so sánh hoặc checklist hành động thực tế** dùng đúng class:
     `<div class="table-scroll"><table class="spec-table"><thead><tr>...</tr></thead><tbody>...</tbody></table></div>`
   - Bắt buộc chèn **1–2 liên kết nội bộ tự nhiên** tới chuyên trang phù hợp (dùng đường dẫn tương đối `../../phu-kien-vf3/`, `../../phu-kien-vf5/`, `../../nuoc-hoa-o-to/`, hoặc `../../sac-va-cuu-ho-xe-dien/` với style `style="color:#8C6D32;font-weight:700;text-decoration:underline;"`).
   - Kết nối khéo léo từ tin tức sang giá trị thực tế cho chủ xe (cách bảo vệ nội thất, giữ bảo hành, tối ưu pin/sạc, chống nóng, khử mùi xe mới).
3. **Chọn `relatedSiloSlug`** trong 4 giá trị: `"phu-kien-vf3"`, `"phu-kien-vf5"`, `"nuoc-hoa-o-to"`, `"sac-va-cuu-ho-xe-dien"`.
4. **Chọn `coverImage`** từ danh sách ảnh local có sẵn phù hợp nhất: {json.dumps(ALLOWED_COVERS)}.
5. **Trả về DUY NHẤT 1 JSON object hợp lệ** (không markdown fence thừa) đúng các khóa sau:
{{
  "slug": "slug-khong-dau-ngan-gon-chua-tu-khoa-2026",
  "title": "Tiêu đề chuẩn SEO 55-82 ký tự hấp dẫn, chứa từ khóa chính",
  "metaDesc": "Mô tả meta chuẩn SEO 135-160 ký tự kích thích click",
  "category": "Thị trường ô tô điện | Chính sách & Hạ tầng | Đánh giá xe điện | Kinh nghiệm chủ xe",
  "readTime": "5 phút đọc",
  "coverImage": "assets/images/banner-studio.webp",
  "coverAlt": "Mô tả ảnh chứa từ khóa tự nhiên",
  "coverCaption": "Chú thích ngắn cho ảnh bìa",
  "excerpt": "Đoạn sapo 2 câu ngắn gọn, cuốn hút",
  "takeaways": ["Ý chính 1", "Ý chính 2", "Ý chính 3"],
  "relatedSiloSlug": "{story['suggestedSilo']}",
  "relatedProductIds": {json.dumps(story['suggestedProductIds'])},
  "tags": ["từ khóa 1", "từ khóa 2", "từ khóa 3", "từ khóa 4"],
  "sourceSummary": "Tổng hợp thông tin sự kiện từ {story['source']} và phân tích kinh nghiệm thực tế bởi Ban Biên Tập VF Gear Studio.",
  "bodyHtml": "<h2>...</h2><p>...</p>...",
  "faqs": [
    ["Câu hỏi thực tế người dùng hay tìm trên Google 1?", "Câu trả lời rõ ràng, ngắn gọn, chính xác."],
    ["Câu hỏi thực tế người dùng hay tìm trên Google 2?", "Câu trả lời rõ ràng, ngắn gọn, chính xác."]
  ]
}}"""


def extract_json_object(raw_text):
    raw_text = raw_text.strip()
    if raw_text.startswith("```"):
        raw_text = re.sub(r"^```(?:json)?\s*", "", raw_text)
        raw_text = re.sub(r"\s*```$", "", raw_text)
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", raw_text, re.S)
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
                "temperature": 0.55,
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
            return extract_json_object(text), model
        except Exception as exc:
            last_err = f"{model}: {exc}"
            print(f"[warn] Gemini call failed ({last_err})", file=sys.stderr)
    raise RuntimeError(f"All Gemini models failed: {last_err}")


def call_openai(prompt, api_key):
    url = "https://api.openai.com/v1/chat/completions"
    payload = {
        "model": os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        "temperature": 0.55,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": "Bạn là chuyên gia SEO ô tô & xe điện Việt Nam. Luôn trả về JSON hợp lệ."},
            {"role": "user", "content": prompt},
        ],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=75) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    text = data["choices"][0]["message"]["content"]
    return extract_json_object(text), payload["model"]


def normalize_and_validate_article(raw_art, story, valid_product_ids, existing_slugs, today_iso):
    title = str(raw_art.get("title", "")).strip()
    meta_desc = str(raw_art.get("metaDesc", "")).strip()
    body_html = str(raw_art.get("bodyHtml", "")).strip()
    excerpt = str(raw_art.get("excerpt", "")).strip()

    if len(title) < 25 or len(body_html) < 500 or "<h2" not in body_html.lower():
        raise ValueError("Bài viết AI sinh ra quá ngắn hoặc thiếu cấu trúc H2 chuẩn SEO.")

    # Làm sạch các thẻ nguy hiểm nếu có
    body_html = re.sub(r"<(script|iframe|style)[^>]*>.*?</\1>", "", body_html, flags=re.S | re.I)

    base_slug = slugify_vi(raw_art.get("slug") or title)
    slug = base_slug
    suffix = 2
    while slug in existing_slugs:
        slug = f"{base_slug}-{suffix}"
        suffix += 1

    silo = raw_art.get("relatedSiloSlug") or story["suggestedSilo"]
    if silo not in SILO_LABELS:
        silo = story["suggestedSilo"]

    cover = raw_art.get("coverImage", "")
    if cover not in ALLOWED_COVERS:
        cover = COVER_BY_SILO.get(silo, "assets/images/hero-cabin.webp")

    raw_ids = raw_art.get("relatedProductIds") or story["suggestedProductIds"]
    clean_ids = []
    for pid in raw_ids:
        try:
            ival = int(pid)
            if ival in valid_product_ids and ival not in clean_ids:
                clean_ids.append(ival)
        except Exception:
            pass
    for fallback_id in story["suggestedProductIds"] + [1, 2, 3, 5]:
        if len(clean_ids) >= 4:
            break
        if fallback_id in valid_product_ids and fallback_id not in clean_ids:
            clean_ids.append(fallback_id)
    clean_ids = clean_ids[:4]

    takeaways = [str(x).strip() for x in (raw_art.get("takeaways") or []) if str(x).strip()][:4]
    if len(takeaways) < 2:
        takeaways = [excerpt or title]

    faqs = []
    for pair in raw_art.get("faqs") or []:
        if isinstance(pair, (list, tuple)) and len(pair) >= 2:
            q, a = str(pair[0]).strip(), str(pair[1]).strip()
            if q and a:
                faqs.append([q, a])
    if not faqs:
        faqs = [
            [
                "Chủ xe điện nên ưu tiên lắp phụ kiện nào để không ảnh hưởng bảo hành hãng?",
                "Nên ưu tiên các món lắp zin Plug & Play không cắt trích dây điện như thảm sàn TPE 3D, rèm che nắng nam châm, nước hoa tinh dầu và bơm lốp tự ngắt.",
            ]
        ]

    tags = [str(t).strip() for t in (raw_art.get("tags") or []) if str(t).strip()][:6]
    if not tags:
        tags = ["xe điện VinFast", "tin tức ô tô", "phụ kiện xe điện"]

    return {
        "slug": slug,
        "title": title,
        "metaDesc": (meta_desc or excerpt)[:165],
        "category": str(raw_art.get("category") or "Tin nóng xe điện").strip(),
        "publishedAt": today_iso,
        "updatedAt": today_iso,
        "readTime": str(raw_art.get("readTime") or "5 phút đọc").strip(),
        "coverImage": cover,
        "coverAlt": str(raw_art.get("coverAlt") or title).strip(),
        "coverCaption": str(raw_art.get("coverCaption") or title).strip(),
        "excerpt": excerpt or meta_desc,
        "takeaways": takeaways,
        "relatedSiloSlug": silo,
        "relatedSiloLabel": SILO_LABELS[silo],
        "relatedProductIds": clean_ids,
        "tags": tags,
        "sourceUrl": story.get("link", ""),
        "sourceSummary": str(
            raw_art.get("sourceSummary")
            or f"Tổng hợp thông tin từ {story['source']} và phân tích kinh nghiệm thực tế bởi Ban Biên Tập VF Gear Studio."
        ).strip(),
        "bodyHtml": body_html,
        "faqs": faqs[:3],
    }


def write_step_summary(lines):
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Auto-publish 1-2 daily SEO EV/Auto news articles.")
    parser.add_argument("--count", type=int, default=2, help="Number of articles to publish (1-2)")
    parser.add_argument("--dry-run", action="store_true", help="Scan & validate without writing news.json")
    args = parser.parse_args()

    target_count = max(1, min(3, args.count))
    today_vn = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date().isoformat()

    # 1. Quét radar tin nóng mới nhất
    stories = news_hunter.hunt_news(limit=15)
    news_hunter.write_radar_md(stories)
    print(f"[radar] Scanned {len(stories)} fresh candidate stories.")

    if not stories:
        print("[info] No new high-score EV/auto stories found today.")
        write_step_summary(["### EV Auto-Publisher", "- Không có tin mới đạt ngưỡng điểm trong lượt quét hôm nay."])
        return

    existing_news = load_existing_news()
    existing_slugs = {a.get("slug", "") for a in existing_news}
    existing_urls = {a.get("sourceUrl", "") for a in existing_news if a.get("sourceUrl")}

    candidates = [s for s in stories if s.get("link") not in existing_urls]
    if not candidates:
        print("[info] All scanned stories were already published.")
        return

    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    openai_key = os.environ.get("OPENAI_API_KEY", "").strip()

    if args.dry_run:
        print(f"[dry-run] Top {min(target_count, len(candidates))} stories ready to publish:")
        for i, s in enumerate(candidates[:target_count], 1):
            print(f"  {i}. [{s['score']} pts] {s['title']} ({s['source']}) -> /{s['suggestedSilo']}/")
        return

    if not gemini_key and not openai_key:
        msg = (
            "[notice] Chưa cài GEMINI_API_KEY (miễn phí tại aistudio.google.com) trong GitHub Secrets -> "
            "Chỉ cập nhật news-radar.md, chưa tự sinh bài để đảm bảo chuẩn SEO 100% nguyên bản không spam."
        )
        print(msg)
        write_step_summary(
            [
                "### EV Auto-Publisher — Cần kích hoạt khóa AI miễn phí",
                "- Đã cập nhật sẵn danh sách tin nóng hôm nay vào `news-radar.md`.",
                "- Để bật chế độ **tự động viết & đăng 1–2 bài chuẩn SEO mỗi ngày**, hãy thêm Secret `GEMINI_API_KEY` (miễn phí tại https://aistudio.google.com/apikey) vào **Settings → Secrets and variables → Actions**.",
            ]
        )
        return

    products = load_products_catalog()
    valid_product_ids = {p["id"] for p in products}

    published_today = []
    for story in candidates:
        if len(published_today) >= target_count:
            break
        print(f"[write] Generating original SEO article for: {story['title']}")
        src_text = fetch_article_context(story["link"])
        prompt = build_seo_prompt(story, src_text, products, today_vn)
        try:
            if gemini_key:
                raw_art, model_used = call_gemini(prompt, gemini_key)
            else:
                raw_art, model_used = call_openai(prompt, openai_key)
            article = normalize_and_validate_article(
                raw_art, story, valid_product_ids, existing_slugs, today_vn
            )
            existing_slugs.add(article["slug"])
            published_today.append((article, model_used))
            print(f"[ok] Drafted '{article['slug']}' via {model_used}")
        except Exception as exc:
            print(f"[warn] Failed to generate article for '{story['title']}': {exc}", file=sys.stderr)

    if not published_today:
        print("[warn] No articles passed generation/validation in this run.", file=sys.stderr)
        sys.exit(1)

    # 2. Prepend bài mới lên đầu data/news.json
    new_records = [a for a, _ in published_today]
    updated_news = new_records + existing_news
    with open(NEWS_JSON, "w", encoding="utf-8") as f:
        json.dump(updated_news, f, ensure_ascii=False, indent=2)
        f.write("\n")

    # 3. Rebuild toàn bộ site (tin-tuc/, trang chủ, sitemap.xml, llms.txt)
    subprocess.check_call([sys.executable, SYNC_SCRIPT])

    # 4. Refresh lại radar để loại bỏ tin vừa đăng
    news_hunter.write_radar_md(news_hunter.hunt_news(limit=12))

    summary_lines = [f"### EV Auto-Publisher — Đã tự động đăng {len(published_today)} bài chuẩn SEO ({today_vn})"]
    for art, model_used in published_today:
        summary_lines.append(f"- **{art['title']}** (`tin-tuc/{art['slug']}/`) — tạo bởi `{model_used}`")
    write_step_summary(summary_lines)
    print(f"[done] Auto-published {len(published_today)} SEO articles successfully.")


if __name__ == "__main__":
    main()
