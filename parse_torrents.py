#!/usr/bin/env python3
"""
Anna's Archive Torrent Parser
Fetches and parses torrent links from Anna's Archive zlib page,
filtering out metadata torrents and downloading the data torrents.
"""

import os
import re
import sys
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
import hashlib

# Configuration
SOURCE_URL = "https://annas-archive.org/torrents/zlib"
OUTPUT_DIR = "/output"
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"


def setup_output_dir():
    """Create output directory if it doesn't exist."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"✓ Output directory ready: {OUTPUT_DIR}")


def fetch_page(url):
    """Fetch the HTML content from the given URL."""
    print(f"Fetching page: {url}")
    headers = {"User-Agent": USER_AGENT}

    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        print(f"✓ Page fetched successfully ({len(response.content)} bytes)")
        return response.text
    except requests.RequestException as e:
        print(f"✗ Error fetching page: {e}", file=sys.stderr)
        sys.exit(1)


def parse_torrent_links(html, base_url):
    """
    Parse HTML and extract torrent links, filtering out metadata torrents.
    Returns a list of torrent URLs.
    """
    soup = BeautifulSoup(html, 'html.parser')
    torrent_links = []

    # Find all links that point to .torrent files
    all_links = soup.find_all('a', href=True)

    for link in all_links:
        href = link['href']

        # Check if it's a torrent link
        if '.torrent' in href.lower():
            # Convert to absolute URL if needed
            absolute_url = urljoin(base_url, href)

            # Filter out metadata torrents
            # Common patterns: "metadata", "_meta", "-metadata"
            link_text = link.get_text().lower()
            href_lower = href.lower()

            is_metadata = any([
                'metadata' in href_lower,
                'metadata' in link_text,
                '_meta' in href_lower,
                '-meta' in href_lower,
            ])

            if not is_metadata:
                torrent_links.append({
                    'url': absolute_url,
                    'text': link.get_text().strip(),
                    'filename': os.path.basename(urlparse(absolute_url).path)
                })
                print(f"  Found: {link.get_text().strip()}")
            else:
                print(f"  Skipped (metadata): {link.get_text().strip()}")

    return torrent_links


def download_torrent(torrent_info, output_dir):
    """Download a single torrent file."""
    url = torrent_info['url']
    filename = torrent_info['filename']

    # Sanitize filename
    filename = re.sub(r'[^\w\-_\.]', '_', filename)
    if not filename.endswith('.torrent'):
        filename += '.torrent'

    filepath = os.path.join(output_dir, filename)

    print(f"  Downloading: {filename}")

    try:
        headers = {"User-Agent": USER_AGENT}
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        # Write torrent file
        with open(filepath, 'wb') as f:
            f.write(response.content)

        # Calculate hash for verification
        file_hash = hashlib.md5(response.content).hexdigest()
        print(f"    ✓ Saved: {filename} (MD5: {file_hash[:8]}...)")

        return filepath
    except requests.RequestException as e:
        print(f"    ✗ Error downloading {filename}: {e}", file=sys.stderr)
        return None


def create_batch_file(torrent_files, output_dir):
    """Create a batch file to add all torrents to qBittorrent."""
    batch_file = os.path.join(output_dir, "add_to_qbittorrent.sh")

    with open(batch_file, 'w') as f:
        f.write("#!/bin/bash\n")
        f.write("# Batch script to add all torrents to qBittorrent\n")
        f.write("# Usage: ./add_to_qbittorrent.sh [qbittorrent_host] [port]\n\n")
        f.write("HOST=${1:-localhost}\n")
        f.write("PORT=${2:-8080}\n\n")

        for torrent_file in torrent_files:
            if torrent_file:
                filename = os.path.basename(torrent_file)
                f.write(f'echo "Adding {filename}..."\n')
                f.write(f'curl -F "torrents=@{torrent_file}" "http://$HOST:$PORT/api/v2/torrents/add"\n')
                f.write("sleep 1\n\n")

        f.write('echo "All torrents added!"\n')

    os.chmod(batch_file, 0o755)
    print(f"✓ Created batch script: {batch_file}")


def create_summary(torrent_links, downloaded_files, output_dir):
    """Create a summary file with all torrent information."""
    summary_file = os.path.join(output_dir, "torrents_summary.txt")

    with open(summary_file, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("Anna's Archive ZLib Torrents - Download Summary\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Source: {SOURCE_URL}\n")
        f.write(f"Total torrents found: {len(torrent_links)}\n")
        f.write(f"Successfully downloaded: {len([f for f in downloaded_files if f])}\n\n")

        f.write("Downloaded Torrents:\n")
        f.write("-" * 80 + "\n")
        for i, torrent_info in enumerate(torrent_links, 1):
            f.write(f"{i}. {torrent_info['text']}\n")
            f.write(f"   URL: {torrent_info['url']}\n")
            f.write(f"   File: {torrent_info['filename']}\n\n")

    print(f"✓ Created summary: {summary_file}")


def main():
    """Main execution function."""
    print("=" * 80)
    print("Anna's Archive ZLib Torrent Parser")
    print("=" * 80)
    print()

    # Setup
    setup_output_dir()

    # Fetch and parse
    html = fetch_page(SOURCE_URL)
    torrent_links = parse_torrent_links(html, SOURCE_URL)

    if not torrent_links:
        print("\n✗ No non-metadata torrent links found!")
        sys.exit(1)

    print(f"\n✓ Found {len(torrent_links)} non-metadata torrent(s)")
    print()

    # Download all torrents
    print("Downloading torrents...")
    print("-" * 80)
    downloaded_files = []

    for i, torrent_info in enumerate(torrent_links, 1):
        print(f"[{i}/{len(torrent_links)}]")
        filepath = download_torrent(torrent_info, OUTPUT_DIR)
        downloaded_files.append(filepath)
        time.sleep(1)  # Be nice to the server

    print()

    # Create helper files
    create_batch_file(downloaded_files, OUTPUT_DIR)
    create_summary(torrent_links, downloaded_files, OUTPUT_DIR)

    # Final summary
    successful = len([f for f in downloaded_files if f])
    print()
    print("=" * 80)
    print(f"✓ Complete! Downloaded {successful}/{len(torrent_links)} torrents")
    print(f"✓ Torrent files saved to: {OUTPUT_DIR}")
    print("=" * 80)
    print()
    print("Next steps:")
    print("1. Check the 'torrents_summary.txt' file for details")
    print("2. Upload the .torrent files to qBittorrent manually, or")
    print("3. Use the 'add_to_qbittorrent.sh' script to add them via API")
    print()


if __name__ == "__main__":
    main()
