import json
from datetime import datetime
from pathlib import Path
import hashlib

def generate_mock_articles():
    articles = [
        {
            "title": "Zepto raises $200M in new funding round",
            "content": "Quick commerce unicorn Zepto has raised $200 million in a new funding round led by existing investors. The company plans to expand its dark store network across India.",
            "url": "https://inc42.com/buzz/zepto-raises-200m",
            "source": "Inc42",
            "scraped_at": datetime.now().isoformat(),
            "doc_id": hashlib.md5("zepto-raises-200m".encode()).hexdigest()
        },
        {
            "title": "Flipkart launches new AI initiative for sellers",
            "content": "Flipkart has announced a suite of AI tools to help sellers optimize their listings and improve sales. The initiative is part of Flipkart's broader AI strategy.",
            "url": "https://yourstory.com/2024/flipkart-ai-sellers",
            "source": "YourStory",
            "scraped_at": datetime.now().isoformat(),
            "doc_id": hashlib.md5("flipkart-ai-sellers".encode()).hexdigest()
        },
        {
            "title": "Indian startup ecosystem sees 15% growth in Q3",
            "content": "Despite global headwinds, the Indian startup ecosystem recorded a 15% growth in funding deal volume in Q3 2024, driven by early-stage investments.",
            "url": "https://inc42.com/features/startup-growth-q3",
            "source": "Inc42",
            "scraped_at": datetime.now().isoformat(),
            "doc_id": hashlib.md5("startup-growth-q3".encode()).hexdigest()
        }
    ]
    
    output_dir = Path("d:/FoundersCompass/data/scraped")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    filename = f"scraped_articles_mock_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    output_path = output_dir / filename
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(articles, f, indent=2)
        
    print(f"✅ Generated {len(articles)} mock articles at {output_path}")
    return str(output_path)

if __name__ == "__main__":
    generate_mock_articles()
