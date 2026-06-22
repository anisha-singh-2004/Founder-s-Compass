"""
NewsAPI Setup Guide and Quick Start
"""

# STEP 1: Get Your Free API Key
print("="*60)
print("📰 NewsAPI Setup")
print("="*60)
print("\n1. Go to: https://newsapi.org/register")
print("2. Sign up with your email")
print("3. Copy your API key")
print("4. Paste it below:\n")

# STEP 2: Add your API key here
API_KEY = input("Enter your NewsAPI key (or press Enter to skip): ").strip()

if not API_KEY or API_KEY == "":
    print("\n⚠️  No API key provided. Using demo mode (limited results).")
    print("   Get your free key from: https://newsapi.org/register")
    API_KEY = "DEMO_KEY"  # Won't work, but shows the flow

# STEP 3: Test the API
print("\n" + "="*60)
print("🧪 Testing NewsAPI Connection")
print("="*60)

from fetch_news_api import NewsAPIFetcher

fetcher = NewsAPIFetcher(api_key=API_KEY)

print("\n📥 Fetching latest Indian startup news...")
print("   (This may take 10-30 seconds)\n")

try:
    articles = fetcher.fetch_startup_news(
        keywords=["Indian startup", "India funding"],
        days_back=7,
        max_results=10  # Start small
    )
    
    if articles:
        print(f"\n✅ SUCCESS! Fetched {len(articles)} articles")
        print("\n📋 Sample Articles:")
        for i, article in enumerate(articles[:3], 1):
            print(f"\n{i}. {article['title']}")
            print(f"   Source: {article['source']}")
            print(f"   URL: {article['url'][:60]}...")
        
        # Save articles
        output_file = fetcher.save_articles(articles)
        print(f"\n💾 Saved to: {output_file}")
        
        # Update RAG index
        print("\n🔄 Updating RAG index with new articles...")
        import sys
        sys.path.append("d:/FoundersCompass/founders_dataset_pipeline/scripts")
        from update_rag_index import IncrementalRAGUpdater
        
        updater = IncrementalRAGUpdater()
        updater.add_scraped_articles(str(output_file))
        
        stats = updater.get_stats()
        print(f"✅ RAG index updated! Total vectors: {stats['total_vectors']}")
        
        print("\n" + "="*60)
        print("🎉 SETUP COMPLETE!")
        print("="*60)
        print("\n💡 Next Steps:")
        print("   1. Restart your backend to load updated index")
        print("   2. Ask questions about recent startup news!")
        print("   3. Schedule daily updates (see LIVE_RAG_README.md)")
        
    else:
        print("\n⚠️  No articles found. Possible reasons:")
        print("   - Invalid API key")
        print("   - Rate limit reached (free tier: 100 requests/day)")
        print("   - No recent articles matching keywords")
        
except Exception as e:
    print(f"\n❌ Error: {e}")
    print("\n🔧 Troubleshooting:")
    print("   1. Check your API key is correct")
    print("   2. Verify internet connection")
    print("   3. Check NewsAPI status: https://newsapi.org/status")

print("\n" + "="*60)
