"""
FastAPI REST API for RAG-based chatbot.

Run with:
    uvicorn api:app --reload --port 8000

Test with Postman:
    POST http://localhost:8000/query
    Body: {"question": "What are the key insights about stablecoins?"}
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import logging

from chatbot.rag_engine import RAGEngine
from vector_db.chroma_manager import ChromaManager
from utils.config import validate_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Citi Institute RAG API",
    description="REST API for querying Citi Institute insights using RAG",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG engine (singleton)
rag_engine: Optional[RAGEngine] = None


# Request/Response Models
class QueryRequest(BaseModel):
    question: str = Field(..., description="Question to ask about Citi Institute insights", min_length=1)
    n_results: int = Field(5, description="Number of source documents to retrieve", ge=1, le=10)
    use_history: bool = Field(False, description="Whether to use conversation history")

    class Config:
        json_schema_extra = {
            "example": {
                "question": "What are the key insights about stablecoins?",
                "n_results": 5,
                "use_history": False
            }
        }


class Source(BaseModel):
    title: str
    url: str
    description: str
    relevance_score: float


class QueryResponse(BaseModel):
    answer: str
    sources: List[Source]
    num_sources: int
    model_used: str


class StatsResponse(BaseModel):
    total_documents: int
    collection_name: str
    db_path: str
    sample_tags: Optional[List[str]] = None


class HealthResponse(BaseModel):
    status: str
    message: str


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize RAG engine on startup."""
    global rag_engine
    try:
        logger.info("Validating configuration...")
        validate_config()
        
        logger.info("Initializing RAG engine...")
        rag_engine = RAGEngine()
        
        logger.info("RAG API started successfully!")
    except Exception as e:
        logger.error(f"Failed to initialize RAG engine: {e}")
        raise


# API Endpoints
@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - health check."""
    return {
        "status": "healthy",
        "message": "Citi Institute RAG API is running"
    }


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    if rag_engine is None:
        raise HTTPException(status_code=503, detail="RAG engine not initialized")
    
    return {
        "status": "healthy",
        "message": "RAG engine is ready"
    }


@app.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """
    Query the RAG system with a question.
    
    Returns an AI-generated answer with source citations.
    """
    if rag_engine is None:
        raise HTTPException(status_code=503, detail="RAG engine not initialized")
    
    try:
        logger.info(f"Processing query: {request.question}")
        
        result = rag_engine.query(
            question=request.question,
            use_history=request.use_history,
            n_results=request.n_results
        )
        
        logger.info(f"Query processed successfully. Found {result['num_sources']} sources")
        
        return QueryResponse(
            answer=result['answer'],
            sources=[Source(**source) for source in result['sources']],
            num_sources=result['num_sources'],
            model_used=result['model_used']
        )
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@app.get("/stats", response_model=StatsResponse)
async def get_stats():
    """
    Get statistics about the vector database.
    """
    if rag_engine is None:
        raise HTTPException(status_code=503, detail="RAG engine not initialized")
    
    try:
        stats = rag_engine.get_stats()
        db_stats = stats['database_stats']
        
        return StatsResponse(
            total_documents=db_stats['total_documents'],
            collection_name=db_stats['collection_name'],
            db_path=db_stats['db_path'],
            sample_tags=db_stats.get('sample_tags', [])
        )
        
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting stats: {str(e)}")


@app.post("/clear-history")
async def clear_history():
    """
    Clear the conversation history.
    """
    if rag_engine is None:
        raise HTTPException(status_code=503, detail="RAG engine not initialized")
    
    try:
        rag_engine.clear_history()
        return {"message": "Conversation history cleared successfully"}
        
    except Exception as e:
        logger.error(f"Error clearing history: {e}")
        raise HTTPException(status_code=500, detail=f"Error clearing history: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
