#!/usr/bin/env python3
"""
LangChain Proper Ingestion Script
Fixes the page_content empty issue by using LangChain Document structure.
"""

import os
import sys
from pathlib import Path
from typing import List, Dict, Any
from dotenv import load_dotenv

# LangChain imports
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_core.documents import Document

# PDF processing
import pymupdf4llm

# Qdrant client for cleanup
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env.local'))

# Configuration
COLLECTION_NAME = 'inspector-standards'
EMBEDDING_MODEL = 'text-embedding-3-small'
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Document mapping
DOCUMENT_MAP = {
    "InterNACHI": {
        "path": "../../docs/data/SOP/InterNACHI SOP.pdf",
        "source": "InterNACHI Standards of Practice",
        "category": "Standards",
        "description": "International Association of Certified Home Inspectors Standards of Practice"
    },
    "NCHILB": {
        "path": "../../docs/data/SOP/NCHILB NORTH CAROLINA HOME INSPECTOR LICENSURE BOARD.pdf", 
        "source": "NC Home Inspector Licensure Board",
        "category": "Regulations",
        "description": "North Carolina Home Inspector Licensure Board Standards"
    },
    "NC_Codes": {
        "path": "../../docs/data/North Carolina Building & Inspection Codes/2024_nc_collection.pdf",
        "source": "NC Building Codes 2024",
        "category": "Building Codes",
        "description": "North Carolina Building and Inspection Codes 2024"
    }
}

# Initialize clients
embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
qdrant_client = QdrantClient(
    url=os.environ.get("QDRANT_URL"),
    api_key=os.environ.get("QDRANT_API_KEY"),
)

# Initialize text splitter - CONSISTENT for all documents
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    length_function=len,
    is_separator_regex=False,
    separators=["\n\n", "\n", ". ", ".", " ", ""]
)

def initialize_collection():
    """Initialize or recreate the Qdrant collection."""
    try:
        # Try to delete existing collection
        qdrant_client.delete_collection(COLLECTION_NAME)
        print(f"🗑️  Deleted existing collection: {COLLECTION_NAME}")
    except Exception:
        print(f"📋 No existing collection to delete")
    
    # Create new collection
    qdrant_client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
    )
    print(f"✅ Created new collection: {COLLECTION_NAME}")

def cleanup_document_chunks(source_name: str) -> int:
    """
    Delete all chunks for a specific document source.
    Returns number of chunks deleted.
    """
    print(f"🧹 Cleaning up existing chunks for: '{source_name}'")
    
    try:
        # Get all points first (without filter since filter API is broken)
        all_points = []
        offset = None
        
        while True:
            result = qdrant_client.scroll(
                collection_name=COLLECTION_NAME,
                limit=1000,
                offset=offset,
                with_payload=True
            )
            
            if not result[0]:
                break
                
            # Filter points by source
            filtered_points = [
                point for point in result[0] 
                if point.payload.get('source') == source_name
            ]
            
            all_points.extend(filtered_points)
            offset = result[1]
            
            if not result[1]:
                break
        
        if all_points:
            point_ids = [point.id for point in all_points]
            qdrant_client.delete(
                collection_name=COLLECTION_NAME,
                points_selector=point_ids
            )
            print(f"  ✅ Deleted {len(point_ids)} chunks for '{source_name}'")
            return len(point_ids)
        else:
            print(f"  ℹ️  No existing chunks found for '{source_name}'")
            return 0
            
    except Exception as e:
        print(f"  ❌ Cleanup failed: {e}")
        return 0

def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF using pymupdf4llm for better formatting."""
    try:
        # Use pymupdf4llm for better text extraction
        text = pymupdf4llm.to_markdown(file_path)
        print(f"  ✅ Extracted {len(text)} characters using pymupdf4llm")
        return text
    except Exception as e:
        print(f"  ❌ PDF extraction failed: {e}")
        raise

def process_document(doc_key: str, doc_info: Dict[str, Any]) -> List[Document]:
    """Process a single document and return LangChain Document objects."""
    print(f"\n📄 Processing: {doc_info['description']}")
    
    # Get file path
    file_path = os.path.join(os.path.dirname(__file__), doc_info['path'])
    file_path = os.path.normpath(file_path)
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    file_size = os.path.getsize(file_path) / (1024 * 1024)
    print(f"   File: {file_path} ({file_size:.1f}MB)")
    
    # Extract text
    print(f"📝 Extracting text from PDF...")
    text = extract_text_from_pdf(file_path)
    print(f"   Extracted: {len(text)} characters")
    
    # Split into chunks
    print(f"✂️  Chunking text (size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})...")
    chunks = text_splitter.split_text(text)
    print(f"   Created: {len(chunks)} chunks")
    
    # Create LangChain Document objects with proper structure
    documents = []
    for i, chunk in enumerate(chunks):
        doc = Document(
            page_content=chunk,  # This is the key - content goes in page_content
            metadata={
                "source": doc_info["source"],
                "document_name": doc_info["source"],
                "category": doc_info["category"],
                "chunk_index": i,
                "total_chunks": len(chunks),
                "file_name": os.path.basename(file_path),
                "extraction_method": "RecursiveCharacterTextSplitter",
                "description": doc_info["description"]
            }
        )
        documents.append(doc)
    
    print(f"   ✅ Created {len(documents)} Document objects")
    return documents

def ingest_documents(doc_keys: List[str] = None):
    """Ingest documents using LangChain-compatible approach."""
    print("🚀 Starting LangChain Proper Document Ingestion\n")
    
    # Initialize collection
    initialize_collection()
    
    # Determine which documents to process
    if doc_keys is None:
        all_documents = list(DOCUMENT_MAP.keys())
    else:
        all_documents = [key for key in doc_keys if key in DOCUMENT_MAP]
    
    if not all_documents:
        print("❌ No documents to ingest")
        return
    
    print(f"\n📊 Total documents to ingest: {len(all_documents)}")
    for doc_key in all_documents:
        print(f"   - {doc_key}: {DOCUMENT_MAP[doc_key]['description']}")
    
    # Process each document
    all_docs = []
    for doc_key in all_documents:
        try:
            doc_info = DOCUMENT_MAP[doc_key]
            documents = process_document(doc_key, doc_info)
            all_docs.extend(documents)
        except Exception as e:
            print(f"❌ Failed to process {doc_key}: {e}")
            continue
    
    if not all_docs:
        print("❌ No documents processed successfully")
        return
    
    # Upload to Qdrant using LangChain VectorStore
    print(f"\n🔄 Uploading {len(all_docs)} documents to Qdrant...")
    try:
        vectorstore = QdrantVectorStore.from_documents(
            documents=all_docs,
            embedding=embeddings,
            client=qdrant_client,
            collection_name=COLLECTION_NAME,
        )
        print(f"✅ Successfully ingested {len(all_docs)} document chunks")
        
        # Verify ingestion
        collection_info = qdrant_client.get_collection(COLLECTION_NAME)
        print(f"📊 Collection now has {collection_info.points_count} points")
        
    except Exception as e:
        print(f"❌ Ingestion failed: {e}")
        raise

def main():
    """Main function to handle command line arguments."""
    if len(sys.argv) > 1:
        doc_key = sys.argv[1]
        if doc_key in DOCUMENT_MAP:
            print(f"📄 Ingesting single document: {doc_key}")
            ingest_documents([doc_key])
        else:
            print(f"❌ Unknown document: {doc_key}")
            print(f"Available documents: {list(DOCUMENT_MAP.keys())}")
    else:
        print("📚 Ingesting all documents")
        ingest_documents()

if __name__ == "__main__":
    main() 