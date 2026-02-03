# 🚀 Quick Start Guide

## Run in Google Colab (Recommended for Beginners)

### Step 1: Get Your Credentials

#### 1.1 Get Bot Token
1. Open Telegram
2. Search for `@BotFather`
3. Send `/newbot`
4. Choose a name and username for your bot
5. Copy the token (looks like: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`)

#### 1.2 Get API Credentials
1. Go to https://my.telegram.org
2. Login with your phone number
3. Click on "API Development Tools"
4. Fill in the form (any app name/short name)
5. Copy `api_id` (numbers) and `api_hash` (letters and numbers)

#### 1.3 Get Your User ID
1. Open Telegram
2. Search for `@userinfobot`
3. Start the bot
4. Copy your ID (numbers only)

### Step 2: Open Colab Notebook

1. Click on this link: [Open in Colab](https://colab.research.google.com/)
2. Go to File → Upload notebook
3. Upload `Telegram_Bot_Colab.ipynb` from this repo

### Step 3: Add Credentials to Colab

1. Click the 🔑 (Key) icon on the left sidebar
2. Click "Add new secret" button
3. Add these four secrets:

| Name | Value | Example |
|------|-------|---------|
| `BOT_TOKEN` | Your bot token | `1234567890:ABCdef...` |
| `API_ID` | Your API ID | `12345678` |
| `API_HASH` | Your API Hash | `abcdef1234567890...` |
| `OWNER_ID` | Your user ID | `987654321` |

4. Make sure "Notebook access" toggle is ON for each secret

### Step 4: Run the Bot

1. Click "Runtime" → "Run all" (or press Ctrl+F9)
2. Wait for installation (about 1-2 minutes)
3. When you see "✅ Bot is now running!", your bot is ready!

### Step 5: Use Your Bot

1. Open Telegram
2. Search for your bot's username
3. Click "Start" or send `/start`
4. You should see the welcome message!

## 💡 Important Notes

### Colab Tips
- **Keep the tab open** - Closing the tab stops the bot
- **Free tier limits** - Colab sessions last max 12 hours
- **Reconnect** - If disconnected, just run all cells again
- **No payment needed** - Completely free to use!

### First Time Setup
1. When you first start the bot, only YOU (owner) can use it
2. Other users will see "Access Denied" message
3. Grant access to users:
   - Click "Admin" button
   - Click "Access Users"
   - Send the user's ID
   - They can now use the bot!

### Getting User IDs
- Ask user to message `@userinfobot`
- Or check the bot logs when they try to start your bot
- Or use the "Report" feature in admin panel

## 🛠️ Bot Commands

### User Commands
- `/start` - Start the bot and see main menu
- `/cancel` - Cancel current operation
- `/done` - Finish uploading files (for ZIP)
- `/nopassword` - Skip password when zipping/unzipping

### Admin-Only Commands
- All admin features accessible through buttons
- No need to remember commands!

## 📋 Common Operations

### How to ZIP Files
1. Main Menu → Tools → ZIP
2. Upload files (one by one)
3. Send `/done` when finished
4. Set password (or `/nopassword`)
5. Choose "Yes" to upload or "No" to cancel

### How to UNZIP Files
1. Main Menu → Tools → UNZIP
2. Upload the ZIP file
3. Enter password (or `/nopassword`)
4. Choose "Yes" to upload files or "No" to cancel

### How to Download from URL
1. Main Menu → Tools → LEECH
2. Send direct download link
3. Wait for download and upload
4. Receive file in Telegram!

### How to Broadcast Message
1. Main Menu → Admin → Broadcast
2. Type your message
3. Send it
4. Bot sends to all users!

### How to Give User Access
1. Main Menu → Admin → Access Users
2. Enter user ID (numbers only)
3. User receives notification
4. They can now use the bot!

## ❓ Troubleshooting

### Problem: "Invalid credentials" error
**Solution:**
- Double-check all four secrets are correct
- Make sure no extra spaces in values
- Verify BOT_TOKEN is active (test with @BotFather)

### Problem: Bot not responding
**Solution:**
- Check if Colab cell is still running
- Look for any red error messages
- Try running all cells again
- Verify bot token with @BotFather

### Problem: "Access Denied" for other users
**Solution:**
- This is normal! Only owner has access by default
- Grant access: Admin → Access Users → Send their ID

### Problem: File upload failed
**Solution:**
- Check file size (max 4GB)
- Check internet connection
- Try smaller files first
- Colab might need reconnection

### Problem: Colab disconnected
**Solution:**
- Just run all cells again
- Bot will restart automatically
- Previous operations are lost (that's normal)

## 🎯 Tips for Best Experience

1. **Test First**: Try with small files before large ones
2. **Direct Links Only**: For LEECH, use direct download links
3. **Password Tips**: Use strong passwords, note them down
4. **Admin Access**: Be careful who you give access to
5. **Monitor Usage**: Check reports regularly

## 🆘 Need Help?

If you're still stuck:
1. Read the full README.md
2. Check error messages carefully
3. Try with a new bot token
4. Open an issue on GitHub

## 📱 Next Steps

Once your bot is running:
1. Test all features
2. Invite friends (with permission)
3. Customize welcome message in `config.py`
4. Explore admin features
5. Share your experience!

---

**That's it! Your bot should now be up and running! 🎉**

If everything works, consider:
- ⭐ Starring this repository
- 📣 Sharing with friends
- 💡 Suggesting improvements
