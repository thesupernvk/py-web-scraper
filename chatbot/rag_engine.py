"""RAG (Retrieval Augmented Generation) engine for Citi Institute insights."""
from typing import List, Dict, Optional
from openai import OpenAI

from vector_db.chroma_manager import ChromaManager
from utils.config import OPENAI_API_KEY, CHAT_MODEL, TOP_K_RESULTS


class RAGEngine:
    """RAG engine for question answering using ChromaDB and OpenAI."""

    def __init__(self):
        """Initialize RAG engine."""
        self.chroma_manager = ChromaManager()
        self.openai_client = OpenAI(api_key=OPENAI_API_KEY)
        self.chat_model = CHAT_MODEL
        self.conversation_history = []
        
        print(f"RAG Engine initialized with {self.chat_model}")

    def _format_context(self, search_results: Dict) -> str:
        """
        Format search results into context for the LLM.
        
        Args:
            search_results: Results from ChromaDB search
            
        Returns:
            Formatted context string
        """
        context_parts = []
        
        for idx, (doc, metadata) in enumerate(zip(
            search_results['documents'],
            search_results['metadatas']
        ), 1):
            context_parts.append(
                f"--- Source {idx}: {metadata['title']} ---\n"
                f"URL: {metadata['url']}\n"
                f"{doc[:1000]}...\n"  # Limit context length
            )
        
        return "\n\n".join(context_parts)

    def _create_system_prompt(self) -> str:
        """Create system prompt for the chatbot."""
        return """You are a helpful AI assistant specialized in answering questions about Citi Institute insights and reports.

Your role is to:
1. Provide accurate, informative answers based on the provided context
2. Cite specific sources when answering questions
3. Be concise but comprehensive
4. If the context doesn't contain enough information to answer a question, say so honestly
5. Focus on financial markets, economic trends, technology, and business insights

Always maintain a professional, knowledgeable tone."""

    def query(
        self,
        question: str,
        use_history: bool = True,
        n_results: int = TOP_K_RESULTS
    ) -> Dict:
        """
        Process a user question and generate an answer using RAG.
        
        Args:
            question: User's question
            use_history: Whether to use conversation history
            n_results: Number of documents to retrieve
            
        Returns:
            Dictionary with answer, sources, and metadata
        """
        # Retrieve relevant documents
        print(f"Searching for relevant insights...")
        search_results = self.chroma_manager.search(question, n_results=n_results)
        
        if not search_results['documents']:
            return {
                'answer': "I don't have any insights in my database yet. Please scrape some insights first.",
                'sources': [],
                'num_sources': 0
            }
        
        # Format context
        context = self._format_context(search_results)
        
        # Build messages for chat completion
        messages = [
            {"role": "system", "content": self._create_system_prompt()}
        ]
        
        # Add conversation history if requested
        if use_history and self.conversation_history:
            messages.extend(self.conversation_history[-6:])  # Last 3 exchanges
        
        # Add current query with context
        user_message = f"""Context from Citi Institute insights:

{context}

Question: {question}

Please provide a comprehensive answer based on the context above. If you reference specific insights, mention their titles."""
        
        messages.append({"role": "user", "content": user_message})
        
        # Generate response
        print(f"Generating answer using {self.chat_model}...")
        response = self.openai_client.chat.completions.create(
            model=self.chat_model,
            messages=messages,
            temperature=0.7,
            max_tokens=1000
        )
        
        answer = response.choices[0].message.content
        
        # Update conversation history
        if use_history:
            self.conversation_history.append({"role": "user", "content": question})
            self.conversation_history.append({"role": "assistant", "content": answer})
        
        # Format sources
        sources = []
        for metadata, distance in zip(
            search_results['metadatas'],
            search_results['distances']
        ):
            sources.append({
                'title': metadata['title'],
                'url': metadata['url'],
                'description': metadata['description'],
                'relevance_score': 1 - distance  # Convert distance to similarity
            })
        
        return {
            'answer': answer,
            'sources': sources,
            'num_sources': len(sources),
            'model_used': self.chat_model
        }

    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
        print("Conversation history cleared")

    def get_stats(self) -> Dict:
        """Get statistics about the RAG engine."""
        db_stats = self.chroma_manager.get_stats()
        
        return {
            'chat_model': self.chat_model,
            'conversation_length': len(self.conversation_history),
            'database_stats': db_stats
        }


if __name__ == "__main__":
    # Test RAG engine
    from utils.config import validate_config
    
    try:
        validate_config()
        rag = RAGEngine()
        
        # Test query
        test_question = "What are the key insights about stablecoins?"
        print(f"\nTest question: {test_question}")
        
        result = rag.query(test_question)
        
        print(f"\nAnswer: {result['answer']}")
        print(f"\nSources ({result['num_sources']}):")
        for source in result['sources']:
            print(f"  - {source['title']} (relevance: {source['relevance_score']:.2f})")
            print(f"    {source['url']}")
        
    except ValueError as e:
        print(f"Configuration error: {e}")
