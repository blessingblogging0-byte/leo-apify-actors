# BikeWale India Two-Wheeler Prices & Specs Scraper

Scrape Indian bikes & scooters models, brands, and live ex-showroom INR prices across BikeWale.com brand catalogs. Fast HTTP-only (256 MB RAM) with multi-brand deduplication.

## Key Features
- **Live INR Prices (`price_inr`)**: Extracts verified rupee prices directly from live catalog pages.
- **Multi-Page & Multi-URL Deduplication**: Automatically deduplicates across pages and stops cleanly when exhausted.
- **Ultra-Low Cost (256 MB RAM)**: Pure HTTP engine with zero browser overhead.
- **AI & Automation Ready**: Full `input_schema.json`, `output_schema.json`, and `dataset_schema.json` included.

## Ideal Use Cases
- Two-wheeler & EV pricing analytics across Indian brands
- Auto-loan EMI calculators & dealership benchmarking
- Automotive market intelligence & AI agent data feeds

## Pricing (Pay-Per-Event)
- **$2.00 per 1,000 unique records** — no charge for duplicates or failed pages.

## Sample Output (JSON)
```json
{"source_site": "bikewale.com", "name": "Royal Enfield Hunter 350", "price_inr": 137640, "currency": "INR", "brand": "Royalenfield", "rating": null, "url": "https://www.bikewale.com/royalenfield-bikes/", "page_number": 1, "scraped_at": "2026-12-02T00:00:00+00:00"}
```
