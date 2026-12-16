#!/usr/bin/env python3
"""
EV & Automotive Hot News Radar cho VF Gear Studio.
Quét RSS báo chí ô tô Việt Nam & Google News VN, chấm điểm độ nóng + liên quan
xe điện VinFast / thị trường ô tô, lọc trùng với data/news.json và xuất báo cáo
news-radar.md (hoặc JSON khi chạy --json) để Agent SEO viết lại chuẩn E-E-A-T.
"""

import argparse
import datetime
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEWS_JSON = os.path.join(ROOT, "data", "news.json")
RADAR_MD = os.path.join(ROOT, "news-radar.md")

RSS_FEEDS = [
    ("VnExpress Xe", "https://vnexpress.net/rss/oto-xe-may.rss"),
    ("Dân Trí Ô tô", "https://dantri.com.vn/rss/o-to-xe-may.rss"),
    ("Tuổi Trẻ Xe", "https://tuoitre.vn/rss/xe.rss"),
    ("Thanh Niên Xe", "https://thanhnien.vn/rss/xe.rss"),
    (
        "Google News — VinFast",
        "https://news.google.com/rss/search?q="
        + urllib.parse.quote("xe điện VinFast")
        + "&hl=vi&gl=VN&ceid=VN:vi",
    ),
    (
        "Google News — Ô tô điện VN",
        "https://news.google.com/rss/search?q="
        + urllib.parse.quote("ô tô điện Việt Nam trạm sạc")
        + "&hl=vi&gl=VN&ceid=VN:vi",
    ),
]

SCORE_RULES = [
    (r"\bvinfast\b", 12),
    (r"\bvf\s*[356789]\b|\bherio\b|\bminio\b|\blimo\s*green\b", 14),
    (r"xe\s*điện|ô\s*tô\s*điện|\bev\b|v-green", 9),
    (r"trạm\s*sạc|sạc\s*pin|sạc\s*chung\s*cư|quy\s*chuẩn|pin\s*xe", 8),
    (r"hybrid|phev|hev|xanh\s*hóa", 6),
    (r"giá\s*xe|giảm\s*giá|ưu\s*đãi|ra\s*mắt|doanh\s*số|lăn\s*bánh", 6),
    (r"phụ\s*kiện|nội\s*thất|khử\s*mùi|bảo\s*hành|kinh\s*nghiệm|đăng\s*kiểm", 7),
]

PRODUCT_HINTS = [
    (r"\bvf\s*3\b", "phu-kien-vf3", [2, 4, 11, 18]),
    (r"\bvf\s*5\b|\bherio\b", "phu-kien-vf5", [2, 12, 17, 8]),
    (r"sạc|chung\s*cư|pin|cứu\s*hộ|lốp", "sac-va-cuu-ho-xe-dien", [3, 22, 23, 5]),
    (r"mùi|nước\s*hoa|nội\s*thất|nắng|nóng", "nuoc-hoa-o-to", [1, 6, 7, 15]),
]


def clean_html(text):
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def fetch_feed(name, url, timeout=12):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; VFGearNewsRadar/1.0; +https://nguyentaiduc97.github.io/vf-gear-demo/)"
        },
    )
    items = []
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
        root = ET.fromstring(raw)
        for item in root.findall(".//item")[:20]:
            title = clean_html(item.findtext("title") or "")
            link = (item.findtext("link") or "").strip()
            pub = (item.findtext("pubDate") or "").strip()
            desc = clean_html(item.findtext("description") or "")[:240]
            if title and link:
                items.append(
                    {
                        "source": name,
                        "title": title,
                        "link": link,
                        "pubDate": pub,
                        "summary": desc,
                    }
                )
    except Exception as exc:
        print(f"[warn] Skip feed '{name}': {exc}", file=sys.stderr)
    return items


def score_story(item):
    hay = f"{item['title']} {item['summary']}".lower()
    score = 0
    for pattern, pts in SCORE_RULES:
        if re.search(pattern, hay, re.I):
            score += pts
    silo = "phu-kien-vf3"
    prod_ids = [1, 2, 3, 5]
    for pattern, s, ids in PRODUCT_HINTS:
        if re.search(pattern, hay, re.I):
            silo = s
            prod_ids = ids
            break
    item["score"] = score
    item["suggestedSilo"] = silo
    item["suggestedProductIds"] = prod_ids
    return score


def load_published_meta():
    if not os.path.exists(NEWS_JSON):
        return [], set()
    try:
        with open(NEWS_JSON, "r", encoding="utf-8") as f:
            data = json.load(f)
        titles = [a.get("title", "").lower() for a in data]
        urls = {a.get("sourceUrl", "").strip() for a in data if a.get("sourceUrl")}
        return titles, urls
    except Exception:
        return [], set()


def is_similar(title, existing_titles):
    words = set(re.findall(r"\w{3,}", title.lower()))
    if not words:
        return False
    for ex in existing_titles:
        ex_words = set(re.findall(r"\w{3,}", ex))
        if not ex_words:
            continue
        overlap = len(words & ex_words) / max(1, min(len(words), len(ex_words)))
        if overlap >= 0.65:
            return True
    return False


def hunt_news(limit=12):
    published_titles, published_urls = load_published_meta()
    collected = []
    seen_titles = []
    seen_urls = set()
    for name, url in RSS_FEEDS:
        for item in fetch_feed(name, url):
            link = item.get("link", "").strip()
            if link in published_urls or link in seen_urls:
                continue
            if is_similar(item["title"], published_titles) or is_similar(item["title"], seen_titles):
                continue
            sc = score_story(item)
            if sc >= 6:
                collected.append(item)
                seen_titles.append(item["title"].lower())
                seen_urls.add(link)
    collected.sort(key=lambda x: x["score"], reverse=True)
    return collected[:limit]


def write_radar_md(stories):
    now_vn = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).strftime(
        "%Y-%m-%d %H:%M (GMT+7)"
    )
    lines = [
        "# Radar Tin Nóng Xe Điện & Ô Tô Hôm Nay",
        "",
        f"- **Cập nhật tự động:** {now_vn}",
        f"- **Số tin nổi bật chưa viết bài:** {len(stories)}",
        "- **Cách dùng với Agent SEO:** Mở Antigravity và nhắn: *\"Chạy agent săn tin xe điện, chọn 2 tin nóng nhất hôm nay viết bài chuẩn SEO đăng lên web\"*.",
        "",
        "## Danh sách tin nóng được chấm điểm ưu tiên SEO",
        "",
    ]
    if not stories:
        lines.append("_Hiện chưa có tin mới đạt ngưỡng điểm trong lượt quét này (hoặc mạng hạn chế RSS). Agent vẫn có thể săn trực tiếp qua Google Search._")
    for idx, s in enumerate(stories, start=1):
        lines.extend(
            [
                f"### {idx}. [{s['title']}]({s['link']})",
                f"- **Nguồn:** {s['source']} | **Điểm độ nóng SEO:** `{s['score']}` | **Chuyên trang nên gắn link nội bộ:** `/{s['suggestedSilo']}/` | **ID phụ kiện gợi ý:** `{s['suggestedProductIds']}`",
                f"- **Ngày đăng gốc:** {s['pubDate'] or 'Mới cập nhật'}",
                f"- **Tóm tắt:** {s['summary']}",
                "",
            ]
        )
    with open(RADAR_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines).rstrip() + "\n")


def main():
    parser = argparse.ArgumentParser(description="Hunt hot Vietnam EV & auto news for SEO blog.")
    parser.add_argument("--limit", type=int, default=12, help="Max top stories to output")
    parser.add_argument("--json", action="store_true", help="Print JSON to stdout")
    args = parser.parse_args()

    stories = hunt_news(limit=args.limit)
    write_radar_md(stories)
    if args.json:
        print(json.dumps(stories, ensure_ascii=False, indent=2))
    else:
        print(f"EV News Radar updated: {len(stories)} hot stories saved to news-radar.md")


if __name__ == "__main__":
    main()
