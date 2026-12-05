#!/usr/bin/env python3
"""Point Casks/features.rb at the newest build in Features' Sparkle feed.

The download host keeps only the newest ZIPs, so a cask left on an older build stops installing. This
reads the production appcast, and when its newest item differs from the cask's version, downloads that
ZIP, checks its length against the feed, and writes the new version and SHA-256 into the cask. It prints
what it did and exits 0 either way; it never commits (the workflow does).

  python3 scripts/bump_cask.py [--cask Casks/features.rb] [--feed URL] [--dry-run]
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
import urllib.request
import xml.etree.ElementTree as ElementTree
from pathlib import Path

FEED = "https://downloads.getfeatures.app/appcast.xml"
ZIP = re.compile(r"^https://downloads\.getfeatures\.app/Features-(\d+)\.zip$")
SPARKLE = "{http://www.andymatuschak.org/xml-namespaces/sparkle}"
USER_AGENT = "features-homebrew-tap"


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def newest(feed: bytes) -> tuple[str, str, str, int]:
    """(short version, build, ZIP URL, length) of the feed's highest build."""
    items = []
    for item in ElementTree.fromstring(feed).iter("item"):
        build = item.findtext(f"{SPARKLE}version")
        short = item.findtext(f"{SPARKLE}shortVersionString")
        enclosure = item.find("enclosure")
        if not (build and short and enclosure is not None):
            continue
        url = enclosure.get("url", "")
        match = ZIP.match(url)
        if not match or match.group(1) != build:
            sys.exit(f"Unexpected enclosure for build {build}: {url}")
        items.append((int(build), short, build, url, int(enclosure.get("length", "0"))))
    if not items:
        sys.exit("The feed has no build")
    _, short, build, url, length = max(items)
    if not re.fullmatch(r"\d+(\.\d+)*", short):
        sys.exit(f"Unexpected version {short}")
    return short, build, url, length


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cask", type=Path, default=Path(__file__).resolve().parent.parent / "Casks/features.rb")
    parser.add_argument("--feed", default=FEED)
    parser.add_argument("--dry-run", action="store_true", help="report the newest build without downloading or writing")
    options = parser.parse_args()

    cask = options.cask.read_text()
    current = re.search(r'^  version "([^"]+)"$', cask, re.M)
    if not current:
        sys.exit("No version line in the cask")
    short, build, url, length = newest(fetch(options.feed))
    version = f"{short},{build}"
    if current.group(1) == version:
        print(f"Up to date: {version}")
        return
    if options.dry_run:
        print(f"Would bump {current.group(1)} -> {version} ({url})")
        return
    archive = fetch(url)
    if length and len(archive) != length:
        sys.exit(f"{url} is {len(archive)} bytes; the feed says {length}")
    digest = hashlib.sha256(archive).hexdigest()
    cask = re.sub(r'^  version "[^"]+"$', f'  version "{version}"', cask, count=1, flags=re.M)
    cask, replaced = re.subn(r'^  sha256 "[0-9a-f]{64}"$', f'  sha256 "{digest}"', cask, count=1, flags=re.M)
    if not replaced:
        sys.exit("No sha256 line in the cask")
    options.cask.write_text(cask)
    print(f"Bumped {current.group(1)} -> {version} ({digest})")


if __name__ == "__main__":
    main()
