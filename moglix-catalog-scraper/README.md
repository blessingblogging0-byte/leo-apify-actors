# Moglix B2B Industrial Catalog & Price Scraper

Scrape Indian B2B industrial products, SKUs, brands, and live INR prices across multi-page Moglix.com categories. Fast HTTP-only (256 MB RAM), auto-pagination & deduplication.

## Key Features
- **Live INR Prices (`price_inr`)**: Extracts verified rupee prices directly from live catalog pages.
- **Multi-Page & Multi-URL Deduplication**: Automatically deduplicates across pages and stops cleanly when exhausted.
- **Ultra-Low Cost (256 MB RAM)**: Pure HTTP engine with zero browser overhead.
- **AI & Automation Ready**: Full `input_schema.json`, `output_schema.json`, and `dataset_schema.json` included.

## Ideal Use Cases
- B2B industrial procurement price benchmarking
- Manufacturing & MRO competitor SKU monitoring
- Automated Excel/Sheets price feeds for Indian distributors

## Pricing (Pay-Per-Event)
- **$2.00 per 1,000 unique records** — no charge for duplicates or failed pages.

## Sample Output (JSON)
```json
{"source_site": "moglix.com", "name": "Hillson No Risk 1 inch PVC Steel Toe Black Gumboots, Size: 8", "price_inr": 449, "currency": "INR", "brand": "Hillson", "rating": null, "url": "https://www.moglix.com/safety-and-security/safety-shoes/116111700", "page_number": 1, "scraped_at": "2026-12-02T00:00:00+00:00"}
```
