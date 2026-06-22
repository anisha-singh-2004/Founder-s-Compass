import requests
from bs4 import BeautifulSoup
import time
import json

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; StartupScraper/1.0; +https://example.com)"
}

def fetch_page(url):
    resp = requests.get(url, headers=HEADERS)
    resp.raise_for_status()
    return resp.text

def parse_yourstory_startups(page_html):
    soup = BeautifulSoup(page_html, "html.parser")
    articles = []
    # On YourStory startup category page, article links are <a> inside h2 or similar
    for card in soup.select("div._1mb-style, div.story-card"):  # may need to adjust selector
        a = card.find("a", href=True)
        if not a:
            continue
        title = a.get_text(strip=True)
        link = a["href"]
        # get snippet / description
        desc_tag = card.find("p")
        snippet = desc_tag.get_text(strip=True) if desc_tag else None
        articles.append({
            "title": title,
            "url": link,
            "snippet": snippet,
            "source": "YourStory"
        })
    return articles

def parse_inc42_30_to_watch(page_html):
    soup = BeautifulSoup(page_html, "html.parser")
    articles = []
    # On Inc42 30-startups-to-watch pages, use article cards
    for card in soup.select("div.td-module-container, div.content-inner"):
        a = card.find("a", href=True)
        if not a:
            continue
        title = a.get_text(strip=True)
        link = a["href"]
        # snippet = a parent / sibling paragraph
        snippet = None
        p = card.find("p")
        if p:
            snippet = p.get_text(strip=True)
        articles.append({
            "title": title,
            "url": link,
            "snippet": snippet,
            "source": "Inc42"
        })
    return articles

def fetch_full_article(url):
    html = fetch_page(url)
    soup = BeautifulSoup(html, "html.parser")
    # Adjust based on site structure:
    # For YourStory: article content may be in <div class="story-content"> or <article>
    content_div = soup.find("div", class_="story-content") or soup.find("article")
    if not content_div:
        return None
    paragraphs = [p.get_text(strip=True) for p in content_div.find_all("p")]
    return "\n".join(paragraphs)

def scrape_yourstory(pages=5):
    base = "https://yourstory.com/category/startups/page/{page}"
    results = []
    for i in range(1, pages + 1):
        url = base.format(page=i)
        print(f"Fetching YourStory page: {url}")
        html = fetch_page(url)
        arts = parse_yourstory_startups(html)
        for art in arts:
            # optionally fetch full article
            art["full_text"] = fetch_full_article(art["url"])
            time.sleep(1)  # polite
        results.extend(arts)
        time.sleep(1)
    return results

def scrape_inc42(pages=3):
    base = "https://inc42.com/startups/30-startups-to-watch-startups-that-caught-our-eyes-in-{month}-{year}/"
    # manually list page URLs or generate if pattern known
    # Example for a few months
    month_years = [("january", "2025"), ("february", "2025"), ("march", "2025")]
    results = []
    for month, year in month_years[:pages]:
        url = base.format(month=month, year=year)
        print(f"Fetching Inc42 page: {url}")
        html = fetch_page(url)
        arts = parse_inc42_30_to_watch(html)
        for art in arts:
            art["full_text"] = fetch_full_article(art["url"])
            time.sleep(1)
        results.extend(arts)
        time.sleep(1)
    return results

def save_jsonl(data, filename):
    with open(filename, "w", encoding="utf-8") as f:
        for item in data:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

def main():
    yourstory_data = scrape_yourstory(pages=5)
    inc42_data = scrape_inc42(pages=3)
    all_data = yourstory_data + inc42_data
    save_jsonl(all_data, "startup_articles.jsonl")
    print(f"Saved {len(all_data)} articles.")

if __name__ == "__main__":
    main()
