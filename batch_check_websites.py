#!/usr/bin/env python3
"""
Batch Website Checker for Ad Inventory Fraud Measurement

This script automates the process of checking multiple websites for ad inventory fraud
by running the complete pipeline: ads.txt crawling, sellers.json crawling, and
discovering misrepresentations.

Usage:
    1. Put your websites in 'websites_to_crawl.txt' (one per line)
    2. Run: python batch_check_websites.py

Optional flags:
    --skip-adstxt: Skip ads.txt crawling
    --skip-sellersjson: Skip sellers.json crawling
    --skip-misrep: Skip misrepresentation discovery
    --adstxt-only: Only run ads.txt crawling and parsing
"""

import os
import sys
import subprocess
import argparse
from datetime import datetime


def log(message):
    """Print timestamped log message"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")


def run_command(cmd, cwd=None):
    """Run a shell command and return success status"""
    try:
        log(f"Running: {cmd}")
        result = subprocess.run(
            cmd,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            log(f"ERROR: Command failed with return code {result.returncode}")
            log(f"STDERR: {result.stderr}")
            return False

        log(f"SUCCESS: {cmd}")
        if result.stdout:
            print(result.stdout)
        return True

    except Exception as e:
        log(f"EXCEPTION: {str(e)}")
        return False


def validate_websites_file():
    """Check if websites_to_crawl.txt exists and has content"""
    if not os.path.exists("websites_to_crawl.txt"):
        log("ERROR: websites_to_crawl.txt not found!")
        log("Please create this file with one website per line.")
        return False

    with open("websites_to_crawl.txt", "r") as f:
        sites = [line.strip() for line in f if line.strip()]

    if not sites:
        log("ERROR: websites_to_crawl.txt is empty!")
        return False

    log(f"Found {len(sites)} websites to check")
    return True


def crawl_adstxt():
    """Run ads.txt crawler"""
    log("=" * 60)
    log("STEP 1: Crawling ads.txt files")
    log("=" * 60)

    if not run_command("python crawl_adstxt.py", cwd="ads.txt-crawler"):
        return False

    return True


def parse_adstxt():
    """Parse crawled ads.txt files"""
    log("=" * 60)
    log("STEP 2: Parsing ads.txt files")
    log("=" * 60)

    if not run_command("python parse_adstxt.py", cwd="ads.txt-crawler"):
        return False

    return True


def crawl_sellersjson():
    """Run sellers.json crawler (5 iterations)"""
    log("=" * 60)
    log("STEP 3: Crawling sellers.json files (This may take a while...)")
    log("=" * 60)

    if not run_command("python crawl_sellersjson_recursively.py", cwd="sellers.json-crawler"):
        return False

    return True


def discover_misrepresentations():
    """Discover ads.txt and sellers.json misrepresentations"""
    log("=" * 60)
    log("STEP 4: Discovering misrepresentations")
    log("=" * 60)

    log("Discovering ads.txt misrepresentations...")
    if not run_command("python discover_adstxt_misrepresentations.py", cwd="Misrepresentations"):
        return False

    log("Discovering sellers.json misrepresentations...")
    if not run_command("python discover_sellersjson_misrepresentations.py", cwd="Misrepresentations"):
        return False

    return True


def main():
    parser = argparse.ArgumentParser(description="Batch check websites for ad inventory fraud")
    parser.add_argument("--skip-adstxt", action="store_true", help="Skip ads.txt crawling")
    parser.add_argument("--skip-sellersjson", action="store_true", help="Skip sellers.json crawling")
    parser.add_argument("--skip-misrep", action="store_true", help="Skip misrepresentation discovery")
    parser.add_argument("--adstxt-only", action="store_true", help="Only run ads.txt crawling and parsing")

    args = parser.parse_args()

    log("Starting batch website fraud check")
    log("=" * 60)

    # Validate input
    if not validate_websites_file():
        sys.exit(1)

    # Run pipeline
    success = True

    if not args.skip_adstxt:
        if not crawl_adstxt():
            log("ERROR: ads.txt crawling failed!")
            success = False
        elif not parse_adstxt():
            log("ERROR: ads.txt parsing failed!")
            success = False

    if args.adstxt_only:
        log("=" * 60)
        log("Completed ads.txt-only check")
        log("Results: ads.txt-crawler/summary_adstxt.csv")
        return

    if not args.skip_sellersjson and success:
        if not crawl_sellersjson():
            log("ERROR: sellers.json crawling failed!")
            success = False

    if not args.skip_misrep and success:
        if not discover_misrepresentations():
            log("ERROR: Misrepresentation discovery failed!")
            success = False

    # Summary
    log("=" * 60)
    if success:
        log("✓ COMPLETED SUCCESSFULLY")
        log("")
        log("Results can be found in:")
        log("  - ads.txt-crawler/summary_adstxt.csv")
        log("  - sellers.json-crawler/summary_sellersjson.csv")
        log("  - Misrepresentations/adstxt_misrepresentations.csv")
        log("  - Misrepresentations/sellersjson_misrepresentations.csv")
    else:
        log("✗ COMPLETED WITH ERRORS")
        log("Check the logs above for details")
        sys.exit(1)


if __name__ == "__main__":
    main()
