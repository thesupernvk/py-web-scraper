#!/bin/bash

# Setup script for Citi Institute Web Scraper
# This script helps you get started quickly

echo "🚀 Setting up Citi Institute Web Scraper..."
echo ""

# Check Python version
echo "📋 Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✅ Found: $PYTHON_VERSION"
else
    echo "❌ Python 3 not found. Please install Python 3.8 or higher."
    exit 1
fi

# Check if .env exists
echo ""
echo "📋 Checking environment configuration..."
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cp .env.example .env
    echo "✅ Created .env file"
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env and add your OpenAI API key!"
    echo "   Open .env and replace 'your_openai_api_key_here' with your actual key"
    echo ""
    read -p "Press Enter after you've added your API key..."
else
    echo "✅ .env file exists"
fi

# Create virtual environment (optional but recommended)
echo ""
read -p "📦 Create a virtual environment? (recommended) [y/N]: " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
    echo ""
    echo "To activate it, run:"
    echo "  source venv/bin/activate"
    echo ""
    read -p "Activate virtual environment now? [y/N]: " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        source venv/bin/activate
        echo "✅ Virtual environment activated"
    fi
fi

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Final instructions
echo ""
echo "✅ Setup complete!"
echo ""
echo "📚 Next steps:"
echo "  1. Make sure your OpenAI API key is set in .env"
echo "  2. Run the application:"
echo "     streamlit run app.py"
echo ""
echo "  3. In the app:"
echo "     - Go to 'Data Management' tab"
echo "     - Click 'Start Scraping' to scrape insights"
echo "     - Go to 'Chat' tab to ask questions"
echo ""
echo "📖 For more information, see README.md"
echo ""
