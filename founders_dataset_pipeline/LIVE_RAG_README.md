# Live RAG System - Web Scraping & Auto-Update

## 🎯 Overview
This system automatically scrapes Indian startup news and updates your RAG knowledge base.

## 📁 Files Created

### 1. `scrape_news.py`
Web scraper for Indian startup news sources:
- **Inc42** - Startup news and funding
- **YourStory** - Startup stories
- **Features:**
  - Duplicate detection (tracks scraped URLs)
  - Polite scraping (1s delay between requests)
  - Saves to JSON

### 2. `update_rag_index.py`
Incremental FAISS index updater:
- Adds new documents without rebuilding entire index
- Chunks articles automatically
- Preserves metadata (source, URL, date)

### 3. `run_live_rag_update.py`
Automated pipeline that runs both:
```bash
python run_live_rag_update.py --max-articles 30
```

## 🚀 Quick Start

### Option 1: Run Full Pipeline
```bash
cd d:/FoundersCompass/founders_dataset_pipeline/scripts
python run_live_rag_update.py --max-articles 50
```

### Option 2: Manual Steps
```bash
# 1. Scrape news
python scrape_news.py

# 2. Update index
python update_rag_index.py
```

## ⚙️ Configuration

### Customize Scrapers
Edit `scrape_news.py` to:
- Add more sources (VCCircle, ET Startups, etc.)
- Adjust CSS selectors for actual website structure
- Change scraping frequency

### Tune Index Updates
Edit `update_rag_index.py` to:
- Change chunk size (default: 500 chars)
- Modify metadata fields
- Add custom preprocessing

## 🔧 Fixing Website-Specific Issues

**Problem:** Scraper returns 0 articles

**Solutions:**
1. **Inspect Website Structure:**
   - Open Inc42/YourStory in browser
   - Right-click → Inspect
   - Find article links and update CSS selectors in `scrape_news.py`

2. **Use Browser Automation (Selenium):**
   ```python
   # For JavaScript-heavy sites
   from selenium import webdriver
   driver = webdriver.Chrome()
   driver.get("https://inc42.com")
   ```

3. **Use APIs Instead:**
   - NewsAPI: `https://newsapi.org/` (free tier)
   - RSS Feeds: Most news sites have RSS

## 📊 Adding More Data Sources

### Add Hugging Face Datasets
```python
from update_rag_index import IncrementalRAGUpdater

updater = IncrementalRAGUpdater()
updater.add_dataset(
    "path/to/dataset.jsonl",
    source_name="Kaggle Startups"
)
```

### Add Custom JSON Files
```python
updater.add_dataset(
    "d:/FoundersCompass/data/custom_data.json",
    source_name="Custom Source"
)
```

## 🤖 Automation

### Windows Task Scheduler
1. Open Task Scheduler
2. Create Basic Task
3. Trigger: Daily at 2 AM
4. Action: Start Program
   - Program: `d:/FoundersCompass/.venv/Scripts/python.exe`
   - Arguments: `d:/FoundersCompass/founders_dataset_pipeline/scripts/run_live_rag_update.py`

### Linux Cron
```bash
# Run daily at 2 AM
0 2 * * * cd /path/to/scripts && python run_live_rag_update.py
```

## 📈 Monitoring

### Check Index Size
```python
from update_rag_index import IncrementalRAGUpdater

updater = IncrementalRAGUpdater()
stats = updater.get_stats()
print(f"Total vectors: {stats['total_vectors']}")
```

### View Scraped URLs
```bash
cat d:/FoundersCompass/data/scraped/scraped_urls.json
```

## 🛠️ Troubleshooting

### "No articles scraped"
- Website structure changed → Update CSS selectors
- Anti-scraping measures → Use Selenium or API
- Network issues → Check internet connection

### "Index not updating"
- Check FAISS index path
- Verify articles file exists
- Ensure backend has read permissions

### "Backend not using new data"
- Restart backend after index update
- Check index path in backend config
- Verify FAISS index loaded successfully

## 🎯 Next Steps

1. **Fine-tune scrapers** for actual website structures
2. **Add more sources** (VCCircle, Tracxn, etc.)
3. **Set up automation** (daily updates)
4. **Monitor quality** (check if scraped content is relevant)
5. **Add deduplication** (avoid duplicate articles)

## 📚 Resources

- BeautifulSoup Docs: https://www.crummy.com/software/BeautifulSoup/
- FAISS Docs: https://faiss.ai/
- LangChain Docs: https://python.langchain.com/
