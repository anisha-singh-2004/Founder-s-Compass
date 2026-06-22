import os
import json

# Define paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")
CLEANED_DIR = os.path.join(DATA_DIR, "cleaned")
FINAL_DIR = os.path.join(DATA_DIR, "final")

def chunk_pdf_text():
    print("Chunking PDF text...")
    pdf_path = os.path.join(CLEANED_DIR, "rag_documents.txt")
    
    if not os.path.exists(pdf_path):
        print("Cleaned PDF text not found.")
        return

    with open(pdf_path, "r", encoding="utf-8") as f:
        text = f.read()
    
    # Split by document markers
    documents = text.split("--- START OF ")
    
    all_chunks = []
    
    for doc in documents:
        if not doc.strip():
            continue
            
        try:
            filename_end = doc.find(" ---")
            if filename_end == -1:
                continue
                
            source_file = doc[:filename_end]
            content_start = doc.find("\n") + 1
            content_end = doc.find("--- END OF")
            
            if content_end == -1:
                content = doc[content_start:]
            else:
                content = doc[content_start:content_end]
            
            # Simple chunking
            chunk_size = 1000
            overlap = 100
            
            for i in range(0, len(content), chunk_size - overlap):
                chunk_text = content[i:i + chunk_size].strip()
                if len(chunk_text) > 50:
                    all_chunks.append({
                        "text": chunk_text,
                        "source": source_file
                    })
        except Exception as e:
            print(f"Error processing document chunk: {e}")
    
    output_path = os.path.join(FINAL_DIR, "pdf_chunks.jsonl")
    with open(output_path, "w", encoding="utf-8") as f:
        for entry in all_chunks:
            f.write(json.dumps(entry) + "\n")
            
    print(f"Saved {len(all_chunks)} chunks from {len(documents)-1} documents to {output_path}")

def main():
    os.makedirs(FINAL_DIR, exist_ok=True)
    chunk_pdf_text()

if __name__ == "__main__":
    main()
