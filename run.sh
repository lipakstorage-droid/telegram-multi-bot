#!/bin/bash

# Telegram Multi-Purpose Bot - Run Script

echo "🤖 Telegram Multi-Purpose Bot"
echo "=============================="
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo ""
    echo "Please create a .env file with your credentials:"
    echo "  cp .env.example .env"
    echo "  nano .env  # Edit with your values"
    echo ""
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created!"
    echo ""
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install/update requirements
echo "📥 Installing dependencies..."
pip install -q -r requirements.txt
echo "✅ Dependencies installed!"
echo ""

# Create downloads directory
mkdir -p downloads

# Run the bot
echo "🚀 Starting bot..."
echo "=============================="
echo ""
python bot.py
