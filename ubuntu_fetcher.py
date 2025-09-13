#!/usr/bin/env python3
import os
import re
import requests
import mimetypes
from urllib.parse import urlparse, unquote

FETCH_DIR = "Fetched_Images"
MAX_SIZE = 10 * 1024 * 1024  # 10 MB limit (simple safety)

def sanitize_filename(name):
    """Turn a URL path into a safe filename."""
    name = unquote(name or "")
    name = os.path.basename(name)
    name = re.sub(r'[^A-Za-z0-9._-]', '_', name)  # keep it simple and safe
    return name

def unique_path(directory, filename):
    """If filename exists, append _1, _2, ... to avoid duplicates."""
    base, ext = os.path.splitext(filename)
    candidate = filename
    i = 1
    while os.path.exists(os.path.join(directory, candidate)):
        candidate = f"{base}_{i}{ext}"
        i += 1
    return os.path.join(directory, candidate)

def fetch_image(url):
    try:
        os.makedirs(FETCH_DIR, exist_ok=True)

        headers = {"User-Agent": "UbuntuImageFetcher/1.0"}
        resp = requests.get(url, timeout=10, stream=True, headers=headers)
        resp.raise_for_status()

        content_type = resp.headers.get("Content-Type", "").split(";")[0].lower()
        if not content_type.startswith("image/"):
            print(f"✗ Not an image (Content-Type: {content_type})")
            resp.close()
            return False

        length = resp.headers.get("Content-Length")
        if length and int(length) > MAX_SIZE:
            print("✗ Image too large (over 10 MB).")
            resp.close()
            return False

        parsed = urlparse(url)
        filename = sanitize_filename(parsed.path) or sanitize_filename(parsed.netloc)
        if not filename:
            # fallback: use extension from content-type
            ext = mimetypes.guess_extension(content_type) or ".jpg"
            filename = f"downloaded_image{ext}"
        if not os.path.splitext(filename)[1]:
            ext = mimetypes.guess_extension(content_type) or ""
            filename += ext

        path = unique_path(FETCH_DIR, filename)

        with open(path, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        resp.close()

        print(f"✓ Successfully fetched: {os.path.basename(path)}")
        print(f"✓ Image saved to {path}")
        return True

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error: {e}")
        return False
    except Exception as e:
        print(f"✗ An error occurred: {e}")
        return False

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    url = input("Please enter the image URL: ").strip()
    if not url:
        print("No URL provided. Exiting.")
        return
    fetch_image(url)
    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
