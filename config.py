import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Bot Configuration
    BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
    API_ID = int(os.environ.get("API_ID", "0"))
    API_HASH = os.environ.get("API_HASH", "")
    
    # Owner Configuration
    OWNER_ID = int(os.environ.get("OWNER_ID", "0"))
    
    # Download Configuration
    DOWNLOAD_LOCATION = "./downloads"
    MAX_FILE_SIZE = 4 * 1024 * 1024 * 1024  # 4GB in bytes
    
    # Database
    DATABASE_URL = os.environ.get("DATABASE_URL", "users.db")
    
    # Bot Status
    MAINTENANCE_MODE = False
    
    # Messages
    WELCOME_MESSAGE = """
🎉 **Welcome to Multi-Purpose Bot!** 🎉

This bot is your ultimate file management companion on Telegram!

✨ **What I Can Do:**
• 📦 **ZIP Files** - Compress multiple files into one
• 📂 **UNZIP Files** - Extract archived files
• 🌐 **CDN Leech** - Download files from direct URLs
• ⚡ **Fast & Reliable** - Handle files up to 4GB
• 🔒 **Secure** - Password-protected archives supported

📊 **Features:**
• Real-time progress tracking
• Multiple file format support
• Easy-to-use interface

🚀 Ready to get started? Use the buttons below!

⚠️ **Note:** You need access permission to use this bot.
Contact the owner if you don't have access yet.
"""

    ABOUT_MESSAGE = """
📱 **About This Bot**

This is a powerful multi-purpose Telegram bot designed to make your file management tasks easier and more efficient.

🎯 **Purpose:**
Built to help users compress, extract, and download files directly through Telegram without needing any external tools or applications.

⚙️ **Technology:**
• Built with Pyrogram - Fast MTProto API Client
• Supports files up to 4GB
• Real-time progress tracking
• Secure and encrypted transfers

🌟 **Key Features:**
• ZIP compression with password protection
• UNZIP with password support
• CDN file leeching from direct URLs
• Multiple file format support
• Batch file processing

👨‍💻 **Developer:**
Created with ❤️ for making file management seamless on Telegram

🔒 **Privacy:**
Your files are processed securely and deleted after transfer. We don't store any of your data.

📊 **Performance:**
Optimized for speed and reliability with progress tracking for all operations.

⚡ **Updates:**
Regularly maintained and updated with new features and improvements.

💡 **Support:**
If you encounter any issues or have suggestions, contact the bot owner.

🙏 **Thank you for using this bot!**
"""

    HELP_MESSAGE = """
❓ **How to Use This Bot**

**🔹 Tools Menu:**
Access various file operations

**📦 ZIP:**
• Click ZIP button
• Upload files you want to compress
• Optionally set a password
• Get your compressed ZIP file

**📂 UNZIP:**
• Click UNZIP button
• Upload your ZIP file
• Provide password if required
• Receive extracted files

**🌐 LEECH:**
• Click LEECH button
• Send direct download URL
• Bot downloads and uploads to Telegram
• Supports videos, images, documents, etc.

**ℹ️ About:**
Shows information about the bot and its features

**📊 Status:**
Check bot server status and your usage statistics
"""

# Button Texts
class Buttons:
    # Main Menu
    TOOLS = "🛠️ Tools"
    ADMIN = "👨‍💼 Admin"
    ABOUT = "ℹ️ About"
    HELP = "❓ Help"
    STATUS = "📊 Status"
    
    # Tools Menu
    ZIP = "📦 ZIP"
    UNZIP = "📂 UNZIP"
    LEECH = "🌐 LEECH"
    BACK = "🔙 Back"
    
    # Admin Menu
    BROADCAST = "📢 Broadcast"
    ACCESS_USERS = "👥 Access Users"
    MAINTENANCE = "🔧 Maintenance"
    REPORT = "📊 Report"
    
    # Maintenance
    MAINTENANCE_ON = "✅ Turn ON"
    MAINTENANCE_OFF = "❌ Turn OFF"
    
    # Cancel
    CANCEL = "❌ Cancel"
    
# States for conversation
class States:
    IDLE = 0
    WAITING_FILES_ZIP = 1
    WAITING_PASSWORD_ZIP = 2
    WAITING_FILE_UNZIP = 3
    WAITING_PASSWORD_UNZIP = 4
    WAITING_URL_LEECH = 5
    WAITING_BROADCAST = 6
    WAITING_USER_ID = 7
