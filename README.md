# Citi Institute Insights Chatbot

A Python-based web scraper that extracts insights from the Citi Institute website, stores them in a vector database, and provides an interactive chatbot interface for querying the data using RAG (Retrieval Augmented Generation).

## Features

- 🕷️ **Web Scraping**: Automatically scrapes insights from Citi Institute
- 🗄️ **Vector Database**: Stores insights with semantic embeddings using ChromaDB
- 🤖 **AI Chatbot**: RAG-powered chatbot for intelligent question answering
- 🎨 **Modern UI**: Beautiful Streamlit interface with data management and chat tabs
- 📊 **Analytics**: View statistics about scraped insights and database status

## Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   Scraper   │─────▶│  ChromaDB    │─────▶│ RAG Engine  │
│             │      │  (Vectors)   │      │  (OpenAI)   │
└─────────────┘      └──────────────┘      └─────────────┘
                                                   │
                                                   ▼
                                            ┌─────────────┐
                                            │  Streamlit  │
                                            │     UI      │
                                            └─────────────┘
```

## Prerequisites

- Python 3.8 or higher
- OpenAI API key

## Installation

1. **Clone or navigate to the project directory**:
   ```bash
   cd /Users/navinvijaykumar/Developer/Antigravity/web-scraper
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # or
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```

## Usage

### Running the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Using the Application

#### 1. Data Management Tab

- **Scrape Insights**: 
  - Set the number of insights to scrape (or 0 for all)
  - Click "Start Scraping" to begin
  - Insights are automatically stored in the vector database
  
- **View Statistics**:
  - See total number of insights
  - View conversation history length
  - Check database path and collection info
  
- **Clear Database**:
  - Remove all insights from the database if needed

#### 2. Chat Tab

- **Ask Questions**: Type questions about Citi Institute insights
- **View Sources**: Each answer includes relevant source citations
- **Conversation History**: Enable/disable conversation context
- **Adjust Settings**: Control number of sources to retrieve

### Example Questions

- "What are the key insights about stablecoins?"
- "Tell me about APEC trade connections"
- "What are the main takeaways from private markets?"
- "How is AI impacting financial services?"
- "What are the trends in digital payments?"

## Project Structure

```
web-scraper/
├── app.py                      # Streamlit application
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variable template
├── .gitignore                 # Git ignore file
│
├── scraper/
│   ├── __init__.py
│   └── citi_scraper.py        # Web scraping logic
│
├── vector_db/
│   ├── __init__.py
│   └── chroma_manager.py      # ChromaDB management
│
├── chatbot/
│   ├── __init__.py
│   └── rag_engine.py          # RAG implementation
│
└── utils/
    ├── __init__.py
    └── config.py              # Configuration management
```

## Configuration

Edit `utils/config.py` or set environment variables to customize:

- `EMBEDDING_MODEL`: OpenAI embedding model (default: text-embedding-3-small)
- `CHAT_MODEL`: OpenAI chat model (default: gpt-3.5-turbo)
- `CHROMA_DB_PATH`: Path to ChromaDB storage (default: ./chroma_db)
- `REQUEST_DELAY`: Delay between scraping requests (default: 2.5 seconds)
- `TOP_K_RESULTS`: Number of documents to retrieve for RAG (default: 5)

## Development

### Running Tests

```bash
pytest tests/
```

### Testing Individual Components

**Test Scraper**:
```bash
python scraper/citi_scraper.py
```

**Test Vector Database**:
```bash
python vector_db/chroma_manager.py
```

**Test RAG Engine**:
```bash
python chatbot/rag_engine.py
```

## Troubleshooting

### OpenAI API Key Error
- Ensure your `.env` file contains a valid `OPENAI_API_KEY`
- Check that the `.env` file is in the project root directory

### Scraping Issues
- The website may have rate limiting - the scraper includes delays between requests
- Check your internet connection
- Verify the website structure hasn't changed

### Database Issues
- Delete the `chroma_db/` directory to reset the database
- Ensure you have write permissions in the project directory

## Technologies Used

- **Web Scraping**: BeautifulSoup4, Requests
- **Vector Database**: ChromaDB
- **AI/ML**: OpenAI API (embeddings + chat)
- **UI**: Streamlit
- **Python Libraries**: langchain, python-dotenv, tqdm

## License

This project is for educational and research purposes.

## Disclaimer

This tool is designed to scrape publicly available information from the Citi Institute website. Please ensure you comply with the website's terms of service and robots.txt file. Use responsibly and ethically.
