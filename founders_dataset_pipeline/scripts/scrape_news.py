"""
Web scraper for Indian startup news sources
Targets: Inc42, YourStory, VCCircle, ET Startups
"""
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import json
import time
from pathlib import Path
from typing import List, Dict
import hashlib

class StartupNewsScraper:
    def __init__(self, output_dir: str = "d:/FoundersCompass/data/scraped"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.scraped_urls_file = self.output_dir / "scraped_urls.json"
        self.scraped_urls = self._load_scraped_urls()
        
    def _load_scraped_urls(self) -> set:
        """Load previously scraped URLs to avoid duplicates"""
        if self.scraped_urls_file.exists():
            with open(self.scraped_urls_file, 'r') as f:
                return set(json.load(f))
        return set()
    
    def _save_scraped_url(self, url: str):
        """Mark URL as scraped"""
        self.scraped_urls.add(url)
        with open(self.scraped_urls_file, 'w') as f:
            json.dump(list(self.scraped_urls), f, indent=2)
    
    def scrape_inc42(self, max_articles: int = 50) -> List[Dict]:
        """Scrape Inc42 startup news"""
        print("🔍 Scraping Inc42...")
        articles = []
        
        try:
            # Inc42 startup news section
            url = "https://inc42.com/buzz/"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Referer': 'https://www.google.com/'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find article links (adjust selectors based on actual site structure)
            article_links = soup.find_all('a', class_='post-title', limit=max_articles)
            
            for link in article_links:
                article_url = link.get('href')
                if article_url and article_url not in self.scraped_urls:
                    article_data = self._scrape_article(article_url, headers)
                    if article_data:
                        articles.append(article_data)
                        self._save_scraped_url(article_url)
                    time.sleep(1)  # Be polite
            
            print(f"✅ Scraped {len(articles)} articles from Inc42")
            
        except Exception as e:
            print(f"❌ Error scraping Inc42: {e}")
        
        return articles
    
    def scrape_yourstory(self, max_articles: int = 50) -> List[Dict]:
        """Scrape YourStory"""
        print("🔍 Scraping YourStory...")
        articles = []
        
        try:
            url = "https://yourstory.com/startups"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Referer': 'https://www.google.com/'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find article links
            article_links = soup.find_all('a', href=True, limit=max_articles)
            
            for link in article_links:
                article_url = link.get('href')
                if article_url and '/2024/' in article_url and article_url not in self.scraped_urls:
                    if not article_url.startswith('http'):
                        article_url = f"https://yourstory.com{article_url}"
                    
                    article_data = self._scrape_article(article_url, headers)
                    if article_data:
                        articles.append(article_data)
                        self._save_scraped_url(article_url)
                    time.sleep(1)
            
            print(f"✅ Scraped {len(articles)} articles from YourStory")
            
        except Exception as e:
            print(f"❌ Error scraping YourStory: {e}")
        
        return articles
    
    def _scrape_article(self, url: str, headers: dict) -> Dict:
        """Scrape individual article content"""
        try:
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract title
            title = soup.find('h1')
            title_text = title.get_text(strip=True) if title else "No Title"
            
            # Extract content (try common selectors)
            content_selectors = ['article', '.post-content', '.entry-content', 'main']
            content_text = ""
            
            for selector in content_selectors:
                content = soup.select_one(selector)
                if content:
                    # Remove scripts and styles
                    for script in content(['script', 'style']):
                        script.decompose()
                    content_text = content.get_text(separator='\n', strip=True)
                    break
            
            if not content_text or len(content_text) < 100:
                return None
            
            return {
                'title': title_text,
                'content': content_text,
                'url': url,
                'source': 'Inc42' if 'inc42' in url else 'YourStory',
                'scraped_at': datetime.now().isoformat(),
                'doc_id': hashlib.md5(url.encode()).hexdigest()
            }
            
        except Exception as e:
            print(f"⚠️  Error scraping {url}: {e}")
            return None
    
    def save_articles(self, articles: List[Dict], filename: str = None):
        """Save scraped articles to JSON"""
        if not filename:
            filename = f"scraped_articles_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        output_path = self.output_dir / filename
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(articles, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved {len(articles)} articles to {output_path}")
        return output_path

if __name__ == "__main__":
    scraper = StartupNewsScraper()
    
    # Scrape from multiple sources
    all_articles = []
    all_articles.extend(scraper.scrape_inc42(max_articles=20))
    all_articles.extend(scraper.scrape_yourstory(max_articles=20))
    
    # Save results
    if all_articles:
        scraper.save_articles(all_articles)
        print(f"\n🎉 Total articles scraped: {len(all_articles)}")
    else:
        print("\n⚠️  No articles scraped")
