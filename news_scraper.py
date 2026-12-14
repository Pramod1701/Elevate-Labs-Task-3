import argparse
import sys
from datetime import datetime

import requests
from bs4 import BeautifulSoup

DEFAULT_URL = "https://www.bbc.com/news"
DEFAULT_OUTPUT = "headlines.txt"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}
def fetch_html(url: str, timeout: int = 15) -> str:
    """Step 1: download the page HTML."""
    response = requests.get(url, headers=HEADERS, timeout=timeout)
    response.raise_for_status()  # raises on 4xx / 5xx
    return response.text
def parse_headlines(html: str, limit: int = 30) -> list[str]:
    """Step 2: parse <h2> (then <h3>, then <title>) tags into clean headlines."""
    soup = BeautifulSoup(html, "html.parser")
    headlines: list[str] = []
    seen: set[str] = set()
    for tag_name in ("h2", "h3"):
        for tag in soup.find_all(tag_name):
            text = " ".join(tag.get_text(separator=" ", strip=True).split())
            if len(text) < 15 or text.lower() in seen:
                continue
            seen.add(text.lower())
            headlines.append(text)
            if len(headlines) >= limit:
                return headlines
        if headlines:  
            break
    if not headlines and soup.title and soup.title.string:
        headlines.append(soup.title.string.strip())
    return headlines
def save_headlines(headlines: list[str], url: str, path: str) -> None:
    """Step 3: write the headlines to a .txt file."""
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"Top headlines from {url}\n")
        f.write(f"Scraped on {stamp}\n")
        f.write("=" * 60 + "\n")
        for i, title in enumerate(headlines, start=1):
            f.write(f"{i}. {title}\n")
def main() -> int:
    parser = argparse.ArgumentParser(description="Scrape top news headlines.")
    parser.add_argument("--url", default=DEFAULT_URL, help="news site URL")
    parser.add_argument("--output", default=DEFAULT_OUTPUT, help="output .txt file")
    parser.add_argument("--limit", type=int, default=30, help="max headlines")
    args = parser.parse_args()
    try:
        html = fetch_html(args.url)
    except requests.RequestException as err:
        print(f"Could not fetch {args.url}: {err}", file=sys.stderr)
        return 1
    headlines = parse_headlines(html, args.limit)
    if not headlines:
        print("No headlines found - the site layout may need different tags.")
        return 1
    save_headlines(headlines, args.url, args.output)
    print(f"Saved {len(headlines)} headlines to {args.output}")
    return 0
if __name__ == "__main__":
    sys.exit(main())
