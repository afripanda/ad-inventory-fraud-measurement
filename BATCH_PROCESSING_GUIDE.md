# Batch Processing Guide for 500 Websites

This guide explains how to check a large batch of websites (e.g., 500) for ad inventory fraud without using the Tranco list.

## Quick Start

### 1. Prepare Your Website List

Create `websites_to_crawl.txt` with your websites (one per line):

```
example.com
nytimes.com
cnn.com
bbc.com
...
```

**Format Requirements:**
- One website per line
- Domain names only (e.g., `example.com` not `https://www.example.com`)
- No trailing slashes
- No empty lines at the end

### 2. Run the Automated Batch Checker

```bash
python batch_check_websites.py
```

This will automatically:
1. ✓ Crawl ads.txt files from all websites
2. ✓ Parse ads.txt files into a summary CSV
3. ✓ Crawl sellers.json files (5 iterations)
4. ✓ Discover ads.txt misrepresentations
5. ✓ Discover sellers.json misrepresentations

### 3. Check Your Results

Results will be saved in:
- `ads.txt-crawler/summary_adstxt.csv` - All ads.txt entries
- `sellers.json-crawler/summary_sellersjson.csv` - All sellers.json entries
- `Misrepresentations/adstxt_misrepresentations.csv` - Fraud patterns in ads.txt
- `Misrepresentations/sellersjson_misrepresentations.csv` - Fraud patterns in sellers.json

---

## Advanced Options

### Only Check ads.txt (Faster)

```bash
python batch_check_websites.py --adstxt-only
```

### Skip Certain Steps

```bash
# Skip ads.txt crawling (if already done)
python batch_check_websites.py --skip-adstxt

# Skip sellers.json crawling
python batch_check_websites.py --skip-sellersjson

# Skip misrepresentation discovery
python batch_check_websites.py --skip-misrep
```

---

## Manual Step-by-Step Process

If you prefer to run each step manually:

### Step 1: Crawl ads.txt files
```bash
cd ads.txt-crawler
python crawl_adstxt.py
```

### Step 2: Parse ads.txt files
```bash
python parse_adstxt.py
```

### Step 3: Crawl sellers.json files
```bash
cd ../sellers.json-crawler
python crawl_sellersjson_recursively.py
```

### Step 4: Discover misrepresentations
```bash
cd ../Misrepresentations
python discover_adstxt_misrepresentations.py
python discover_sellersjson_misrepresentations.py
```

---

## What About Tranco?

**You DON'T need Tranco** for basic fraud detection on your website list.

Tranco (top 100K websites) is **only needed** if you want to:
- Detect **dark pooling** behavior (where your sites share inventory with top sites)
- Analyze static/dynamic pooling patterns

If you want to check for pooling later, you can:
1. Follow the "Discovering Pooling" section in the main README.md
2. This requires downloading ads.txt for top 100K Tranco sites

---

## Performance Tips

### For 500 Websites:

**ads.txt crawling:** ~30-60 minutes
- Uses Selenium with headless Chrome
- 10-second timeout per website
- Many sites may not have ads.txt

**sellers.json crawling:** ~2-6 hours
- Runs 5 iterations to find all intermediaries
- Crawls recursively based on discovered sellers
- Most time-consuming step

**Misrepresentation discovery:** ~10-30 minutes
- Analyzes the CSV files
- Uses multiprocessing for ads.txt analysis

### Speed It Up:

1. **Reduce parallelization overhead** in `discover_adstxt_misrepresentations.py`:
   ```python
   # Edit Misrepresentations/discover_adstxt_misrepresentations.py
   chunksize = 100  # Increase from default
   agents = 4       # Adjust based on your CPU cores
   ```

2. **Skip dynamic crawling** (only needed for detecting live pooling behavior)

3. **Run on a server** with good internet connection

---

## Expected Output Files

After running the full pipeline, you'll have:

```
ads.txt-crawler/
├── adstxt/                           # Raw ads.txt files
├── adstxt_presence.txt              # Which sites have ads.txt
└── summary_adstxt.csv               # Parsed ads.txt summary

sellers.json-crawler/
├── sellersjson/                     # Raw sellers.json files
├── sellersjson_presence.txt        # Which domains have sellers.json
└── summary_sellersjson.csv         # Parsed sellers.json summary

Misrepresentations/
├── adstxt_misrepresentations.csv   # Fraud patterns in ads.txt
└── sellersjson_misrepresentations.csv  # Fraud patterns in sellers.json
```

---

## Common Issues

### 1. ChromeDriver Version Mismatch
```
Error: ChromeDriver version doesn't match Chrome
```
**Solution:** Download matching ChromeDriver from https://chromedriver.chromium.org/downloads

### 2. Timeout Errors
```
TimeoutException: Page load timeout
```
**Solution:** Increase timeout in `crawl_adstxt.py`:
```python
driver.set_page_load_timeout(30)  # Increase from 10
```

### 3. Out of Memory (Large website lists)
**Solution:** Split your list into batches of 100-200 websites

### 4. Python Dependencies Missing
```bash
pip install -r requirements.txt
```

---

## Interpreting Results

### Misrepresentation Types:

**ads.txt misrepresentations:**
- Unauthorized resellers claiming direct relationships
- Fake publisher IDs
- Spoofed domain entries

**sellers.json misrepresentations:**
- Seller type mismatches
- Missing or invalid seller information
- Intermediaries claiming to be publishers

See the main README.md for detailed fraud pattern diagrams.

---

## Questions?

For issues with this repository, create a Pull Request.
For research questions, contact: yvekaria@ucdavis.edu
