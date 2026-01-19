"""Email file parser for extracting content from email files."""
import email
from email import policy
from email.parser import BytesParser
from typing import Dict, Optional
import os
from pathlib import Path


class EmailParser:
    """Parser for email files (.eml, .txt, .html)."""

    def parse_email_file(self, filepath: str) -> Optional[Dict]:
        """
        Parse email file and extract relevant content.
        
        Args:
            filepath: Path to email file
            
        Returns:
            Dictionary with email data:
            {
                'subject': str,
                'from': str,
                'date': str,
                'body': str,
                'url': str (generated from filepath),
                'filename': str
            }
        """
        try:
            file_ext = Path(filepath).suffix.lower()
            
            if file_ext == '.eml':
                return self._parse_eml(filepath)
            elif file_ext in ['.txt', '.html', '.htm']:
                return self._parse_text_file(filepath)
            else:
                print(f"Unsupported file type: {file_ext}")
                return None
                
        except Exception as e:
            print(f"Error parsing email file {filepath}: {e}")
            return None

    def _parse_eml(self, filepath: str) -> Optional[Dict]:
        """Parse .eml email file."""
        with open(filepath, 'rb') as f:
            msg = BytesParser(policy=policy.default).parse(f)
        
        # Extract subject
        subject = msg.get('subject', 'No Subject')
        
        # Extract from
        from_addr = msg.get('from', 'Unknown')
        
        # Extract date
        date = msg.get('date', '')
        
        # Extract body
        body = ''
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                if content_type == 'text/plain':
                    try:
                        body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                        break
                    except:
                        pass
        else:
            try:
                body = msg.get_payload(decode=True).decode('utf-8', errors='ignore')
            except:
                body = str(msg.get_payload())
        
        filename = os.path.basename(filepath)
        
        return {
            'subject': subject,
            'from': from_addr,
            'date': date,
            'body': body,
            'url': f'email://{filename}',
            'filename': filename
        }

    def _parse_text_file(self, filepath: str) -> Optional[Dict]:
        """Parse plain text or HTML file as email content."""
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        filename = os.path.basename(filepath)
        
        # Try to extract subject from first line if it looks like a subject
        lines = content.split('\n')
        subject = filename  # Default to filename
        body = content
        
        if lines and (lines[0].startswith('Subject:') or len(lines[0]) < 100):
            subject = lines[0].replace('Subject:', '').strip()
            body = '\n'.join(lines[1:]).strip()
        
        return {
            'subject': subject,
            'from': 'Manual Upload',
            'date': '',
            'body': body,
            'url': f'email://{filename}',
            'filename': filename
        }

    def email_to_insight(self, email_data: Dict) -> Dict:
        """
        Convert email data to insight format for ChromaDB.
        
        Args:
            email_data: Email data dictionary
            
        Returns:
            Insight dictionary compatible with ChromaDB
        """
        # Combine subject and body for content
        content = f"{email_data['body']}"
        
        # Create description from first 200 chars of body
        description = email_data['body'][:200].strip()
        if len(email_data['body']) > 200:
            description += '...'
        
        insight = {
            'url': email_data['url'],
            'title': email_data['subject'],
            'description': description,
            'content': content,
            'key_takeaways': [],  # Could be extracted with NLP if needed
            'tags': ['Email', 'Manual Upload'],
            'related_stories': []
        }
        
        # Add sender info to tags if available
        if email_data.get('from') and email_data['from'] != 'Manual Upload':
            insight['tags'].append(f"From: {email_data['from']}")
        
        return insight


if __name__ == "__main__":
    # Test the parser
    parser = EmailParser()
    
    # Test with a sample text file
    test_content = """Subject: Test Email About AI in Finance

This is a test email about artificial intelligence in financial services.

Key points:
- AI is transforming banking
- Machine learning improves risk assessment
- Automation reduces costs

This is important for the future of finance.
"""
    
    # Create test file
    test_file = '/tmp/test_email.txt'
    with open(test_file, 'w') as f:
        f.write(test_content)
    
    # Parse it
    email_data = parser.parse_email_file(test_file)
    if email_data:
        print("Parsed email:")
        print(f"  Subject: {email_data['subject']}")
        print(f"  From: {email_data['from']}")
        print(f"  Body length: {len(email_data['body'])} chars")
        
        # Convert to insight
        insight = parser.email_to_insight(email_data)
        print(f"\nConverted to insight:")
        print(f"  Title: {insight['title']}")
        print(f"  Tags: {insight['tags']}")
        print(f"  URL: {insight['url']}")
    
    # Clean up
    os.remove(test_file)
