# IndustryBuying B2B Industrial Catalog & Price Scraper

Scrape Indian B2B industrial equipment, safety gear, power tools, and live INR prices from IndustryBuying.com. Fast HTTP-only (256 MB RAM) with automatic deduplication.

## Key Features
- **Live INR Prices (`price_inr`)**: Extracts verified rupee prices directly from live catalog pages.
- **Multi-Page & Multi-URL Deduplication**: Automatically deduplicates across pages and stops cleanly when exhausted.
- **Ultra-Low Cost (256 MB RAM)**: Pure HTTP engine with zero browser overhead.
- **AI & Automation Ready**: Full `input_schema.json`, `output_schema.json`, and `dataset_schema.json` included.

## Ideal Use Cases
- Side-by-side B2B industrial price comparison (IndustryBuying vs Moglix)
- MRO & factory procurement catalogs
- Indian industrial e-commerce market tracking

## Pricing (Pay-Per-Event)
- **$2.00 per 1,000 unique records** — no charge for duplicates or failed pages.

## Sample Output (JSON)
```json
{"source_site": "industrybuying.com", "name": "Generic Steel Toe Safety Shoes PVC Sole", "price_inr": 289, "currency": "INR", "brand": "Generic", "rating": null, "url": "https://www.industrybuying.com/safety-1224", "page_number": 1, "scraped_at": "2026-12-02T00:00:00+00:00"}
```
