"""
Generate test dataset for model evaluation
Creates Q&A pairs from your RAG documents
"""
import json
import random
from pathlib import Path
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import FAISS

def generate_test_dataset(num_samples: int = 20, output_file: str = "test_dataset_for_metrics.jsonl"):
    """Generate test dataset from RAG documents"""
    
    print("="*60)
    print("📝 Generating Test Dataset for Metrics")
    print("="*60)
    
    # Load FAISS index
    print("\n📂 Loading FAISS index...")
    index_path = "d:/FoundersCompass/founders_chat_prototype/backend/faiss_index_fast"
    embeddings = FastEmbedEmbeddings()
    vector_store = FAISS.load_local(
        index_path,
        embeddings,
        allow_dangerous_deserialization=True
    )
    
    print(f"✅ Loaded index with {vector_store.index.ntotal} vectors")
    
    # Sample questions (legal/startup domain)
    sample_questions = [
        "What are the tax benefits for startups in India?",
        "What is Section 80-IAC of the Income Tax Act?",
        "What are the requirements for registering a private limited company?",
        "What are the liabilities of directors under Companies Act 2013?",
        "What is the process for startup registration in India?",
        "What are MSME benefits for small businesses?",
        "What is the difference between LLP and Private Limited Company?",
        "What are the annual compliance requirements for startups?",
        "What is the role of the Registrar of Companies?",
        "What are the funding options available for Indian startups?",
        "What is the Companies Act 2013?",
        "What are the key provisions of the Startup India initiative?",
        "What are the tax implications for angel investors?",
        "What is the process for closing a company in India?",
        "What are the penalties for non-compliance under Companies Act?",
        "What is the role of independent directors?",
        "What are the requirements for board meetings?",
        "What is the process for issuing shares?",
        "What are the disclosure requirements for startups?",
        "What is the concept of piercing the corporate veil?"
    ]
    
    # Generate test data
    test_data = []
    questions_used = random.sample(sample_questions, min(num_samples, len(sample_questions)))
    
    print(f"\n🔍 Generating {len(questions_used)} test cases...")
    
    for i, question in enumerate(questions_used, 1):
        # Get relevant documents from RAG
        docs = vector_store.similarity_search(question, k=2)
        
        if docs:
            # Use first doc as reference answer
            reference_answer = docs[0].page_content[:500]  # Truncate for manageability
            
            test_data.append({
                "question": question,
                "answer": reference_answer,  # Gold standard from RAG
                "generated": "",  # Will be filled by model
                "metadata": {
                    "source": docs[0].metadata.get('source', 'Unknown'),
                    "doc_type": docs[0].metadata.get('doc_type', 'legal')
                }
            })
            
            print(f"  {i}. {question[:60]}...")
    
    # Save to JSONL
    output_path = Path("d:/FoundersCompass/founders_chat_prototype/evaluation") / output_file
    with open(output_path, 'w', encoding='utf-8') as f:
        for item in test_data:
            f.write(json.dumps(item, ensure_ascii=False) + '\n')
    
    print(f"\n💾 Saved {len(test_data)} test cases to: {output_path}")
    print("\n✅ Test dataset ready for evaluation!")
    
    return str(output_path)

if __name__ == "__main__":
    generate_test_dataset(num_samples=20)
