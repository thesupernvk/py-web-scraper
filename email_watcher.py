#!/usr/bin/env python3
"""
Email folder watcher - monitors for new email files and processes them.

Watches the emails/inbox/ folder for new .eml, .txt, or .html files.
When a new file is detected, it:
1. Parses the email content
2. Converts it to insight format
3. Adds it to the ChromaDB vector database
4. Moves the file to emails/processed/

Usage:
    python3 email_watcher.py
    python3 email_watcher.py --inbox ./custom_inbox --processed ./custom_processed
"""

import argparse
import sys
from email_processor.folder_watcher import EmailFolderWatcher
from utils.config import validate_config


def main():
    """Main function to run the email watcher."""
    parser = argparse.ArgumentParser(description='Watch folder for email files and process them')
    parser.add_argument('--inbox', type=str, default='./emails/inbox',
                        help='Inbox folder to watch (default: ./emails/inbox)')
    parser.add_argument('--processed', type=str, default='./emails/processed',
                        help='Folder for processed files (default: ./emails/processed)')
    args = parser.parse_args()
    
    try:
        # Validate configuration
        print("🔧 Validating configuration...")
        validate_config()
        print("✅ Configuration valid\n")
        
        # Start watcher
        watcher = EmailFolderWatcher(
            inbox_folder=args.inbox,
            processed_folder=args.processed
        )
        watcher.start()
        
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
