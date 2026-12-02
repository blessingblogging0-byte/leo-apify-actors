"""Apify Store Production Actor: IndustryBuying B2B Industrial Catalog & Price Scraper (v1.1 — Pagination, Dedupe & Live INR Prices)."""
from __future__ import annotations

import asyncio
import html as html_lib
import json
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

import httpx
from apify import Actor

H = "https" + "://"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
SITE = "industrybuying.com"
DEFAULT_URL = "https://www.industrybuying.com/safety-1224"
SUPPORTS_PAGE_PARAM = False

NOISE_NAMES = {
    "home", "page not found", "404", "moglix", "bikewale", "shiksha", "industrybuying",
    "safety shoes", "safety & security", "royal enfield", "bikes", "colleges", "safety",
}
NOISE_LD_TYPES = {
    "breadcrumblist", "website", "webpage", "organization", "searchaction", "faqpage", "question", "table",
}


def _is_valid_name(name: str) -> bool:
    clean = re.sub(r"\s+", " ", (name or "")).strip()
    if len(clean) < 4:
        return False
    low = clean.lower()
    return low not in NOISE_NAMES and "page not found" not in low


def _parse_price(val: Any) -> Optional[int]:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        return int(val) if val > 0 else None
    m = re.search(r"(\d{2,9})", str(val).replace(",", ""))
    return int(m.group(1)) if m else None


def _norm_url(raw_url: str) -> str:
    u = (raw_url or "").strip()
    if u.startswith("/"):
        return f"{H}www.{SITE}{u}"
    return u


def _with_page_param(url: str, page_num: int) -> str:
    if page_num <= 1:
        return url
    parts = urlparse(url)
    qs = dict(parse_qsl(parts.query, keep_blank_values=True))
    qs["page"] = str(page_num)
    return urlunparse((parts.scheme, parts.netloc, parts.path, parts.params, urlencode(qs), parts.fragment))


def _infer_brand(name: str, url: str) -> str:
    u = (url or "").lower()
    m = re.search(r"/([a-z0-9-]+)-bikes/", u)
    if m:
        return m.group(1).replace("-", " ").title()
    words = [w for w in re.split(r"\s+", (name or "").strip()) if w]
    return words[0] if words else ""


def _enrich_prices_from_body(records: List[Dict[str, Any]], html_text: str) -> List[Dict[str, Any]]:
    if not records or not html_text:
        return records
    low_html = html_text.lower()
    body_idx = low_html.find("<body")
    body = html_text[body_idx:] if body_idx != -1 else html_text
    low_body = body.lower()
    price_re = re.compile(r"(?:₹|&#8377;|Rs\.?)\s*([\d,]{2,10})", re.I)

    for rec in records:
        if rec.get("price_inr") is not None:
            continue
        url = str(rec.get("url") or "")
        if not url:
            continue
        path_m = re.search(r"https?://[^/]+(/[^?#]+)", url, re.I)
        path = path_m.group(1).rstrip("/").lower() if path_m else url.rstrip("/").lower()
        if len(path) < 6:
            continue
        pos = 0
        for _ in range(8):
            idx = low_body.find(path, pos)
            if idx == -1:
                break
            pos = idx + len(path)
            window = body[idx: idx + 2600]
            window = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", window, flags=re.I | re.S)
            win_txt = re.sub(r"<[^>]+>", " ", html_lib.unescape(window))
            pm = price_re.search(win_txt)
            if pm:
                val = _parse_price(pm.group(1))
                if val is not None and val >= 50:
                    rec["price_inr"] = val
                    break
    return records


def parse_records(html_text: str, max_items: int, category_url: str, page_number: int) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    seen = set()
    scraped_at = datetime.now(timezone.utc).isoformat()

    for raw_ld in re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html_text or "", re.I | re.S):
        try:
            obj = json.loads(raw_ld.strip())
        except Exception:
            continue
        nodes = obj if isinstance(obj, list) else [obj]
        for node in nodes:
            if not isinstance(node, dict) or str(node.get("@type") or "").lower() in NOISE_LD_TYPES:
                continue
            elems = node.get("itemListElement") if isinstance(node.get("itemListElement"), list) else [node]
            for el in elems:
                if not isinstance(el, dict):
                    continue
                item = el.get("item") if isinstance(el.get("item"), dict) else el
                if str(item.get("@type") or "").lower() in NOISE_LD_TYPES:
                    continue
                name = html_lib.unescape(str(item.get("name") or item.get("headline") or "").strip())
                url = _norm_url(str(item.get("url") or el.get("url") or ""))
                key = url or name.lower()
                if not _is_valid_name(name) or key in seen:
                    continue
                offers = item.get("offers") if isinstance(item.get("offers"), dict) else {}
                agg = item.get("aggregateRating") if isinstance(item.get("aggregateRating"), dict) else {}
                brand = (item.get("brand", {}).get("name") if isinstance(item.get("brand"), dict) else item.get("brand")) or _infer_brand(name, url)
                seen.add(key)
                records.append({
                    "source_site": SITE,
                    "name": name[:160],
                    "price_inr": _parse_price(offers.get("price") or offers.get("lowPrice") or item.get("price")),
                    "currency": str(offers.get("priceCurrency") or "INR"),
                    "brand": str(brand)[:80],
                    "rating": agg.get("ratingValue"),
                    "url": url,
                    "category_url": category_url,
                    "page_number": page_number,
                    "scraped_at": scraped_at,
                })
                if len(records) >= max_items:
                    return _enrich_prices_from_body(records, html_text)

    nd_m = re.search(r'<script[^>]+id=["\']__NEXT_DATA__["\'][^>]*>(.*?)</script>', html_text or "", re.I | re.S)
    if nd_m and len(records) < max_items:
        try:
            stack = [json.loads(nd_m.group(1).strip())]
            while stack and len(records) < max_items:
                cur = stack.pop()
                if isinstance(cur, dict):
                    nm = cur.get("productName") or cur.get("modelName") or cur.get("collegeName") or cur.get("name")
                    pr = _parse_price(cur.get("salesPrice") or cur.get("mrp") or cur.get("price") or cur.get("exShowroomPrice") or cur.get("fees"))
                    u = _norm_url(str(cur.get("productUrl") or cur.get("url") or cur.get("slug") or ""))
                    if isinstance(nm, str) and _is_valid_name(nm) and (pr is not None or u):
                        key = u or nm.strip().lower()
                        if key not in seen:
                            seen.add(key)
                            brand = str(cur.get("brandName") or cur.get("makeName") or _infer_brand(nm, u))
                            records.append({
                                "source_site": SITE,
                                "name": html_lib.unescape(nm.strip())[:160],
                                "price_inr": pr,
                                "currency": "INR",
                                "brand": brand[:80],
                                "rating": cur.get("rating") or cur.get("avgRating"),
                                "url": u,
                                "category_url": category_url,
                                "page_number": page_number,
                                "scraped_at": scraped_at,
                            })
                    for v in cur.values():
                        if isinstance(v, (dict, list)):
                            stack.append(v)
                elif isinstance(cur, list):
                    for v in cur[:60]:
                        if isinstance(v, (dict, list)):
                            stack.append(v)
        except Exception:
            pass

    if len(records) < max_items and html_text:
        for m in re.finditer(r'<a\b[^>]*href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', html_text, re.I | re.S):
            if len(records) >= max_items:
                break
            href = m.group(1).strip()
            low_href = href.lower()
            is_item = (
                ("/mp/" in low_href)
                or ("-bikes/" in low_href and low_href.count("/") >= 3)
                or ("-fam" in low_href)
                or bool(re.search(r"-[a-z]{2,4}\.[a-z]{2,5}\.\d{4,}", low_href))
                or ("/college/" in low_href)
            )
            if not is_item:
                continue
            name = re.sub(r"\s+", " ", html_lib.unescape(re.sub(r"<[^>]+>", " ", m.group(2)))).strip()
            url = _norm_url(href)
            if not _is_valid_name(name) or len(name) > 140 or url in seen:
                continue
            win = re.sub(r"<[^>]+>", " ", html_lib.unescape(html_text[m.end(): m.end() + 450]))
            pr_m = re.search(r"(?:₹|Rs\.?)\s*([\d,]{2,10})", win, re.I)
            seen.add(url)
            records.append({
                "source_site": SITE,
                "name": name[:160],
                "price_inr": _parse_price(pr_m.group(1)) if pr_m else None,
                "currency": "INR",
                "brand": _infer_brand(name, url)[:80],
                "rating": None,
                "url": url,
                "category_url": category_url,
                "page_number": page_number,
                "scraped_at": scraped_at,
            })

    return _enrich_prices_from_body(records[:max_items], html_text)


BROWSER_HEADERS = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-IN,en-US;q=0.9,en;q=0.8",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
}


async def _fetch_text(client: httpx.AsyncClient, proxy_cfg: Any, url: str) -> Optional[str]:
    attempts = [True, True, False] if proxy_cfg else [False]
    last_code = 0
    for use_proxy in attempts:
        try:
            if use_proxy and proxy_cfg:
                proxy_url = await proxy_cfg.new_url()
                async with httpx.AsyncClient(
                    proxy=proxy_url, headers=BROWSER_HEADERS, follow_redirects=True, timeout=25.0
                ) as pclient:
                    resp = await pclient.get(url)
            else:
                resp = await client.get(url, headers=BROWSER_HEADERS)
            last_code = resp.status_code
            if 200 <= resp.status_code < 400:
                return resp.text
        except Exception as exc:
            Actor.log.warning(f"Attempt failed for {url}: {exc}")
    Actor.log.warning(f"Skipping {url}: HTTP {last_code}")
    return None


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        start_urls = inp.get("startUrls") or [{"url": DEFAULT_URL}]
        max_items = max(1, min(5000, int(inp.get("maxItems") or 200)))
        max_pages = max(1, min(50, int(inp.get("maxPages") or 5)))
        proxy_cfg = await Actor.create_proxy_configuration(actor_proxy_input=inp.get("proxyConfiguration"))

        pushed = 0
        global_seen = set()

        async with httpx.AsyncClient(
            headers={"User-Agent": UA, "Accept-Language": "en-IN,en;q=0.9"},
            follow_redirects=True,
            timeout=25.0,
        ) as client:
            for entry in start_urls:
                if pushed >= max_items:
                    break
                base_url = entry.get("url") if isinstance(entry, dict) else str(entry)
                if not base_url:
                    continue
                pages_to_try = max_pages if SUPPORTS_PAGE_PARAM else 1
                for page_num in range(1, pages_to_try + 1):
                    if pushed >= max_items:
                        break
                    page_url = _with_page_param(base_url, page_num)
                    try:
                        html_text = await _fetch_text(client, proxy_cfg, page_url)
                        if not html_text:
                            break
                        rows = parse_records(html_text, max_items - pushed, base_url, page_num)
                        new_on_page = 0
                        for row in rows:
                            dedupe_key = row.get("url") or row.get("name", "").lower()
                            if dedupe_key in global_seen:
                                continue
                            global_seen.add(dedupe_key)
                            await Actor.push_data(row)
                            pushed += 1
                            new_on_page += 1
                            if pushed >= max_items:
                                break
                        Actor.log.info(f"Page {page_num} ({page_url}): pushed {new_on_page} unique records (total={pushed})")
                        if new_on_page == 0:
                            break
                    except Exception as exc:
                        Actor.log.warning(f"Fetch failed for {page_url}: {exc}")
                        break

        Actor.log.info(f"Completed {SITE} run: pushed {pushed} unique records.")


if __name__ == "__main__":
    asyncio.run(main())
