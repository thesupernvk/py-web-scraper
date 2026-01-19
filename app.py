"""Streamlit application for Citi Institute Insights Chatbot."""
import streamlit as st
from datetime import datetime

from scraper.citi_scraper import CitiInsightScraper
from vector_db.chroma_manager import ChromaManager
from chatbot.rag_engine import RAGEngine
from utils.config import validate_config


# Page configuration
st.set_page_config(
    page_title="Citi Institute Insights Chatbot",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #003366;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .source-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stat-box {
        background-color: #e6f3ff;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if 'rag_engine' not in st.session_state:
        try:
            validate_config()
            st.session_state.rag_engine = RAGEngine()
        except ValueError as e:
            st.error(f"Configuration error: {e}")
            st.stop()
    
    if 'scraper_status' not in st.session_state:
        st.session_state.scraper_status = None


def scraper_tab():
    """Data management tab for scraping insights."""
    st.markdown('<div class="main-header">📊 Data Management</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Scrape and manage Citi Institute insights</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Scrape Insights")
        
        limit = st.number_input(
            "Number of insights to scrape (0 = all)",
            min_value=0,
            max_value=100,
            value=10,
            help="Limit the number of insights to scrape. Set to 0 to scrape all available insights."
        )
        
        if st.button("🚀 Start Scraping", type="primary"):
            with st.spinner("Scraping Citi Institute insights..."):
                try:
                    scraper = CitiInsightScraper()
                    insights = scraper.scrape_all(limit=limit if limit > 0 else None)
                    
                    if insights:
                        st.success(f"✅ Successfully scraped {len(insights)} insights!")
                        
                        # Store in vector database
                        with st.spinner("Storing insights in vector database..."):
                            chroma_manager = ChromaManager()
                            chroma_manager.add_documents(insights)
                        
                        st.success("✅ Insights stored in vector database!")
                        st.session_state.scraper_status = f"Last scraped: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                        
                        # Show sample
                        with st.expander("View sample insight"):
                            st.write(f"**Title:** {insights[0]['title']}")
                            st.write(f"**URL:** {insights[0]['url']}")
                            st.write(f"**Description:** {insights[0]['description']}")
                            st.write(f"**Tags:** {', '.join(insights[0]['tags'])}")
                    else:
                        st.error("No insights were scraped. Please check the website or try again.")
                
                except Exception as e:
                    st.error(f"Error during scraping: {str(e)}")
    
    with col2:
        st.subheader("Database Statistics")
        
        try:
            stats = st.session_state.rag_engine.get_stats()
            db_stats = stats['database_stats']
            
            # Display stats in nice boxes
            stat_col1, stat_col2 = st.columns(2)
            
            with stat_col1:
                st.markdown(f"""
                <div class="stat-box">
                    <h2>{db_stats['total_documents']}</h2>
                    <p>Total Insights</p>
                </div>
                """, unsafe_allow_html=True)
            
            with stat_col2:
                st.markdown(f"""
                <div class="stat-box">
                    <h2>{stats['conversation_length']}</h2>
                    <p>Chat Messages</p>
                </div>
                """, unsafe_allow_html=True)
            
            st.write(f"**Database Path:** `{db_stats['db_path']}`")
            st.write(f"**Collection:** `{db_stats['collection_name']}`")
            
            if 'sample_tags' in db_stats and db_stats['sample_tags']:
                st.write("**Sample Tags:**")
                st.write(", ".join(db_stats['sample_tags']))
            
            if st.session_state.scraper_status:
                st.info(st.session_state.scraper_status)
        
        except Exception as e:
            st.error(f"Error loading statistics: {str(e)}")
        
        # Clear database option
        st.divider()
        if st.button("🗑️ Clear Database", help="Remove all insights from the database"):
            if st.checkbox("I understand this will delete all data"):
                try:
                    chroma_manager = ChromaManager()
                    chroma_manager.clear_collection()
                    st.success("Database cleared successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error clearing database: {str(e)}")


def chat_tab():
    """Chat interface tab for querying insights."""
    st.markdown('<div class="main-header">💬 Chat with Insights</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Ask questions about Citi Institute insights</div>', unsafe_allow_html=True)
    
    # Sidebar for chat settings
    with st.sidebar:
        st.subheader("Chat Settings")
        
        use_history = st.checkbox("Use conversation history", value=True)
        n_results = st.slider("Number of sources to retrieve", 1, 10, 5)
        
        if st.button("🔄 Clear Conversation"):
            st.session_state.messages = []
            st.session_state.rag_engine.clear_history()
            st.success("Conversation cleared!")
            st.rerun()
        
        st.divider()
        st.subheader("Example Questions")
        st.markdown("""
        - What are the key insights about stablecoins?
        - Tell me about APEC trade connections
        - What are the main takeaways from private markets?
        - How is AI impacting financial services?
        - What are the trends in digital payments?
        """)
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Display sources if available
            if message["role"] == "assistant" and "sources" in message:
                with st.expander(f"📚 Sources ({len(message['sources'])})"):
                    for idx, source in enumerate(message['sources'], 1):
                        st.markdown(f"""
                        <div class="source-card">
                            <strong>{idx}. {source['title']}</strong><br>
                            <small>Relevance: {source['relevance_score']:.2%}</small><br>
                            <a href="{source['url']}" target="_blank">🔗 View insight</a><br>
                            <em>{source['description'][:150]}...</em>
                        </div>
                        """, unsafe_allow_html=True)
    
    # Chat input
    if prompt := st.chat_input("Ask a question about Citi Institute insights..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    result = st.session_state.rag_engine.query(
                        prompt,
                        use_history=use_history,
                        n_results=n_results
                    )
                    
                    answer = result['answer']
                    sources = result['sources']
                    
                    st.markdown(answer)
                    
                    # Display sources
                    if sources:
                        with st.expander(f"📚 Sources ({len(sources)})"):
                            for idx, source in enumerate(sources, 1):
                                st.markdown(f"""
                                <div class="source-card">
                                    <strong>{idx}. {source['title']}</strong><br>
                                    <small>Relevance: {source['relevance_score']:.2%}</small><br>
                                    <a href="{source['url']}" target="_blank">🔗 View insight</a><br>
                                    <em>{source['description'][:150]}...</em>
                                </div>
                                """, unsafe_allow_html=True)
                    
                    # Add assistant message to history
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })
                
                except Exception as e:
                    error_msg = f"Error generating response: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg
                    })


def main():
    """Main application."""
    initialize_session_state()
    
    # Header
    st.title("💼 Citi Institute Insights Chatbot")
    st.markdown("Explore and chat with Citi Institute insights using AI-powered semantic search")
    
    # Create tabs
    tab1, tab2 = st.tabs(["💬 Chat", "📊 Data Management"])
    
    with tab1:
        chat_tab()
    
    with tab2:
        scraper_tab()


if __name__ == "__main__":
    main()
