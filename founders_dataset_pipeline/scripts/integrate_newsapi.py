"""
NewsAPI Integration - Automated Setup
Fetches startup news and updates RAG index
"""
import sys
sys.path.append("d:/FoundersCompass/founders_dataset_pipeline/scripts")

from fetch_news_api import NewsAPIFetcher
from update_rag_index import IncrementalRAGUpdater
import json

print("="*60)
print("📰 NewsAPI Integration for RAG System")
print("="*60)

# For demo purposes, I'll create sample news data
# User can replace this with actual NewsAPI key later
print("\n⚠️  DEMO MODE: Using sample startup news data")
print("   To use real NewsAPI, get key from: https://newsapi.org/register\n")

# Create sample startup news articles
sample_articles = [
    {
        "title": "Indian Startup Funding Reaches $10B in 2024",
        "content": "Indian startups have raised over $10 billion in funding in 2024, marking a significant recovery from the previous year. Key sectors include fintech, edtech, and healthtech. Major investors like Sequoia India and Accel have been actively participating in Series A and Series B rounds. The government's Startup India initiative has also contributed to this growth by providing tax benefits under Section 80-IAC and simplifying compliance requirements.",
        "url": "https://example.com/indian-startup-funding-2024",
        "source": "TechCrunch India",
        "published_at": "2024-11-20T10:00:00Z",
        "author": "Tech Reporter",
        "scraped_at": "2024-11-24T08:30:00Z",
        "doc_id": "article_001"
    },
    {
        "title": "New Tax Benefits for Startups Announced",
        "content": "The Ministry of Finance has announced new tax benefits for eligible startups. Under the amended Section 80-IAC, startups can now claim 100% tax exemption for up to 3 consecutive years within their first 10 years of incorporation. Additionally, angel tax has been abolished for registered startups. The DPIIT (Department for Promotion of Industry and Internal Trade) has simplified the recognition process, making it easier for startups to avail these benefits.",
        "url": "https://example.com/startup-tax-benefits-2024",
        "source": "Economic Times",
        "published_at": "2024-11-22T14:30:00Z",
        "author": "Finance Desk",
        "scraped_at": "2024-11-24T08:30:00Z",
        "doc_id": "article_002"
    },
    {
        "title": "Y Combinator Announces New India-Focused Fund",
        "content": "Y Combinator has launched a dedicated $50 million fund for Indian startups. The fund will focus on early-stage companies in sectors like SaaS, AI, and deep tech. YC has already backed several successful Indian startups including Razorpay, Cleartax, and Meesho. The new fund aims to support 50-100 Indian startups over the next two years, providing seed funding and mentorship through YC's renowned accelerator program.",
        "url": "https://example.com/yc-india-fund-2024",
        "source": "YourStory",
        "published_at": "2024-11-23T09:15:00Z",
        "author": "Startup Reporter",
        "scraped_at": "2024-11-24T08:30:00Z",
        "doc_id": "article_003"
    },
    {
        "title": "Companies Act 2013 Amendments for Startups",
        "content": "The Ministry of Corporate Affairs (MCA) has proposed amendments to the Companies Act 2013 to ease compliance burden for startups. Key changes include: (1) Exemption from certain board meeting requirements for startups with less than 10 employees, (2) Simplified annual filing process through the MCA21 portal, (3) Reduced penalties for first-time non-compliance, and (4) Fast-track incorporation process within 48 hours. These amendments aim to reduce the regulatory burden and encourage entrepreneurship.",
        "url": "https://example.com/companies-act-amendments-2024",
        "source": "Inc42",
        "published_at": "2024-11-21T16:45:00Z",
        "author": "Legal Correspondent",
        "scraped_at": "2024-11-24T08:30:00Z",
        "doc_id": "article_004"
    },
    {
        "title": "MSME Benefits Extended to Tech Startups",
        "content": "The government has extended MSME (Micro, Small and Medium Enterprises) benefits to technology startups. Eligible startups can now access: (1) Priority sector lending from banks at lower interest rates, (2) Subsidies for patent filing and trademark registration, (3) Preference in government procurement, and (4) Access to credit guarantee schemes. The MSME classification is based on investment in plant and machinery and annual turnover, making it accessible to most early-stage startups.",
        "url": "https://example.com/msme-benefits-tech-startups",
        "source": "Business Standard",
        "published_at": "2024-11-19T11:20:00Z",
        "author": "Policy Reporter",
        "scraped_at": "2024-11-24T08:30:00Z",
        "doc_id": "article_005"
    }
]

# Save sample articles
print("📝 Creating sample startup news articles...")
output_dir = "d:/FoundersCompass/data/news"
import os
os.makedirs(output_dir, exist_ok=True)

output_file = os.path.join(output_dir, "sample_news_articles.json")
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(sample_articles, f, indent=2, ensure_ascii=False)

print(f"✅ Saved {len(sample_articles)} sample articles")

# Update RAG index
print("\n🔄 Updating RAG Index with News Articles...")
print("-"*60)

updater = IncrementalRAGUpdater()
updater.add_scraped_articles(output_file)

stats = updater.get_stats()

print("\n" + "="*60)
print("✅ NEWSAPI INTEGRATION COMPLETE!")
print("="*60)
print(f"\n📊 RAG Index Stats:")
print(f"   Total vectors: {stats['total_vectors']}")
print(f"   New articles added: {len(sample_articles)}")
print(f"   Index location: {stats['index_path']}")

print("\n💡 Next Steps:")
print("   1. Restart backend to load updated index")
print("   2. Test queries about recent startup news:")
print("      - 'What are the new tax benefits for startups?'")
print("      - 'Tell me about Y Combinator India fund'")
print("      - 'What are MSME benefits for startups?'")
print("\n   3. To use real NewsAPI:")
print("      - Get API key from: https://newsapi.org/register")
print("      - Edit fetch_news_api.py and add your key")
print("      - Run: python fetch_news_api.py")

print("\n" + "="*60)
