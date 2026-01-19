"""ChromaDB manager for storing and retrieving Citi Institute insights."""
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings
from openai import OpenAI

from utils.config import (
    CHROMA_DB_PATH,
    COLLECTION_NAME,
    OPENAI_API_KEY,
    EMBEDDING_MODEL
)


class ChromaManager:
    """Manager for ChromaDB operations."""

    def __init__(self):
        """Initialize ChromaDB client and collection."""
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=CHROMA_DB_PATH,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Initialize OpenAI client for embeddings
        self.openai_client = OpenAI(api_key=OPENAI_API_KEY)
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"description": "Citi Institute insights and reports"}
        )
        
        print(f"ChromaDB initialized. Collection: {COLLECTION_NAME}")
        print(f"Current document count: {self.collection.count()}")

    def _generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for text using OpenAI.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        response = self.openai_client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=text
        )
        return response.data[0].embedding

    def add_documents(self, insights: List[Dict]) -> None:
        """
        Add insights to ChromaDB with embeddings.
        
        Args:
            insights: List of insight dictionaries from scraper
        """
        if not insights:
            print("No insights to add")
            return
        
        print(f"Adding {len(insights)} insights to ChromaDB...")
        
        documents = []
        metadatas = []
        ids = []
        embeddings = []
        
        for idx, insight in enumerate(insights):
            # Create document text combining all relevant content
            doc_parts = [
                f"Title: {insight['title']}",
                f"Description: {insight['description']}",
                f"Content: {insight['content']}"
            ]
            
            if insight.get('key_takeaways'):
                doc_parts.append("Key Takeaways: " + " ".join(insight['key_takeaways']))
            
            document = "\n\n".join(doc_parts)
            documents.append(document)
            
            # Create metadata
            metadata = {
                'title': insight['title'],
                'url': insight['url'],
                'description': insight['description'][:500],  # Limit length
                'tags': ', '.join(insight.get('tags', [])[:5]),  # Limit tags
                'num_takeaways': len(insight.get('key_takeaways', []))
            }
            metadatas.append(metadata)
            
            # Create unique ID from URL
            doc_id = f"insight_{idx}_{hash(insight['url'])}"
            ids.append(doc_id)
            
            # Generate embedding
            print(f"Generating embedding for: {insight['title'][:50]}...")
            embedding = self._generate_embedding(document)
            embeddings.append(embedding)
        
        # Add to collection
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids,
            embeddings=embeddings
        )
        
        print(f"✓ Successfully added {len(insights)} insights to ChromaDB")
        print(f"Total documents in collection: {self.collection.count()}")

    def search(self, query: str, n_results: int = 5) -> Dict:
        """
        Search for relevant insights using semantic search.
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            Dictionary with search results
        """
        # Generate embedding for query
        query_embedding = self._generate_embedding(query)
        
        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, self.collection.count())
        )
        
        # Format results
        formatted_results = {
            'documents': results['documents'][0] if results['documents'] else [],
            'metadatas': results['metadatas'][0] if results['metadatas'] else [],
            'distances': results['distances'][0] if results['distances'] else []
        }
        
        return formatted_results

    def get_all_documents(self) -> Dict:
        """
        Retrieve all documents from the collection.
        
        Returns:
            Dictionary with all documents and metadata
        """
        results = self.collection.get()
        return results

    def clear_collection(self) -> None:
        """Clear all documents from the collection."""
        self.client.delete_collection(name=COLLECTION_NAME)
        self.collection = self.client.create_collection(
            name=COLLECTION_NAME,
            metadata={"description": "Citi Institute insights and reports"}
        )
        print("Collection cleared")

    def url_exists(self, url: str) -> bool:
        """
        Check if a URL already exists in the collection.
        
        Args:
            url: URL to check
            
        Returns:
            True if URL exists, False otherwise
        """
        try:
            results = self.collection.get(
                where={"url": url}
            )
            return len(results['ids']) > 0
        except Exception as e:
            print(f"Error checking URL existence: {e}")
            return False

    def get_existing_urls(self) -> set:
        """
        Get all URLs currently in the database.
        
        Returns:
            Set of URLs
        """
        try:
            results = self.collection.get()
            urls = set()
            for metadata in results.get('metadatas', []):
                if metadata and 'url' in metadata:
                    urls.add(metadata['url'])
            return urls
        except Exception as e:
            print(f"Error getting existing URLs: {e}")
            return set()

    def get_stats(self) -> Dict:
        """
        Get statistics about the collection.
        
        Returns:
            Dictionary with collection statistics
        """
        count = self.collection.count()
        
        stats = {
            'total_documents': count,
            'collection_name': COLLECTION_NAME,
            'db_path': CHROMA_DB_PATH
        }
        
        if count > 0:
            # Get sample documents to extract tag information
            sample = self.collection.get(limit=min(10, count))
            all_tags = set()
            
            for metadata in sample['metadatas']:
                if metadata.get('tags'):
                    tags = metadata['tags'].split(', ')
                    all_tags.update(tags)
            
            stats['sample_tags'] = list(all_tags)
        
        return stats


if __name__ == "__main__":
    # Test ChromaDB manager
    from utils.config import validate_config
    
    try:
        validate_config()
        manager = ChromaManager()
        
        # Test with sample data
        sample_insights = [
            {
                'title': 'Test Insight',
                'url': 'https://example.com/test',
                'description': 'This is a test insight',
                'content': 'Test content about financial markets and technology.',
                'key_takeaways': ['Point 1', 'Point 2'],
                'tags': ['Finance', 'Technology']
            }
        ]
        
        # manager.add_documents(sample_insights)
        
        # Test search
        # results = manager.search("financial technology")
        # print(f"\nSearch results: {len(results['documents'])} found")
        
        # Get stats
        stats = manager.get_stats()
        print(f"\nCollection stats: {stats}")
        
    except ValueError as e:
        print(f"Configuration error: {e}")
