"""Configuration management for the application."""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Model Configuration
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-3.5-turbo")

# Database Configuration
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")
COLLECTION_NAME = "citi_insights"

# Scraper Configuration
BASE_URL = "https://www.citigroup.com/global/insights/citi-institute"
REQUEST_DELAY = 2.5  # Seconds between requests
MAX_RETRIES = 3
TIMEOUT = 30  # Request timeout in seconds

# RAG Configuration
TOP_K_RESULTS = 5  # Number of documents to retrieve
CHUNK_SIZE = 1000  # Characters per chunk
CHUNK_OVERLAP = 200  # Overlap between chunks


def validate_config():
    """Validate that required configuration is present."""
    if not OPENAI_API_KEY:
        raise ValueError(
            "OPENAI_API_KEY not found. Please set it in your .env file. "
            "Copy .env.example to .env and add your API key."
        )
    return True
