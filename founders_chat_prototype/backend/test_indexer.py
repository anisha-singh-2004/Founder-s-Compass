import os
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

def test_index():
    print("Testing FAISS index creation...")
    docs = [Document(page_content="Test content", metadata={"source": "test"})]
    embeddings = FastEmbedEmbeddings()
    vector_store = FAISS.from_documents(docs, embeddings)
    vector_store.save_local("test_index")
    print("Test index created successfully.")

if __name__ == "__main__":
    test_index()
