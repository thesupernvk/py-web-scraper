"""Watchdog-based folder watcher for email files."""
import os
import shutil
import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from email_processor.email_parser import EmailParser
from vector_db.chroma_manager import ChromaManager


class EmailFileHandler(FileSystemEventHandler):
    """Handler for new email files in watched folder."""

    def __init__(self, inbox_folder: str, processed_folder: str, chroma_manager: ChromaManager):
        """
        Initialize the handler.
        
        Args:
            inbox_folder: Folder to watch for new files
            processed_folder: Folder to move processed files to
            chroma_manager: ChromaDB manager instance
        """
        self.inbox_folder = inbox_folder
        self.processed_folder = processed_folder
        self.chroma_manager = chroma_manager
        self.email_parser = EmailParser()
        
        # Ensure folders exist
        Path(inbox_folder).mkdir(parents=True, exist_ok=True)
        Path(processed_folder).mkdir(parents=True, exist_ok=True)
        
        print(f"📁 Watching folder: {inbox_folder}")
        print(f"📁 Processed files will be moved to: {processed_folder}")

    def on_created(self, event):
        """Process new email files when they are created."""
        if event.is_directory:
            return
        
        filepath = event.src_path
        
        # Check if it's an email file
        if filepath.endswith(('.eml', '.txt', '.html', '.htm')):
            # Wait a bit to ensure file is fully written
            time.sleep(0.5)
            
            print(f"\n📧 New email file detected: {os.path.basename(filepath)}")
            self.process_email(filepath)

    def process_email(self, filepath: str):
        """
        Parse email file and add to vector database.
        
        Args:
            filepath: Path to email file
        """
        try:
            # Parse email
            print(f"   Parsing email...")
            email_data = self.email_parser.parse_email_file(filepath)
            
            if not email_data:
                print(f"   ✗ Failed to parse email")
                return
            
            print(f"   Subject: {email_data['subject']}")
            
            # Check if already exists
            if self.chroma_manager.url_exists(email_data['url']):
                print(f"   ⏭️  Email already in database, skipping")
            else:
                # Convert to insight format
                insight = self.email_parser.email_to_insight(email_data)
                
                # Add to database
                print(f"   Adding to vector database...")
                self.chroma_manager.add_documents([insight])
                print(f"   ✅ Email added to database")
            
            # Move to processed folder
            filename = os.path.basename(filepath)
            dest_path = os.path.join(self.processed_folder, filename)
            
            # Handle duplicate filenames
            if os.path.exists(dest_path):
                base, ext = os.path.splitext(filename)
                counter = 1
                while os.path.exists(dest_path):
                    dest_path = os.path.join(self.processed_folder, f"{base}_{counter}{ext}")
                    counter += 1
            
            shutil.move(filepath, dest_path)
            print(f"   📦 Moved to processed folder")
            
        except Exception as e:
            print(f"   ✗ Error processing email: {e}")
            import traceback
            traceback.print_exc()


class EmailFolderWatcher:
    """Watcher for email folder using watchdog."""

    def __init__(self, inbox_folder: str = "./emails/inbox", processed_folder: str = "./emails/processed"):
        """
        Initialize the watcher.
        
        Args:
            inbox_folder: Folder to watch for new email files
            processed_folder: Folder to move processed files to
        """
        self.inbox_folder = inbox_folder
        self.processed_folder = processed_folder
        self.chroma_manager = ChromaManager()
        self.observer = None

    def start(self):
        """Start watching the folder."""
        print(f"\n{'='*60}")
        print("EMAIL FOLDER WATCHER")
        print(f"{'='*60}\n")
        
        # Create handler
        event_handler = EmailFileHandler(
            self.inbox_folder,
            self.processed_folder,
            self.chroma_manager
        )
        
        # Create and start observer
        self.observer = Observer()
        self.observer.schedule(event_handler, self.inbox_folder, recursive=False)
        self.observer.start()
        
        print(f"\n✅ Watcher started!")
        print(f"📥 Drop email files (.eml, .txt, .html) into: {self.inbox_folder}")
        print(f"⌨️  Press Ctrl+C to stop\n")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print(f"\n\n⏹️  Stopping watcher...")
            self.observer.stop()
        
        self.observer.join()
        print("✅ Watcher stopped")

    def stop(self):
        """Stop watching the folder."""
        if self.observer:
            self.observer.stop()
            self.observer.join()


if __name__ == "__main__":
    # Test the watcher
    watcher = EmailFolderWatcher()
    watcher.start()
