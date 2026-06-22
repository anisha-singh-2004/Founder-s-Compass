"""
Incremental FAISS Index Updater
Adds new documents to existing FAISS index without rebuilding
"""
import json
from pathlib import Path
from typing import List, Dict
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
import hashlib

class IncrementalRAGUpdater:
    def __init__(
        self,
        index_path: str = "d:/FoundersCompass/founders_chat_prototype/backend/faiss_index_fast",
        chunk_size: int = 500,
        chunk_overlap: int = 50
    ):
        self.index_path = Path(index_path)
        self.embeddings = FastEmbedEmbeddings()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        # Load existing index
        if self.index_path.exists():
            print(f"Loading existing FAISS index from {self.index_path}")
            self.vector_store = FAISS.load_local(
                str(self.index_path),
                self.embeddings,
                allow_dangerous_deserialization=True
            )
            print(f"Loaded index with {self.vector_store.index.ntotal} vectors")
        else:
            print("No existing index found. Will create new one.")
            self.vector_store = None
    
    def add_scraped_articles(self, articles_file: str):
        """Add scraped articles to FAISS index"""
        print(f"\nProcessing articles from {articles_file}")
        
        with open(articles_file, 'r', encoding='utf-8') as f:
            articles = json.load(f)
        
        documents = []
        for article in articles:
            # Create document with metadata
            doc_text = f"Title: {article['title']}\n\n{article['content']}"
            
            # Chunk the document
            chunks = self.text_splitter.split_text(doc_text)
            
            for i, chunk in enumerate(chunks):
                doc = Document(
                    page_content=chunk,
                    metadata={
                        'source': article['source'],
                        'title': article['title'],
                        'url': article['url'],
                        'scraped_at': article['scraped_at'],
                        'chunk_id': f"{article['doc_id']}_chunk_{i}",
                        'doc_type': 'news_article'
                    }
                )
                documents.append(doc)
        
        print(f"Created {len(documents)} chunks from {len(articles)} articles")
        
        # Add to index
        if self.vector_store is None:
            # Create new index
            print("Creating new FAISS index...")
            self.vector_store = FAISS.from_documents(documents, self.embeddings)
        else:
            # Add to existing index
            print("Adding to existing FAISS index...")
            self.vector_store.add_documents(documents)
        
        print(f"Index now has {self.vector_store.index.ntotal} vectors")
        
        # Save updated index
        self.save_index()
    
    def add_dataset(self, dataset_file: str, source_name: str):
        """Add any JSON/JSONL dataset to index"""
        print(f"\nProcessing dataset from {dataset_file}")
        
        documents = []
        file_path = Path(dataset_file)
        
        if file_path.suffix == '.jsonl':
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    data = json.loads(line)
                    doc = self._create_document_from_dict(data, source_name)
                    if doc:
                        documents.append(doc)
        elif file_path.suffix == '.json':
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    for item in data:
                        doc = self._create_document_from_dict(item, source_name)
                        if doc:
                            documents.append(doc)
        
        if documents:
            print(f"Created {len(documents)} documents")
            
            if self.vector_store is None:
                self.vector_store = FAISS.from_documents(documents, self.embeddings)
            else:
                self.vector_store.add_documents(documents)
            
            print(f"Index now has {self.vector_store.index.ntotal} vectors")
            self.save_index()
    
    def _create_document_from_dict(self, data: dict, source_name: str) -> Document:
        """Create Document from dictionary"""
        # Try to extract text content
        text_fields = ['text', 'content', 'description', 'summary', 'body']
        content = None
        
        for field in text_fields:
            if field in data and data[field]:
                content = str(data[field])
                break
        
        if not content:
            # Concatenate all string fields
            content = ' '.join([str(v) for v in data.values() if isinstance(v, str)])
        
        if not content or len(content) < 50:
            return None
        
        # Chunk if too long
        chunks = self.text_splitter.split_text(content)
        
        # Return first chunk (or create multiple docs if needed)
        return Document(
            page_content=chunks[0],
            metadata={
                'source': source_name,
                'doc_type': 'dataset',
                **{k: v for k, v in data.items() if k not in text_fields and isinstance(v, (str, int, float))}
            }
        )
    
    def save_index(self):
        """Save FAISS index to disk"""
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self.vector_store.save_local(str(self.index_path))
        print(f"Saved index to {self.index_path}")
    
    def get_stats(self):
        """Get index statistics"""
        if self.vector_store:
            return {
                'total_vectors': self.vector_store.index.ntotal,
                'index_path': str(self.index_path)
            }
        return {'total_vectors': 0}

if __name__ == "__main__":
    updater = IncrementalRAGUpdater()
    
    # Example: Add scraped articles
    scraped_dir = Path("d:/FoundersCompass/data/scraped")
    if scraped_dir.exists():
        for article_file in scraped_dir.glob("scraped_articles_*.json"):
            updater.add_scraped_articles(str(article_file))
    
    # Print stats
    stats = updater.get_stats()
    print(f"\nFinal Index Stats:")
    print(f"   Total vectors: {stats['total_vectors']}")
    print(f"   Index path: {stats['index_path']}")
