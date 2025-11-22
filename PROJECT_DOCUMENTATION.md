# Ad Inventory Fraud Measurement - Project Documentation

## Executive Summary

This project implements a comprehensive measurement framework for detecting and analyzing ad inventory fraud in the online advertising ecosystem. The system is designed to identify various forms of deception employed by publishers and ad-tech intermediaries to misrepresent ad inventory to advertisers, with a particular focus on misinformation websites.

**Research Publication:** IEEE Symposium on Security and Privacy (SP) 2024
**Title:** "The Inventory is Dark and Full of Misinformation: Understanding Ad Inventory Pooling in the Ad-Tech Supply Chain"
**DOI:** https://doi.org/10.1109/SP54263.2024.00003

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Business Context](#business-context)
3. [System Architecture](#system-architecture)
4. [Core Components](#core-components)
5. [Data Processing Pipeline](#data-processing-pipeline)
6. [Fraud Detection Mechanisms](#fraud-detection-mechanisms)
7. [Technical Requirements](#technical-requirements)
8. [Output Artifacts](#output-artifacts)

---

## Project Overview

### Purpose

The Ad Inventory Fraud Measurement framework enables researchers and security analysts to:

- Systematically measure ad inventory fraud across publisher websites
- Detect misrepresentations in advertising supply chain declarations
- Identify dark pooling arrangements between unrelated publishers
- Analyze brand safety issues and advertiser exposure
- Reproduce and extend the research findings with custom website datasets

### Research Context

This project investigates three primary fraud mechanisms in the ad-tech ecosystem:

1. **ads.txt Misrepresentations** - Publishers falsely declaring their relationships with ad exchanges
2. **sellers.json Misrepresentations** - Ad exchanges incorrectly categorizing publisher types
3. **Dark Pooling** - Unrelated publishers sharing inventory IDs to deceive advertisers

The research primarily focuses on 669 misinformation websites, which are more prone to engage in fraudulent practices to monetize their content while deceiving advertisers about the true nature of their inventory.

---

## Business Context

### The Ad-Tech Supply Chain

The online advertising ecosystem involves multiple parties:

- **Publishers:** Website owners who provide ad inventory (ad slots)
- **Advertisers:** Brands purchasing ad placements
- **Ad Exchanges (AdX):** Platforms facilitating real-time bidding for ad inventory
- **Supply-Side Platforms (SSP):** Technology platforms helping publishers sell inventory
- **Demand-Side Platforms (DSP):** Technology helping advertisers purchase inventory

### Industry Standards

**ads.txt (Authorized Digital Sellers)**
- Introduced in 2017 by the IAB (Interactive Advertising Bureau)
- Publishers maintain a file at `domain.com/ads.txt` listing authorized sellers
- Each entry specifies: ad exchange domain, publisher ID, relationship type (DIRECT/RESELLER), and certification ID
- Designed to prevent unauthorized inventory sales

**sellers.json**
- Introduced in 2019 by the IAB
- Ad exchanges maintain a file at `adexchange.com/sellers.json`
- Contains entries for each entity that may be paid for inventory
- Categorizes sellers as: PUBLISHER, INTERMEDIARY, or BOTH
- Provides supply chain transparency

### Fraud Implications

Ad inventory fraud results in:

- **Financial Loss:** Advertisers pay premium prices for misrepresented inventory
- **Brand Safety Issues:** Premium brands unknowingly advertise on low-quality or misinformation websites
- **Market Inefficiency:** Undermines trust in programmatic advertising
- **Regulatory Concerns:** Potential violations of advertising standards and consumer protection laws

---

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Input: Website Lists                         │
│          (Study Websites + Top 100K Tranco Websites)            │
└────────────────────────┬────────────────────────────────────────┘
                         │
        ┌────────────────┴────────────────┐
        │                                  │
        ▼                                  ▼
┌───────────────┐                 ┌────────────────┐
│  ads.txt      │                 │ sellers.json   │
│  Crawler      │────────────────▶│ Crawler        │
│  (Static)     │   Extracted     │ (Recursive)    │
│               │   Ad Domains    │                │
└───────┬───────┘                 └────────┬───────┘
        │                                  │
        │  summary_adstxt.csv             │  summary_sellersjson.csv
        │                                  │
        └────────────┬─────────────────────┘
                     │
                     ▼
        ┌────────────────────────┐
        │  Misrepresentation     │
        │  Detection Engine      │
        └────────┬───────────────┘
                 │
                 ▼
        ┌────────────────────────┐
        │  Pooling Analysis      │
        │  • Static Pool Discovery│
        │  • Dynamic Crawling     │
        └────────┬───────────────┘
                 │
                 ▼
        ┌────────────────────────┐
        │  Brand Discovery       │
        │  & Analysis            │
        └────────────────────────┘
                 │
                 ▼
        ┌────────────────────────┐
        │  Research Outputs      │
        │  (CSV Reports)         │
        └────────────────────────┘
```

### Component Organization

```
ad-inventory-fraud-measurement/
├── ads.txt-crawler/           # Static ads.txt collection
├── sellers.json-crawler/      # Recursive sellers.json collection
├── Misrepresentations/        # Fraud detection algorithms
├── Pooling/                   # Dark pooling analysis
│   ├── dynamic-crawler/       # Real-time website instrumentation
│   └── entities/              # Organization mappings
├── Advertisers/               # Brand extraction and analysis
└── chromedriver               # Selenium WebDriver executable
```

---

## Core Components

### 1. ads.txt Crawler

**Location:** `ads.txt-crawler/`

**Purpose:** Collects ads.txt files from publisher websites to understand their declared ad exchange relationships.

**Key Files:**
- `crawl_adstxt.py` - Main crawler implementation
- `parse_adstxt.py` - Parser and data normalizer
- `websites_to_crawl.txt` - Input list of study websites
- `top_100k_websites.txt` - Tranco Top 100K websites for pooling analysis
- `adstxt_presence.txt` - Tracking file for successful/failed crawls
- `summary_adstxt.csv` - Unified output of all ads.txt entries

**Functionality:**

1. **Input Processing**
   - Reads website list from configuration file
   - Supports both study websites and Top 100K Tranco domains
   - Configurable input/output paths

2. **Web Crawling**
   - Uses Selenium WebDriver with Chrome (headless mode)
   - Navigates to `domain.com/ads.txt` for each website
   - Implements timeout handling (10 seconds per site)
   - Validates content by checking for DIRECT/RESELLER keywords

3. **Data Extraction**
   - Parses HTML using BeautifulSoup
   - Extracts text content from ads.txt files
   - Saves individual ads.txt files with sanitized filenames
   - Records presence/absence status for each domain

4. **Parsing & Normalization**
   - Removes comments and irrelevant text
   - Standardizes field formats
   - Extracts: ad_domain, publisher_id, relationship_type, certification_id
   - Generates unified CSV summary across all crawled sites

**Output Structure:**
- Individual files: `adstxt/domain_com.txt`
- Summary: `summary_adstxt.csv` with columns:
  - `website_domain` - Publisher website
  - `ad_domain` - Ad exchange domain
  - `publisher_id` - Seller ID assigned by ad exchange
  - `relationship_type` - DIRECT or RESELLER
  - `certification_id` - TAG certification identifier

**Business Value:**
- Provides ground truth for publisher-declared relationships
- Enables cross-validation against sellers.json data
- Identifies publishers without ads.txt (fraud risk indicator)

---

### 2. sellers.json Crawler

**Location:** `sellers.json-crawler/`

**Purpose:** Recursively collects sellers.json files from ad exchanges and intermediaries to build a complete view of the supply chain.

**Key Files:**
- `crawl_sellersjson_recursively.py` - Main recursive crawler
- `parse_sellersjson.py` - JSON parser and normalizer
- `sellersjson_presence.txt` - Crawl status tracking
- `summary_sellersjson.csv` - Unified output of all sellers.json data

**Functionality:**

1. **Recursive Discovery Strategy**

   **Iteration 1:**
   - Extracts unique ad domains from `summary_adstxt.csv`
   - Crawls sellers.json for each ad exchange mentioned in ads.txt files

   **Iterations 2-5:**
   - Extracts seller domains with `seller_type` = INTERMEDIARY or BOTH from previous iterations
   - Crawls sellers.json for newly discovered intermediaries
   - Continues until no new sellers are discovered or 5 iterations complete
   - Each iteration builds on previous findings to traverse the supply chain

2. **Web Crawling**
   - Uses Selenium WebDriver (headless Chrome)
   - Constructs standard URL: `http://domain.com/sellers.json`
   - Handles non-standard locations (e.g., Google's realtimebidding.google.com)
   - Implements error handling for malformed JSON and network failures

3. **Data Validation**
   - Verifies presence of required `"sellers"` key in JSON
   - Filters out invalid seller domains (numeric-only, malformed)
   - Handles special cases (hard-coded Google, problematic domains)
   - Records failed parsing in `failed_sellers.txt`

4. **Domain Normalization**
   - Strips protocols (http://, https://)
   - Removes www prefix
   - Cleans path components from URLs
   - Converts to lowercase for consistency
   - Handles inherited domains and special cases

5. **Parsing & Summarization**
   - After each iteration, parses all crawled sellers.json files
   - Extracts seller records with: domain, seller_id, seller_type, seller_name
   - Generates cumulative `summary_sellersjson.csv` with all iterations
   - Links back to originating ad_domain

**Output Structure:**
- Individual files: `sellersjson/domain_com.json`
- Summary: `summary_sellersjson.csv` with columns:
  - `ad_domain` - Ad exchange/SSP domain owning the sellers.json
  - `seller_domain` - Domain of the seller entity
  - `seller_id` - Unique identifier for the seller
  - `seller_type` - PUBLISHER, INTERMEDIARY, or BOTH
  - `seller_name` - Business name of seller (if provided)
  - `sellerjson_presence` - Whether sellers.json was found

**Special Handling:**
- **Google:** sellers.json at non-standard location with 5M+ sellers; manually processed
- **Large Files:** Implements retry logic and timeout handling
- **Failed Parses:** Tracked separately for manual review and correction

**Business Value:**
- Maps the complete ad-tech supply chain
- Identifies intermediaries vs. publishers
- Enables validation of ads.txt claims
- Reveals unauthorized resellers

---

### 3. Misrepresentation Detection Engine

**Location:** `Misrepresentations/`

**Purpose:** Analyzes ads.txt and sellers.json data to identify fraudulent misrepresentations in publisher-advertiser relationships.

**Key Files:**
- `discover_adstxt_misrepresentations.py` - ads.txt fraud detection (parallelized)
- `discover_sellersjson_misrepresentations.py` - sellers.json fraud detection

**Fraud Detection Cases:**

#### ads.txt Misrepresentation Scenarios

**Case 1: Correct Direct Relationship**
- ads.txt declares: DIRECT relationship
- sellers.json shows: seller_type = PUBLISHER or BOTH
- **Status:** ✓ Valid - No fraud detected

**Case 2: Misrepresented Direct Relationship** 🚩
- ads.txt declares: DIRECT relationship
- sellers.json shows: seller_type = INTERMEDIARY
- **Status:** ✗ Fraud - Publisher falsely claims direct relationship
- **Impact:** Publisher poses as direct seller when actually working through intermediary

**Case 3: Correct Reseller Relationship**
- ads.txt declares: RESELLER relationship
- sellers.json shows: seller_type = INTERMEDIARY or BOTH
- **Status:** ✓ Valid - No fraud detected

**Case 4: Misrepresented Reseller Relationship** 🚩
- ads.txt declares: RESELLER relationship
- sellers.json shows: seller_type = PUBLISHER
- **Status:** ✗ Fraud - Publisher incorrectly declares reseller relationship
- **Impact:** Misrepresents the supply chain structure

**Case 5: Missing sellers.json Entry**
- ads.txt lists a seller_id
- sellers.json does not contain this seller_id
- **Status:** ⚠️ Potential fraud or data sync issue

**Case 6: Fabricated Seller IDs** 🚩
- Publisher lists seller_id in ads.txt
- Ad exchange's sellers.json exists but doesn't include this seller_id
- **Status:** ✗ Fraud - Publisher invented non-existent seller ID
- **Impact:** Publisher claims authorized relationship that doesn't exist

**Case 7: Non-existent sellers.json** 🚩
- Publisher lists ad exchange in ads.txt
- Ad exchange has no sellers.json file
- **Status:** ✗ Fraud or non-compliance
- **Impact:** Unable to verify publisher claims; high fraud risk

#### sellers.json Misrepresentation Scenarios

Analyzes inconsistencies within sellers.json files themselves and cross-validates against ads.txt declarations.

**Functionality:**

1. **Data Loading**
   - Loads `summary_adstxt.csv` and `summary_sellersjson.csv` into Pandas DataFrames
   - Uses global data structures for efficient access across functions

2. **Parallel Processing (ads.txt analysis)**
   - Uses Python `multiprocessing` library
   - Configurable chunk size and thread count
   - Recommended for large datasets (summary_sellersjson.csv can be very large)
   - Parameters set in `main()` function:
     - `chunksize`: websites per thread
     - `agents`: number of parallel threads

3. **Detection Algorithms**
   - Implements case-specific detection functions
   - Cross-references ads.txt and sellers.json data
   - Handles case variations (uppercase/lowercase)
   - Counts occurrences of each misrepresentation type

4. **Output Generation**
   - `adstxt_misrepresentations.csv` - Detailed ads.txt fraud report
   - `sellersjson_misrepresentations.csv` - sellers.json fraud report
   - Each row represents a detected misrepresentation with:
     - Website domain
     - Ad exchange domain
     - Seller ID
     - Misrepresentation type/case
     - Supporting evidence

**Business Value:**
- Quantifies fraud prevalence across website portfolios
- Identifies high-risk publishers and ad exchanges
- Provides evidence for regulatory compliance
- Enables advertiser risk assessment

---

### 4. Static Pooling Analysis

**Location:** `Pooling/`

**Purpose:** Identifies inventory pooling arrangements where multiple publishers share the same seller IDs, particularly "dark pools" involving organizationally-unrelated entities.

**Key Files:**
- `discover_static_pools.py` - Static pool detection algorithm
- `entities/` - DuckDuckGo entity-organization mappings (88,000+ entities)

**Pooling Concepts:**

**Legitimate Pooling:**
- Multiple websites from the same organization share seller IDs
- Example: NYTimes.com and NYTimesCooking.com sharing IDs
- **Status:** Expected behavior for multi-property publishers

**Dark Pooling:** 🚩
- Organizationally-unrelated publishers share seller IDs
- Example: Premium news site and misinformation blog sharing IDs
- **Status:** Fraudulent - Deceives advertisers about true placement
- **Impact:** Advertisers think they're buying premium inventory but ads appear on low-quality sites

**Functionality:**

1. **Organization Mapping**
   - Uses DuckDuckGo Tracker Radar entity database
   - Maps domains to parent organizations
   - Identifies corporate relationships
   - Source: `https://github.com/duckduckgo/tracker-radar/`

2. **Data Processing**
   - Loads ads.txt data for study websites
   - Loads ads.txt data for Top 100K Tranco websites
   - Cross-references seller IDs across all publishers

3. **Seller ID Preprocessing**
   - Comprehensive normalization rules (100+ patterns)
   - Removes invalid/placeholder IDs
   - Standardizes Google publisher IDs (pub-XXXXXXXX format)
   - Handles encoding issues and special characters
   - Defined in `process_seller_id()` function

4. **Ad Domain Preprocessing**
   - Normalizes domain formats
   - Handles malformed entries
   - Maps domain variations to canonical forms
   - Filters out invalid domain values
   - Defined in `process_ad_domain()` function

5. **Pool Discovery Algorithm**
   - Groups websites by (ad_exchange, seller_id) tuples
   - Identifies pools with 2+ websites
   - Determines organization for each website in pool
   - Classifies pools as:
     - **Same Organization:** All websites have same parent
     - **Different Organizations:** Dark pool detected
     - **Unknown:** Organization mapping unavailable

6. **Output Generation**
   - `static_pools.csv` with columns:
     - `pool_id` - Unique identifier for the pool
     - `ad_exchange` - Ad exchange domain
     - `seller_id` - Shared seller ID
     - `websites_in_pool` - List of domains sharing the ID
     - `organizations` - Parent organizations of websites
     - `pool_type` - Same/Different/Unknown organization
     - `pool_size` - Number of websites in pool

**Business Value:**
- Identifies deceptive pooling arrangements
- Quantifies dark pool prevalence
- Enables advertiser blocklisting of dark pools
- Provides evidence of coordinated fraud

---

### 5. Dynamic Pooling Analysis

**Location:** `Pooling/dynamic-crawler/`

**Purpose:** Real-time website instrumentation to capture live ad bidding data, confirming static pooling findings through actual runtime behavior.

**Key Files:**
- `dynamic_crawl.py` - Main crawling and instrumentation logic
- `multi_run.py` - Docker orchestration for parallel crawls
- `Dockerfile` - Container definition with Chrome and dependencies
- `webdriver_utils.py` - Selenium helper utilities
- `XPathUtil.py` - XPath-based element location
- `study_websites.txt` - Input list of websites to crawl
- `filterlists/` - Ad-blocking filter lists for ad detection
- `browsermob-proxy-2.1.4/` - HAR capture proxy

**Functionality:**

1. **Infrastructure Setup**
   - Dockerized environment for isolation and parallelization
   - Each website crawled in independent container
   - Configurable thread count for concurrent crawls
   - Chrome browser with automated instrumentation

2. **Network Capture**
   - BrowserMob Proxy for HAR (HTTP Archive) file generation
   - Captures all HTTP requests, responses, POST data
   - Records real-time bidding (RTB) requests
   - Preserves ad exchange communications

3. **Browser Automation**
   - Selenium WebDriver controls Chrome browser
   - Headless mode operation
   - Automated scrolling to trigger lazy-loaded ads
   - Waits for dynamic content and ad auctions

4. **Header Bidding Extraction**
   - Detects Prebid.js implementation (client-side header bidding)
   - Extracts bidder configuration and responses
   - Captures bid prices, ad units, and winning bids
   - Saves to JSON format

5. **Ad Detection & Classification**
   - Uses EasyList, EasyPrivacy, and other filter lists
   - Classifies URLs as ad-related or content
   - Identifies ad exchange domains from network traffic
   - Tracks ad auction participation

6. **Brand Discovery**
   - Follows ad redirects to final landing pages
   - Extracts advertiser brand from landing pages
   - Maps ad exchange → brand relationships
   - Records which brands advertised on which sites

7. **Screenshot Capture**
   - Full-page screenshot of rendered website
   - Visual evidence of ad placements
   - Useful for manual verification and analysis

8. **Parallel Execution**
   - `multi_run.py` spawns Docker containers
   - Configurable `NUM_THREADS` parameter
   - Distributes websites across containers
   - Progress monitoring via Docker logs

9. **Output Artifacts (per website)**
   - `<id>|har|<domain>|<date>.har` - Complete HTTP Archive
   - `<id>|hb|<domain>|<date>.json` - Header Bidding data
   - `<id>|ss|<domain>|<date>.png` - Screenshot
   - `<id>|brand|<domain>|<date>.txt` - {ad_exchange, brand} pairs
   - `<id>|mapping|<domain>|<date>.txt` - {ad_exchange, brand, URL} triplets
   - `<id>|error|<domain>|<date>.txt` - Error log

**Docker Workflow:**

```bash
# Build Docker image
docker build -t dynamic-crawler .

# Run parallel crawls
python multi_run.py

# Monitor containers
docker container ls -a

# View logs for specific container
docker container logs -f <container_id>

# Clean up after completion
docker rm -f $(docker ps -a -q)
```

**Configuration:**
- **Study Websites:** Listed in `study_websites.txt` (one per line with http:// prefix)
- **Thread Count:** Set `NUM_THREADS` in `multi_run.py`
- **Crawl Identifier:** Set `crawl_number` in `multi_run.py` (creates `crawl_<number>/` output folder)
- **Chrome Version:** Update Dockerfile if Chrome version changes (currently v106 compatible)
- **Filter Lists:** Auto-download latest or use existing in `filterlists/`

**Business Value:**
- Validates static analysis with runtime evidence
- Captures actual RTB bid requests revealing seller IDs
- Proves dark pooling occurs in live ad auctions
- Identifies which brands advertise on study sites
- Provides forensic evidence for fraud investigations

---

### 6. Brand Discovery & Analysis

**Location:** `Advertisers/`

**Purpose:** Aggregates advertiser brands observed across all dynamic crawls to assess brand safety implications.

**Key Files:**
- `collect_brands.py` - Brand extraction and summarization

**Functionality:**

1. **Input Processing**
   - Reads from multiple dynamic crawl output folders
   - Configurable list of crawls to analyze
   - Processes `<id>|brand|<domain>|<date>.txt` files

2. **Data Extraction**
   - Parses {ad_exchange, brand} pairs from text files
   - Aggregates across all crawl iterations
   - Maintains unique brand list per website

3. **Deduplication**
   - Removes duplicate brand occurrences per website
   - Normalizes brand names
   - Handles domain name conversion (underscore to dot)

4. **Output Generation**
   - `brands.csv` with columns:
     - `website_domain` - Study website
     - `advertising_brand` - Brand that advertised on site
   - One row per (website, brand) pair
   - Enables brand safety analysis

**Configuration:**
```python
crawls_to_summarise = ["crawl_1", "crawl_2", "crawl_3"]
```

**Business Value:**
- Identifies premium brands advertising on misinformation sites
- Quantifies brand safety violations
- Enables advertiser notification
- Provides evidence for brand reputation risks
- Supports regulatory investigations

---

## Data Processing Pipeline

### End-to-End Workflow

**Phase 1: Static Data Collection**

```
1. Prepare Input
   └─ Add websites to websites_to_crawl.txt

2. Crawl ads.txt
   └─ python ads.txt-crawler/crawl_adstxt.py
   └─ Output: adstxt/*.txt, adstxt_presence.txt

3. Parse ads.txt
   └─ python ads.txt-crawler/parse_adstxt.py
   └─ Output: summary_adstxt.csv

4. Crawl sellers.json (Recursive, 5 iterations)
   └─ python sellers.json-crawler/crawl_sellersjson_recursively.py
   └─ Output: sellersjson/*.json, summary_sellersjson.csv
```

**Phase 2: Misrepresentation Analysis**

```
5. Detect ads.txt Misrepresentations
   └─ python Misrepresentations/discover_adstxt_misrepresentations.py
   └─ Output: adstxt_misrepresentations.csv

6. Detect sellers.json Misrepresentations
   └─ python Misrepresentations/discover_sellersjson_misrepresentations.py
   └─ Output: sellersjson_misrepresentations.csv
```

**Phase 3: Pooling Analysis**

```
7. Prepare for Pooling Analysis
   └─ Add Top 100K domains to top_100k_websites.txt
   └─ Modify crawl_adstxt.py to crawl Top 100K
   └─ Run ads.txt crawler for Top 100K
   └─ Output: adstxt_top100k/*.txt

8. Clone Entity Database
   └─ git clone https://github.com/duckduckgo/tracker-radar.git
   └─ Move entities/ folder to Pooling/

9. Discover Static Pools
   └─ python Pooling/discover_static_pools.py
   └─ Output: static_pools.csv

10. Dynamic Pooling Analysis
    └─ Add websites to Pooling/dynamic-crawler/study_websites.txt
    └─ Build Docker image: docker build -t dynamic-crawler .
    └─ Run crawler: python Pooling/dynamic-crawler/multi_run.py
    └─ Output: crawl_<number>/<website>/*.har, *.json, *.png, *.txt
```

**Phase 4: Brand Analysis**

```
11. Collect Brands
    └─ python Advertisers/collect_brands.py
    └─ Output: brands.csv
```

### Data Flow Diagram

```
websites_to_crawl.txt
         │
         ├──► ads.txt Crawler ──► summary_adstxt.csv ─┐
         │                                            │
         │                                            ▼
         │                                    sellers.json Crawler
         │                                            │
         │                                            ▼
         │                                    summary_sellersjson.csv
         │                                            │
         │                    ┌───────────────────────┴──────────────┐
         │                    │                                       │
         │                    ▼                                       ▼
         │        Misrepresentation Detection              Static Pool Discovery
         │                    │                                       │
         │                    ▼                                       │
         │        adstxt_misrepresentations.csv                      │
         │        sellersjson_misrepresentations.csv                 │
         │                                                            │
         └──► Dynamic Crawler ──► HAR Files ──► Brand Extraction     │
                     │                                  │             │
                     │                                  ▼             │
                     │                            brands.csv          │
                     │                                                │
                     └────────────────────────────────────────────────┘
                                         │
                                         ▼
                              Complete Fraud Analysis
```

---

## Fraud Detection Mechanisms

### Detection Matrix

| Fraud Type | Detection Method | Data Sources | Severity |
|------------|------------------|--------------|----------|
| Fabricated Seller IDs | Cross-validation ads.txt vs sellers.json | summary_adstxt.csv + summary_sellersjson.csv | High |
| Direct Relationship Misrepresentation | Relationship type mismatch | summary_adstxt.csv + summary_sellersjson.csv | High |
| Reseller Relationship Misrepresentation | Seller type inconsistency | summary_adstxt.csv + summary_sellersjson.csv | Medium |
| Non-existent sellers.json | Missing file validation | sellersjson_presence.txt | High |
| Dark Pooling (Static) | Shared seller IDs across unrelated orgs | summary_adstxt.csv + entities/ | Critical |
| Dark Pooling (Dynamic) | Runtime RTB request analysis | HAR files + Header Bidding data | Critical |
| Brand Safety Violations | Brand presence on problematic sites | brands.csv | High |

### Validation Approach

**Multi-Source Validation:**
- Cross-references publisher claims (ads.txt) against exchange declarations (sellers.json)
- Combines static file analysis with runtime network capture
- Uses third-party organization data (DuckDuckGo) for independence

**Confidence Levels:**
- **Definitive Fraud:** Direct contradiction between ads.txt and sellers.json
- **Probable Fraud:** Missing sellers.json with ads.txt claims
- **Suspicious Activity:** Dark pool participation without clear business relationship
- **Confirmed Impact:** Dynamic evidence of fraudulent bid requests

---

## Technical Requirements

### Dependencies

**Python Libraries:**
```
selenium>=3.141.0
beautifulsoup4>=4.9.0
pandas>=1.0.0
requests>=2.24.0
browsermob-proxy>=0.8.0
adblockparser>=0.7
pillow>=7.0.0
tld>=0.12.0
```

Install via:
```bash
pip install -r requirements.txt
```

**System Requirements:**
- Python 3.7+
- Google Chrome (stable version)
- ChromeDriver (matching Chrome version)
- Docker (for dynamic crawling)
- 8GB+ RAM (for parallel processing)
- 50GB+ disk space (for crawl data)

**ChromeDriver Setup:**
1. Check Chrome version: `google-chrome --version`
2. Download matching ChromeDriver from https://chromedriver.chromium.org/downloads
3. Replace `chromedriver` executable in project root
4. Make executable: `chmod +x chromedriver`

### Configuration Notes

**ads.txt Crawler:**
- Timeout: 10 seconds per website
- Output directory: `./adstxt/` or `./adstxt_top100k/`
- Configurable via commenting/uncommenting lines in `crawl_adstxt.py`

**sellers.json Crawler:**
- Iterations: 5 (configurable via `range(1, 6)`)
- Timeout: Default Selenium timeout
- Special handling: Google, malformed domains
- Resume capability: Change iteration start in `crawl_sellersjson_recursively.py`

**Misrepresentation Detection:**
- Parallelization: Configurable `chunksize` and `agents` parameters
- Memory: May require 8GB+ for large datasets

**Dynamic Crawler:**
- Threads: Set `NUM_THREADS` in `multi_run.py`
- Per-website timeout: Variable (several minutes to hours)
- Chrome version: Update Dockerfile if needed
- Proxy port: BrowserMob Proxy auto-selects

### Performance Considerations

**Crawling Time Estimates:**
- ads.txt (100 websites): 30-60 minutes
- ads.txt (100K websites): 3-5 days
- sellers.json (5 iterations): 2-7 days
- Dynamic crawl (single website): 5-120 minutes
- Dynamic crawl (669 websites, 10 threads): 2-3 days

**Storage Requirements:**
- ads.txt files: ~1KB per file
- sellers.json files: 1KB-50MB per file (Google: 500MB+)
- HAR files: 10-500MB per website
- Entity database: ~200MB

---

## Output Artifacts

### Summary of Output Files

| File | Location | Description | Format |
|------|----------|-------------|--------|
| `summary_adstxt.csv` | ads.txt-crawler/ | Unified ads.txt data | CSV |
| `summary_sellersjson.csv` | sellers.json-crawler/ | Unified sellers.json data | CSV |
| `adstxt_misrepresentations.csv` | Misrepresentations/ | ads.txt fraud cases | CSV |
| `sellersjson_misrepresentations.csv` | Misrepresentations/ | sellers.json fraud cases | CSV |
| `static_pools.csv` | Pooling/ | Identified static pools | CSV |
| `brands.csv` | Advertisers/ | Brand-website mappings | CSV |
| `*.har` | Pooling/dynamic-crawler/crawl_*/ | HTTP traffic archives | JSON |
| `*.json` (HB) | Pooling/dynamic-crawler/crawl_*/ | Header Bidding data | JSON |
| `*.png` | Pooling/dynamic-crawler/crawl_*/ | Website screenshots | PNG |

### Data Schema Details

**summary_adstxt.csv:**
```
website_domain     - Publisher website (e.g., example.com)
ad_domain          - Ad exchange domain (e.g., google.com)
publisher_id       - Seller ID (e.g., pub-1234567890)
relationship_type  - DIRECT or RESELLER
certification_id   - TAG certification ID (optional)
```

**summary_sellersjson.csv:**
```
ad_domain             - Ad exchange/SSP domain
seller_domain         - Seller's domain
seller_id             - Unique seller identifier
seller_type           - PUBLISHER, INTERMEDIARY, or BOTH
seller_name           - Business name
sellerjson_presence   - Yes/No
```

**adstxt_misrepresentations.csv:**
```
website_domain         - Publisher website
ad_domain              - Ad exchange domain
seller_id              - Seller ID
misrepresentation_type - Case number (1-7)
case_description       - Human-readable description
evidence               - Supporting data
```

**static_pools.csv:**
```
pool_id            - Unique pool identifier
ad_exchange        - Ad exchange domain
seller_id          - Shared seller ID
websites_in_pool   - List of websites sharing the ID
organizations      - Parent organizations
pool_type          - Same/Different/Unknown
pool_size          - Number of websites
```

**brands.csv:**
```
website_domain     - Study website
advertising_brand  - Brand observed advertising
```

---

## Usage Recommendations

### For Researchers

1. **Reproducing Study Results:**
   - Use provided datasets from OSF repository
   - Follow complete pipeline in order
   - Adjust parallelization based on hardware

2. **Extending to New Websites:**
   - Update `websites_to_crawl.txt` with your target sites
   - Run complete pipeline
   - Use latest Tranco list for Top 100K
   - Update entity database for current organization mappings

3. **Customizing Analysis:**
   - Modify detection cases in `Misrepresentations/` for different fraud types
   - Adjust preprocessing rules in `discover_static_pools.py` for domain-specific patterns
   - Add custom filter lists for ad detection

### For Security Analysts

1. **Ad Fraud Audits:**
   - Run ads.txt and sellers.json crawlers for client websites
   - Analyze misrepresentation outputs for fraud indicators
   - Generate reports from CSV outputs

2. **Brand Safety Monitoring:**
   - Regular dynamic crawls of monitored sites
   - Track brand appearances via `brands.csv`
   - Alert on brand-site mismatches

3. **Supply Chain Transparency:**
   - Use sellers.json data to map ad-tech relationships
   - Identify unauthorized intermediaries
   - Verify publisher claims

### For Advertisers/Brands

1. **Risk Assessment:**
   - Review `brands.csv` to see where your brand appeared
   - Check `static_pools.csv` for dark pool participation
   - Analyze misrepresentation rates of publishers

2. **Blocklist Generation:**
   - Extract high-fraud websites from misrepresentation outputs
   - Identify dark pool participants
   - Create exclusion lists for DSPs

---

## Research Dataset

The complete dataset from the original research study is available at:

**OSF Repository:** https://osf.io/hxfkw/?view_only=bda006ebbd7d4ec2be869cbb198c6bd5

**Dataset Contents:**
- ads.txt files for 669 misinformation websites
- sellers.json files for discovered ad exchanges
- Misrepresentation analysis results
- Static pool identification data
- Dynamic crawl samples
- Brand advertising records

---

## Citation

If you use this framework in your research, please cite:

```bibtex
@INPROCEEDINGS{Vekaria2024AdInventoryFraud,
  author = {Y. Vekaria and R. Nithyanand and Z. Shafiq},
  booktitle = {2024 IEEE Symposium on Security and Privacy (SP)},
  title = {The Inventory is Dark and Full of Misinformation: Understanding Ad Inventory Pooling in the Ad-Tech Supply Chain},
  year = {2024},
  pages = {7-7},
  keywords = {online advertising;ad fraud;dark pooling;brand safety;misinformation;misinformation monetization;deception;ad inventory;misrepresentation},
  doi = {10.1109/SP54263.2024.00003},
  url = {https://doi.ieeecomputersociety.org/10.1109/SP54263.2024.00003},
  publisher = {IEEE Computer Society},
  address = {Los Alamitos, CA, USA},
  month = {may}
}
```

**Public Access:** https://doi.org/10.48550/arXiv.2210.06654

---

## Support & Contact

**Issues & Pull Requests:** https://github.com/Yash-Vekaria/Ad-Inventory-Fraud-Measurement/issues

**Research Inquiries:** yvekaria@ucdavis.edu

---

## License

This project is available under the terms specified in the LICENSE file.

---

**Document Version:** 1.0
**Last Updated:** November 2024
**Maintained By:** Project Contributors
