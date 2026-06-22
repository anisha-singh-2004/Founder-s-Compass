"""
NewsAPI Integration for Startup News
More reliable than web scraping, with structured data
"""
import requests
from datetime import datetime, timedelta
from pathlib import Path
import json
from typing import List, Dict

class NewsAPIFetcher:
    def __init__(self, api_key: str = None, output_dir: str = "d:/FoundersCompass/data/news"):
        """
        Initialize NewsAPI fetcher
        Get free API key from: https://newsapi.org/register
        """
        from dotenv import load_dotenv
        import os
        load_dotenv("d:/FoundersCompass/founders_dataset_pipeline/.env")
        
        self.api_key = api_key or os.getenv("NEWSAPI_KEY") or "YOUR_API_KEY_HERE"
        self.base_url = "https://newsapi.org/v2/everything"
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def fetch_startup_news(
        self,
        keywords: List[str] = None,
        days_back: int = 7,
        max_results: int = 100
    ) -> List[Dict]:
        """
        Fetch startup news from NewsAPI
        
        Args:
            keywords: Search keywords (default: Indian startup terms)
            days_back: How many days back to search
            max_results: Maximum articles to fetch
        """
        if keywords is None:
            keywords = [
                "Indian startup",
                "India funding",
                "YC India",
                "Sequoia India",
                "startup India",
                "unicorn India"
            ]
        
        articles = []
        from_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        
        for keyword in keywords:
            print(f"Fetching articles for: {keyword}")
            
            params = {
                'q': keyword,
                'from': from_date,
                'sortBy': 'publishedAt',
                'language': 'en',
                'apiKey': self.api_key,
                'pageSize': min(100, max_results)
            }
            
            try:
                response = requests.get(self.base_url, params=params, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data['status'] == 'ok':
                        for article in data.get('articles', []):
                            articles.append({
                                'title': article.get('title', ''),
                                'content': article.get('content') or article.get('description', ''),
                                'url': article.get('url', ''),
                                'source': article.get('source', {}).get('name', 'Unknown'),
                                'published_at': article.get('publishedAt', ''),
                                'author': article.get('author', ''),
                                'scraped_at': datetime.now().isoformat(),
                                'doc_id': article.get('url', '').split('/')[-1]
                            })
                        print(f"  Found {len(data.get('articles', []))} articles")
                    else:
                        print(f"  API error: {data.get('message', 'Unknown error')}")
                
                elif response.status_code == 426:
                    print(f"  Upgrade required. Free tier limit reached.")
                    break
                else:
                    print(f"  HTTP {response.status_code}: {response.text}")
                    
            except Exception as e:
                print(f"  Error: {e}")
        
        # Remove duplicates
        unique_articles = {a['url']: a for a in articles}.values()
        return list(unique_articles)
    
    def save_articles(self, articles: List[Dict], filename: str = None):
        """Save fetched articles to JSON"""
        if not filename:
            filename = f"news_articles_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        output_path = self.output_dir / filename
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(articles, f, indent=2, ensure_ascii=False)
        
        print(f"Saved {len(articles)} articles to {output_path}")
        return output_path

if __name__ == "__main__":
    # Example usage
    fetcher = NewsAPIFetcher()
    
    print("="*60)
    print("NewsAPI Startup News Fetcher")
    print("="*60)
    print("\nSETUP REQUIRED:")
    print("1. Get free API key from: https://newsapi.org/register")
    print("2. Edit this file and replace 'YOUR_API_KEY_HERE' with your key")
    print("3. Run again to fetch articles\n")
    
    # Uncomment after adding API key:
    if fetcher.api_key and fetcher.api_key != "YOUR_API_KEY_HERE":
        articles = fetcher.fetch_startup_news(days_back=7, max_results=50)
        if articles:
            fetcher.save_articles(articles)
            print(f"\nTotal articles fetched: {len(articles)}")
    else:
        print("\nError: NEWSAPI_KEY not found in .env or script.")
