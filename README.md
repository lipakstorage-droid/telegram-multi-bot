# 🤖 Telegram Multi-Purpose Bot

A powerful Telegram bot with file management capabilities including ZIP/UNZIP operations, CDN file leeching, and comprehensive admin controls. Supports files up to 4GB using Pyrogram's MTProto client.

## ✨ Features

### 🛠️ Core Features
- **📦 ZIP Files** - Compress multiple files with optional password protection
- **📂 UNZIP Files** - Extract ZIP archives with password support
- **🌐 CDN Leech** - Download files from direct URLs (videos, images, documents)
- **⚡ Large File Support** - Handle files up to 4GB
- **📊 Progress Tracking** - Real-time progress bars for all operations

### 👨‍💼 Admin Features
- **📢 Broadcast** - Send messages to all bot users
- **👥 User Management** - Grant/revoke access to users
- **🔧 Maintenance Mode** - Restrict bot usage during maintenance
- **📊 Reports** - View server stats, user statistics, and operation counts

### 🔒 Security
- Access control system - only authorized users can use the bot
- Password-protected ZIP archives
- Secure file handling with automatic cleanup

## 📋 Requirements

- Python 3.8+
- Telegram Bot Token (from @BotFather)
- Telegram API ID & Hash (from https://my.telegram.org)
- Your Telegram User ID

## 🚀 Quick Start (Google Colab)

**Easiest way to run the bot - no installation needed!**

1. **Open the Colab Notebook:**
   - Click on `Telegram_Bot_Colab.ipynb` in this repository
   - Click "Open in Colab" button

2. **Add Credentials to Colab Secrets:**
   - Click the 🔑 (Key) icon in the left sidebar
   - Add these secrets:
     - `BOT_TOKEN` - Your bot token from @BotFather
     - `API_ID` - Your API ID from my.telegram.org
     - `API_HASH` - Your API Hash from my.telegram.org
     - `OWNER_ID` - Your Telegram user ID

3. **Run All Cells:**
   - Go to Runtime → Run all
   - Wait for installation to complete
   - Bot will start running!

4. **Use Your Bot:**
   - Open Telegram
   - Find your bot
   - Send `/start`

**Note:** Keep the Colab tab open to keep the bot running!

## 💻 Local Installation

### Step 1: Clone Repository
```bash
git clone https://github.com/yourusername/telegram-multi-bot.git
cd telegram-multi-bot
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment
Create a `.env` file:
```env
BOT_TOKEN=your_bot_token_here
API_ID=your_api_id_here
API_HASH=your_api_hash_here
OWNER_ID=your_telegram_user_id_here
```

### Step 4: Run the Bot
```bash
python bot.py
```

## 🔑 Getting Credentials

### Bot Token
1. Open Telegram and search for [@BotFather](https://t.me/BotFather)
2. Send `/newbot` command
3. Follow the instructions to create your bot
4. Copy the token provided

### API ID & Hash
1. Visit [https://my.telegram.org](https://my.telegram.org)
2. Login with your phone number
3. Go to "API Development Tools"
4. Create a new application
5. Copy your `api_id` and `api_hash`

### Owner ID
1. Open Telegram and search for [@userinfobot](https://t.me/userinfobot)
2. Send any message
3. Copy your user ID

## 📱 Bot Usage

### Main Menu
- **🛠️ Tools** - Access ZIP, UNZIP, and LEECH operations
- **ℹ️ About** - Information about the bot
- **❓ Help** - Usage instructions
- **📊 Status** - Your usage statistics
- **👨‍💼 Admin** - Admin panel (owner only)

### ZIP Operation
1. Click **Tools** → **ZIP**
2. Send files you want to compress
3. Send `/done` when finished
4. Optionally set a password
5. Choose to upload or cancel

### UNZIP Operation
1. Click **Tools** → **UNZIP**
2. Send the ZIP file
3. Provide password if needed (or `/nopassword`)
4. Choose to upload extracted files or cancel

### LEECH Operation
1. Click **Tools** → **LEECH**
2. Send direct download URL
3. Bot downloads and uploads to Telegram
4. Supports: Videos, Images, Documents, Archives, etc.

### Admin Functions

#### Broadcast
1. Click **Admin** → **Broadcast**
2. Send the message to broadcast
3. Message will be sent to all users

#### Grant Access
1. Click **Admin** → **Access Users**
2. Send the user ID to grant access
3. User will be notified

#### Maintenance Mode
1. Click **Admin** → **Maintenance**
2. Toggle ON/OFF
3. When ON, only owner can use the bot

#### Reports
1. Click **Admin** → **Report**
2. View server stats and user statistics

## 📁 Project Structure

```
telegram-multi-bot/
├── bot.py                      # Main bot file
├── config.py                   # Configuration and constants
├── database.py                 # Database operations
├── utils.py                    # Helper functions
├── keyboards.py                # Telegram keyboards
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── Telegram_Bot_Colab.ipynb   # Google Colab notebook
└── README.md                  # This file
```

## 🔧 Configuration

Edit `config.py` to customize:
- Welcome message
- About message
- Help message
- Button texts
- File size limits
- Download location

## 📊 Database

The bot uses SQLite for storing:
- User information
- Access permissions
- Usage statistics

Database file: `users.db` (auto-created)

## 🛡️ Security Features

- **Access Control** - Only authorized users can use the bot
- **Owner Verification** - Admin features restricted to owner
- **Automatic Cleanup** - Temporary files deleted after operations
- **Maintenance Mode** - Restrict access during updates

## ⚙️ Advanced Configuration

### Multiple Bot Tokens
The bot supports running multiple instances. Just use different tokens and databases:

```python
# config.py
BOT_TOKEN_1 = "token1"
BOT_TOKEN_2 = "token2"

# Run separate instances
python bot.py  # Uses BOT_TOKEN
```

### Custom Download Location
```python
# config.py
DOWNLOAD_LOCATION = "/path/to/downloads"
```

### Adjust File Size Limit
```python
# config.py
MAX_FILE_SIZE = 2 * 1024 * 1024 * 1024  # 2GB
```

## 🐛 Troubleshooting

### Bot not responding
- Check if credentials are correct
- Verify bot token is active
- Ensure API_ID and API_HASH are correct

### File upload failed
- Check file size (max 4GB)
- Verify internet connection
- Check available disk space

### Database errors
- Delete `users.db` and restart bot
- Check file permissions

### Import errors
- Run `pip install -r requirements.txt` again
- Check Python version (3.8+)

## 📝 Development

### Adding New Features
1. Add handlers in `bot.py`
2. Add configurations in `config.py`
3. Add utility functions in `utils.py`
4. Update keyboards in `keyboards.py`

### Contributing
1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Open pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Support

- **Issues:** Open an issue on GitHub
- **Questions:** Contact @yourusername on Telegram
- **Updates:** Watch this repository for updates

## 🌟 Features Coming Soon

- [ ] Split large files
- [ ] Convert file formats
- [ ] Cloud storage integration
- [ ] Multi-language support
- [ ] Custom themes

## 💡 Tips

1. **Colab Free Tier:** 
   - Colab sessions last 12 hours max
   - Bot will stop when session ends
   - Save session to restart easily

2. **Production Deployment:**
   - Use a VPS for 24/7 uptime
   - Consider using screen/tmux
   - Set up auto-restart on failure

3. **User Management:**
   - Grant access only to trusted users
   - Monitor usage regularly
   - Use maintenance mode for updates

## 🎯 Use Cases

- **Personal File Management** - Compress and organize files
- **Team Collaboration** - Share compressed files easily
- **Media Downloading** - Leech files from CDN links
- **Archive Management** - Extract and manage archives

## 📸 Screenshots

*Add screenshots here showing:*
- Main menu
- ZIP operation in progress
- Admin panel
- Statistics view

## ⭐ Acknowledgments

- Built with [Pyrogram](https://pyrogram.org)
- Inspired by file management needs
- Community feedback and contributions

## 📞 Contact

- **Telegram:** @yourusername
- **Email:** your.email@example.com
- **GitHub:** github.com/yourusername

---

**Made with ❤️ for the Telegram community**

⭐ Star this repo if you find it useful!
