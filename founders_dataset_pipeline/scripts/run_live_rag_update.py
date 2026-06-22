"""
Automated Live RAG Update Pipeline
Scrapes news, updates FAISS index, and keeps RAG system fresh
"""
import sys
from pathlib import Path

# Add scripts to path
sys.path.append(str(Path(__file__).parent))

# from scrape_news import StartupNewsScraper
from update_rag_index import IncrementalRAGUpdater
from datetime import datetime

def run_live_rag_update(max_articles_per_source: int = 30):
    """
    Complete pipeline:
    1. Scrape latest startup news
    2. Update FAISS index
    3. Report statistics
    """
    print("="*60)
    print("🚀 LIVE RAG UPDATE PIPELINE")
    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    # Step 1: Fetch news via NewsAPI
    print("\n📰 STEP 1: Fetching Startup News (NewsAPI)")
    print("-"*60)
    from fetch_news_api import NewsAPIFetcher
    
    fetcher = NewsAPIFetcher()
    all_articles = fetcher.fetch_startup_news(max_results=max_articles_per_source)
    
    if not all_articles:
        print("\n⚠️  No new articles found. Exiting.")
        return
    
    # Save articles
    articles_file = fetcher.save_articles(all_articles)
    
    # Step 2: Update FAISS index
    print("\n🔄 STEP 2: Updating FAISS Index")
    print("-"*60)
    updater = IncrementalRAGUpdater()
    updater.add_scraped_articles(str(articles_file))
    
    # Step 3: Report stats
    print("\n📊 STEP 3: Final Statistics")
    print("-"*60)
    stats = updater.get_stats()
    print(f"✅ Total vectors in index: {stats['total_vectors']}")
    print(f"✅ New articles added: {len(all_articles)}")
    print(f"✅ Index location: {stats['index_path']}")
    
    print("\n" + "="*60)
    print("🎉 PIPELINE COMPLETE!")
    print(f"⏰ Finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    print("\n💡 Next steps:")
    print("   1. Restart your backend to load the updated index")
    print("   2. Test queries about recent startup news")
    print("   3. Schedule this script to run daily/weekly")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Update RAG system with latest startup news")
    parser.add_argument(
        "--max-articles",
        type=int,
        default=30,
        help="Maximum articles to scrape per source (default: 30)"
    )
    
    args = parser.parse_args()
    
    try:
        run_live_rag_update(max_articles_per_source=args.max_articles)
    except KeyboardInterrupt:
        print("\n\n⚠️  Pipeline interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Pipeline failed: {e}")
        import traceback
        traceback.print_exc()
