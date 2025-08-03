#!/usr/bin/env python3
"""
Test script to verify LangChain ingestion worked correctly.
Checks that page_content is properly populated.
"""

import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env.local'))

# Configuration
COLLECTION_NAME = 'inspector-standards'
EMBEDDING_MODEL = 'text-embedding-3-small'

def test_langchain_ingestion():
    """Test that the LangChain ingestion worked correctly."""
    print("🔍 Testing LangChain Ingestion Results\n")
    
    # Initialize clients
    embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
    qdrant_client = QdrantClient(
        url=os.environ.get("QDRANT_URL"),
        api_key=os.environ.get("QDRANT_API_KEY"),
    )
    
    # Connect to vectorstore
    vectorstore = QdrantVectorStore(
        client=qdrant_client,
        collection_name=COLLECTION_NAME,
        embedding=embeddings,
    )
    
    # Get collection info
    try:
        collection_info = qdrant_client.get_collection(COLLECTION_NAME)
        print(f"📊 Collection: {COLLECTION_NAME}")
        print(f"   Points: {collection_info.points_count}")
        print(f"   Vectors: {collection_info.config.params.vectors.size} dimensions")
        print()
    except Exception as e:
        print(f"❌ Failed to get collection info: {e}")
        return
    
    # Test retrieval to check page_content
    print("🧪 Testing retrieval with sample query...")
    try:
        # Test a simple query
        query = "home inspection standards"
        docs = vectorstore.similarity_search(query, k=3)
        
        print(f"✅ Retrieved {len(docs)} documents")
        print()
        
        # Check each document
        for i, doc in enumerate(docs, 1):
            print(f"📄 Document {i}:")
            print(f"   Source: {doc.metadata.get('source', 'Unknown')}")
            print(f"   Category: {doc.metadata.get('category', 'Unknown')}")
            print(f"   Content length: {len(doc.page_content)} characters")
            
            # Check if page_content is empty
            if doc.page_content.strip():
                print(f"   ✅ page_content is populated")
                print(f"   Preview: {doc.page_content[:200]}...")
            else:
                print(f"   ❌ page_content is empty!")
            
            print()
        
        # Test with retriever
        print("🔍 Testing with LangChain retriever...")
        retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
        retriever_docs = retriever.get_relevant_documents("building codes")
        
        print(f"✅ Retriever returned {len(retriever_docs)} documents")
        for i, doc in enumerate(retriever_docs, 1):
            print(f"   Document {i}: {len(doc.page_content)} chars")
            if doc.page_content.strip():
                print(f"   ✅ page_content OK")
            else:
                print(f"   ❌ page_content empty!")
        
        print("\n🎉 LangChain ingestion test completed successfully!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

def check_raw_qdrant_data():
    """Check raw Qdrant data to see how it's stored."""
    print("\n🔍 Checking raw Qdrant data structure...")
    
    qdrant_client = QdrantClient(
        url=os.environ.get("QDRANT_URL"),
        api_key=os.environ.get("QDRANT_API_KEY"),
    )
    
    try:
        # Get a few sample points
        result = qdrant_client.scroll(
            collection_name=COLLECTION_NAME,
            limit=3,
            with_payload=True
        )
        
        if result[0]:
            print(f"📋 Found {len(result[0])} sample points")
            for i, point in enumerate(result[0], 1):
                print(f"\nPoint {i}:")
                print(f"   ID: {point.id}")
                print(f"   Payload keys: {list(point.payload.keys())}")
                
                # Check for page_content
                if 'page_content' in point.payload:
                    content = point.payload['page_content']
                    print(f"   ✅ page_content found: {len(content)} chars")
                    print(f"   Preview: {content[:100]}...")
                else:
                    print(f"   ❌ No page_content in payload")
                    print(f"   Available: {list(point.payload.keys())}")
        else:
            print("❌ No points found in collection")
            
    except Exception as e:
        print(f"❌ Failed to check raw data: {e}")

if __name__ == "__main__":
    test_langchain_ingestion()
    check_raw_qdrant_data() 