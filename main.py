#!/usr/bin/env python3
"""
Standalone script to scrape Citi Institute insights and store in ChromaDB.
No UI dependencies - just scraping and storage.

Usage:
    python3 main.py --limit 10        # Scrape 10 insights
    python3 main.py                   # Scrape all insights
    python3 main.py --clear           # Clear database first
"""

import argparse
import sys
from scraper.citi_scraper import CitiInsightScraper
from vector_db.chroma_manager import ChromaManager
from utils.config import validate_config


def main():
    """Main function to scrape and store insights."""
    parser = argparse.ArgumentParser(description='Scrape Citi Institute insights and store in vector DB')
    parser.add_argument('--limit', type=int, default=None, help='Limit number of insights to scrape (default: all)')
    parser.add_argument('--clear', action='store_true', help='Clear database before scraping')
    args = parser.parse_args()
    
    try:
        # Validate configuration
        print("🔧 Validating configuration...")
        validate_config()
        print("✅ Configuration valid\n")
        
        # Initialize ChromaDB
        print("📦 Initializing ChromaDB...")
        chroma_manager = ChromaManager()
        
        # Clear database if requested
        if args.clear:
            print("🗑️  Clearing existing database...")
            chroma_manager.clear_collection()
            print("✅ Database cleared\n")
        
        # Get existing URLs for deduplication
        existing_urls = chroma_manager.get_existing_urls()
        if existing_urls:
            print(f"📊 Database currently has {len(existing_urls)} insights\n")
        
        # Initialize scraper
        print("🕷️  Initializing scraper...")
        scraper = CitiInsightScraper()
        
        # Scrape insights with deduplication
        print(f"\n{'='*60}")
        print("SCRAPING CITI INSTITUTE INSIGHTS")
        print(f"{'='*60}\n")
        
        insights = scraper.scrape_all(limit=args.limit, existing_urls=existing_urls)
        
        if not insights:
            print("\n❌ No insights were scraped. Exiting.")
            sys.exit(1)
        
        print(f"\n{'='*60}")
        print("STORING IN VECTOR DATABASE")
        print(f"{'='*60}\n")
        
        # Store in ChromaDB
        chroma_manager.add_documents(insights)
        
        # Display statistics
        print(f"\n{'='*60}")
        print("SUMMARY")
        print(f"{'='*60}\n")
        
        stats = chroma_manager.get_stats()
        print(f"✅ Total insights in database: {stats['total_documents']}")
        print(f"📁 Database location: {stats['db_path']}")
        print(f"📊 Collection name: {stats['collection_name']}")
        
        if 'sample_tags' in stats and stats['sample_tags']:
            print(f"\n📌 Sample tags found:")
            for tag in stats['sample_tags'][:10]:
                print(f"   - {tag}")
        
        print(f"\n{'='*60}")
        print("✨ SCRAPING COMPLETE!")
        print(f"{'='*60}\n")
        
        print("Next steps:")
        print("  1. The insights are now stored in ChromaDB")
        print("  2. You can build chat capabilities later")
        print("  3. Run this script again to add more insights")
        print("  4. Use --clear flag to start fresh\n")
        
    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        print("\nPlease ensure:")
        print("  1. You have a .env file in the project root")
        print("  2. Your OPENAI_API_KEY is set in the .env file")
        print("  3. Copy .env.example to .env if you haven't already\n")
        sys.exit(1)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
