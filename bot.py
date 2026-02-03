import os
import time
import psutil
import asyncio
from pyrogram import Client, filters
from pyrogram.types import Message
from datetime import datetime

from config import Config, Buttons, States
from database import Database
from utils import (
    get_readable_file_size, get_readable_time, progress_callback,
    zip_files, unzip_file, download_file, cleanup_files, ensure_directory
)
from keyboards import (
    main_menu_keyboard, tools_menu_keyboard, admin_menu_keyboard,
    maintenance_keyboard, cancel_keyboard, upload_choice_inline_keyboard
)

# Initialize
app = Client(
    "multi_purpose_bot",
    api_id=Config.API_ID,
    api_hash=Config.API_HASH,
    bot_token=Config.BOT_TOKEN
)

db = Database(Config.DATABASE_URL)
ensure_directory(Config.DOWNLOAD_LOCATION)

# User states dictionary
user_states = {}
user_data = {}

# Helper functions
def is_owner(user_id):
    return user_id == Config.OWNER_ID

def check_maintenance(user_id):
    if Config.MAINTENANCE_MODE and not is_owner(user_id):
        return True
    return False

async def check_access_and_respond(message: Message):
    """Check if user has access"""
    user_id = message.from_user.id
    
    # Owner always has access
    if is_owner(user_id):
        return True
    
    # Check database
    if not db.check_access(user_id):
        await message.reply_text(
            "⚠️ **Access Denied**\n\n"
            "You don't have permission to use this bot.\n\n"
            f"Please contact the bot owner: @{Config.OWNER_ID}\n"
            "Or click here: tg://user?id={Config.OWNER_ID}",
            reply_markup=main_menu_keyboard(False)
        )
        return False
    
    return True

# Start Command
@app.on_message(filters.command("start") & filters.private)
async def start_command(client, message: Message):
    user_id = message.from_user.id
    username = message.from_user.username or "N/A"
    first_name = message.from_user.first_name or "User"
    
    # Add user to database
    is_admin = is_owner(user_id)
    db.add_user(user_id, username, first_name, has_access=1 if is_admin else 0)
    
    # Send welcome message
    await message.reply_text(
        Config.WELCOME_MESSAGE,
        reply_markup=main_menu_keyboard(is_admin)
    )
    
    # Notify owner about new user
    if not is_admin:
        try:
            await client.send_message(
                Config.OWNER_ID,
                f"🆕 **New User Started Bot**\n\n"
                f"👤 Name: {first_name}\n"
                f"🆔 ID: `{user_id}`\n"
                f"📱 Username: @{username}\n"
                f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            )
        except:
            pass

# Main Menu Buttons
@app.on_message(filters.regex(f"^{Buttons.TOOLS}$") & filters.private)
async def tools_menu(client, message: Message):
    if check_maintenance(message.from_user.id):
        await message.reply_text("🔧 Bot is under maintenance. Please try again later.")
        return
    
    if not await check_access_and_respond(message):
        return
    
    await message.reply_text(
        "🛠️ **Tools Menu**\n\n"
        "Select an operation:",
        reply_markup=tools_menu_keyboard()
    )

@app.on_message(filters.regex(f"^{Buttons.ABOUT}$") & filters.private)
async def about_menu(client, message: Message):
    await message.reply_text(Config.ABOUT_MESSAGE)

@app.on_message(filters.regex(f"^{Buttons.HELP}$") & filters.private)
async def help_menu(client, message: Message):
    await message.reply_text(Config.HELP_MESSAGE)

@app.on_message(filters.regex(f"^{Buttons.STATUS}$") & filters.private)
async def status_menu(client, message: Message):
    if not await check_access_and_respond(message):
        return
    
    user_id = message.from_user.id
    stats = db.get_user_stats(user_id)
    
    if stats:
        status_text = f"""
📊 **Your Statistics**

📦 **Files Zipped:** {stats['files_zipped']}
📂 **Files Unzipped:** {stats['files_unzipped']}
🌐 **Files Leeched:** {stats['files_leeched']}
💾 **Total Data Processed:** {get_readable_file_size(stats['total_size'])}

🤖 **Bot Status:** ✅ Online
"""
    else:
        status_text = "📊 **No statistics available yet.**"
    
    await message.reply_text(status_text)

@app.on_message(filters.regex(f"^{Buttons.ADMIN}$") & filters.private)
async def admin_menu(client, message: Message):
    if not is_owner(message.from_user.id):
        await message.reply_text("⚠️ This feature is only available for the bot owner.")
        return
    
    await message.reply_text(
        "👨‍💼 **Admin Panel**\n\n"
        "Select an option:",
        reply_markup=admin_menu_keyboard()
    )

@app.on_message(filters.regex(f"^{Buttons.BACK}$") & filters.private)
async def back_button(client, message: Message):
    user_id = message.from_user.id
    
    # Reset user state
    if user_id in user_states:
        del user_states[user_id]
    if user_id in user_data:
        del user_data[user_id]
    
    await message.reply_text(
        "🏠 **Main Menu**",
        reply_markup=main_menu_keyboard(is_owner(user_id))
    )

# ZIP Operation
@app.on_message(filters.regex(f"^{Buttons.ZIP}$") & filters.private)
async def zip_start(client, message: Message):
    if not await check_access_and_respond(message):
        return
    
    user_id = message.from_user.id
    user_states[user_id] = States.WAITING_FILES_ZIP
    user_data[user_id] = {'files': []}
    
    await message.reply_text(
        "📦 **ZIP Operation**\n\n"
        "Please send me the files you want to compress.\n"
        "Send /done when you're finished uploading files.\n"
        "Send /cancel to cancel this operation.",
        reply_markup=cancel_keyboard()
    )

@app.on_message(filters.document & filters.private)
async def handle_file_upload(client, message: Message):
    user_id = message.from_user.id
    
    if user_id not in user_states:
        return
    
    state = user_states[user_id]
    
    # Handle ZIP operation
    if state == States.WAITING_FILES_ZIP:
        # Download file
        status_msg = await message.reply_text("⬇️ Downloading file...")
        
        file_path = os.path.join(
            Config.DOWNLOAD_LOCATION,
            f"{user_id}_{message.document.file_name}"
        )
        
        start_time = time.time()
        await message.download(
            file_path,
            progress=progress_callback,
            progress_args=(status_msg, "⬇️ **Downloading file...**", start_time)
        )
        
        user_data[user_id]['files'].append(file_path)
        
        await status_msg.edit_text(
            f"✅ File downloaded: {message.document.file_name}\n\n"
            f"📁 Total files: {len(user_data[user_id]['files'])}\n\n"
            "Send more files or /done to finish."
        )
    
    # Handle UNZIP operation
    elif state == States.WAITING_FILE_UNZIP:
        if not message.document.file_name.endswith('.zip'):
            await message.reply_text("⚠️ Please send a ZIP file!")
            return
        
        status_msg = await message.reply_text("⬇️ Downloading ZIP file...")
        
        file_path = os.path.join(
            Config.DOWNLOAD_LOCATION,
            f"{user_id}_{message.document.file_name}"
        )
        
        start_time = time.time()
        await message.download(
            file_path,
            progress=progress_callback,
            progress_args=(status_msg, "⬇️ **Downloading ZIP file...**", start_time)
        )
        
        user_data[user_id]['zip_file'] = file_path
        
        await status_msg.edit_text(
            "✅ ZIP file downloaded!\n\n"
            "🔒 Does this ZIP file have a password?\n"
            "If yes, please send the password.\n"
            "If no, send /nopassword"
        )
        
        user_states[user_id] = States.WAITING_PASSWORD_UNZIP

@app.on_message(filters.command("done") & filters.private)
async def zip_done(client, message: Message):
    user_id = message.from_user.id
    
    if user_id not in user_states or user_states[user_id] != States.WAITING_FILES_ZIP:
        return
    
    if not user_data[user_id]['files']:
        await message.reply_text("⚠️ No files uploaded yet!")
        return
    
    await message.reply_text(
        "🔒 **Password Protection**\n\n"
        "Do you want to set a password for the ZIP file?\n"
        "If yes, send the password.\n"
        "If no, send /nopassword"
    )
    
    user_states[user_id] = States.WAITING_PASSWORD_ZIP

@app.on_message(filters.command("nopassword") & filters.private)
async def no_password(client, message: Message):
    user_id = message.from_user.id
    
    if user_id not in user_states:
        return
    
    state = user_states[user_id]
    
    if state == States.WAITING_PASSWORD_ZIP:
        await process_zip(client, message, None)
    elif state == States.WAITING_PASSWORD_UNZIP:
        await process_unzip(client, message, None)

@app.on_message(filters.text & filters.private)
async def handle_text(client, message: Message):
    user_id = message.from_user.id
    
    if user_id not in user_states:
        return
    
    state = user_states[user_id]
    text = message.text
    
    # Handle password for ZIP
    if state == States.WAITING_PASSWORD_ZIP:
        await process_zip(client, message, text)
    
    # Handle password for UNZIP
    elif state == States.WAITING_PASSWORD_UNZIP:
        await process_unzip(client, message, text)
    
    # Handle URL for LEECH
    elif state == States.WAITING_URL_LEECH:
        await process_leech(client, message, text)
    
    # Handle broadcast message
    elif state == States.WAITING_BROADCAST:
        await process_broadcast(client, message, text)
    
    # Handle user ID for access
    elif state == States.WAITING_USER_ID:
        await process_grant_access(client, message, text)

async def process_zip(client, message: Message, password):
    user_id = message.from_user.id
    files = user_data[user_id]['files']
    
    status_msg = await message.reply_text("📦 Creating ZIP archive...")
    
    output_file = os.path.join(
        Config.DOWNLOAD_LOCATION,
        f"{user_id}_archive_{int(time.time())}.zip"
    )
    
    success, result = await zip_files(files, output_file, password, status_msg)
    
    if not success:
        await status_msg.edit_text(f"❌ Error creating ZIP: {result}")
        cleanup_files(files)
        del user_states[user_id]
        del user_data[user_id]
        return
    
    # Ask if user wants to upload
    file_count = len(files)
    zip_size = get_readable_file_size(os.path.getsize(output_file))
    
    await status_msg.edit_text(
        f"✅ **ZIP Created Successfully!**\n\n"
        f"📁 Files compressed: {file_count}\n"
        f"💾 ZIP size: {zip_size}\n\n"
        f"Do you want to upload the ZIP file?",
        reply_markup=upload_choice_inline_keyboard()
    )
    
    user_data[user_id]['zip_output'] = output_file

@app.on_callback_query()
async def callback_handler(client, callback_query):
    user_id = callback_query.from_user.id
    data = callback_query.data
    
    if data == "upload_yes":
        await callback_query.answer("Uploading...")
        
        if user_id in user_data and 'zip_output' in user_data[user_id]:
            output_file = user_data[user_id]['zip_output']
            files_to_cleanup = user_data[user_id].get('files', [])
            
            status_msg = callback_query.message
            await status_msg.edit_text("⬆️ Uploading ZIP file...")
            
            start_time = time.time()
            await client.send_document(
                user_id,
                output_file,
                caption=f"📦 Your ZIP archive\n💾 Size: {get_readable_file_size(os.path.getsize(output_file))}",
                progress=progress_callback,
                progress_args=(status_msg, "⬆️ **Uploading ZIP file...**", start_time)
            )
            
            # Update stats
            db.update_stats(user_id, 'zip', os.path.getsize(output_file))
            
            await status_msg.edit_text("✅ Upload complete!")
            
            # Cleanup
            cleanup_files(files_to_cleanup + [output_file])
        
        del user_states[user_id]
        del user_data[user_id]
        
        await client.send_message(
            user_id,
            "✅ Operation completed!",
            reply_markup=main_menu_keyboard(is_owner(user_id))
        )
    
    elif data == "upload_no":
        await callback_query.answer("Cancelled")
        
        if user_id in user_data:
            files_to_cleanup = user_data[user_id].get('files', [])
            output_file = user_data[user_id].get('zip_output')
            
            if output_file:
                files_to_cleanup.append(output_file)
            
            cleanup_files(files_to_cleanup)
            
            del user_states[user_id]
            del user_data[user_id]
        
        await callback_query.message.edit_text("❌ Operation cancelled.")
        await client.send_message(
            user_id,
            "Operation cancelled.",
            reply_markup=main_menu_keyboard(is_owner(user_id))
        )

# UNZIP Operation
@app.on_message(filters.regex(f"^{Buttons.UNZIP}$") & filters.private)
async def unzip_start(client, message: Message):
    if not await check_access_and_respond(message):
        return
    
    user_id = message.from_user.id
    user_states[user_id] = States.WAITING_FILE_UNZIP
    user_data[user_id] = {}
    
    await message.reply_text(
        "📂 **UNZIP Operation**\n\n"
        "Please send me the ZIP file you want to extract.\n"
        "Send /cancel to cancel this operation.",
        reply_markup=cancel_keyboard()
    )

async def process_unzip(client, message: Message, password):
    user_id = message.from_user.id
    zip_file = user_data[user_id]['zip_file']
    
    status_msg = await message.reply_text("📂 Extracting ZIP archive...")
    
    extract_path = os.path.join(Config.DOWNLOAD_LOCATION, f"{user_id}_extracted_{int(time.time())}")
    ensure_directory(extract_path)
    
    success, result = await unzip_file(zip_file, extract_path, password, status_msg)
    
    if not success:
        await status_msg.edit_text(f"❌ Error extracting ZIP: {result}")
        cleanup_files([zip_file, extract_path])
        del user_states[user_id]
        del user_data[user_id]
        return
    
    # Ask if user wants to upload extracted files
    file_count = len(result)
    total_size = sum(os.path.getsize(f) for f in result if os.path.isfile(f))
    
    await status_msg.edit_text(
        f"✅ **ZIP Extracted Successfully!**\n\n"
        f"📁 Files extracted: {file_count}\n"
        f"💾 Total size: {get_readable_file_size(total_size)}\n\n"
        f"Do you want to upload the extracted files?",
        reply_markup=upload_choice_inline_keyboard()
    )
    
    user_data[user_id]['extracted_files'] = result
    user_data[user_id]['extract_path'] = extract_path

# LEECH Operation
@app.on_message(filters.regex(f"^{Buttons.LEECH}$") & filters.private)
async def leech_start(client, message: Message):
    if not await check_access_and_respond(message):
        return
    
    user_id = message.from_user.id
    user_states[user_id] = States.WAITING_URL_LEECH
    user_data[user_id] = {}
    
    await message.reply_text(
        "🌐 **CDN Leech**\n\n"
        "Please send me the direct download URL.\n"
        "Supported: Videos, Images, Documents, Archives, etc.\n\n"
        "Send /cancel to cancel this operation.",
        reply_markup=cancel_keyboard()
    )

async def process_leech(client, message: Message, url):
    user_id = message.from_user.id
    
    if not url.startswith('http://') and not url.startswith('https://'):
        await message.reply_text("⚠️ Please send a valid URL starting with http:// or https://")
        return
    
    status_msg = await message.reply_text("🌐 Starting download...")
    
    file_name = url.split('/')[-1].split('?')[0] or f"file_{int(time.time())}"
    output_file = os.path.join(Config.DOWNLOAD_LOCATION, f"{user_id}_{file_name}")
    
    success, result = await download_file(url, output_file, status_msg)
    
    if not success:
        await status_msg.edit_text(f"❌ Download failed: {result}")
        del user_states[user_id]
        del user_data[user_id]
        return
    
    # Upload file
    await status_msg.edit_text("⬆️ Uploading to Telegram...")
    
    file_size = os.path.getsize(output_file)
    
    if file_size > Config.MAX_FILE_SIZE:
        await status_msg.edit_text(
            f"❌ File too large!\n\n"
            f"Size: {get_readable_file_size(file_size)}\n"
            f"Max: {get_readable_file_size(Config.MAX_FILE_SIZE)}"
        )
        cleanup_files([output_file])
        del user_states[user_id]
        del user_data[user_id]
        return
    
    start_time = time.time()
    
    # Determine file type
    if file_name.lower().endswith(('.mp4', '.mkv', '.avi', '.mov')):
        await client.send_video(
            user_id,
            output_file,
            caption=f"🎥 Downloaded from URL\n💾 Size: {get_readable_file_size(file_size)}",
            progress=progress_callback,
            progress_args=(status_msg, "⬆️ **Uploading video...**", start_time)
        )
    elif file_name.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
        await client.send_photo(
            user_id,
            output_file,
            caption=f"🖼️ Downloaded from URL\n💾 Size: {get_readable_file_size(file_size)}",
            progress=progress_callback,
            progress_args=(status_msg, "⬆️ **Uploading image...**", start_time)
        )
    else:
        await client.send_document(
            user_id,
            output_file,
            caption=f"📄 Downloaded from URL\n💾 Size: {get_readable_file_size(file_size)}",
            progress=progress_callback,
            progress_args=(status_msg, "⬆️ **Uploading file...**", start_time)
        )
    
    # Update stats
    db.update_stats(user_id, 'leech', file_size)
    
    await status_msg.edit_text("✅ Upload complete!")
    
    # Cleanup
    cleanup_files([output_file])
    del user_states[user_id]
    del user_data[user_id]
    
    await client.send_message(
        user_id,
        "✅ Leech operation completed!",
        reply_markup=main_menu_keyboard(is_owner(user_id))
    )

# Admin Functions
@app.on_message(filters.regex(f"^{Buttons.BROADCAST}$") & filters.private)
async def broadcast_start(client, message: Message):
    if not is_owner(message.from_user.id):
        return
    
    user_id = message.from_user.id
    user_states[user_id] = States.WAITING_BROADCAST
    
    await message.reply_text(
        "📢 **Broadcast Message**\n\n"
        "Send me the message you want to broadcast to all users.\n"
        "Send /cancel to cancel.",
        reply_markup=cancel_keyboard()
    )

async def process_broadcast(client, message: Message, text):
    user_id = message.from_user.id
    
    status_msg = await message.reply_text("📢 Broadcasting message...")
    
    users = db.get_all_users()
    success_count = 0
    failed_count = 0
    
    for target_user_id in users:
        try:
            await client.send_message(target_user_id, text)
            success_count += 1
            await asyncio.sleep(0.05)  # Rate limiting
        except Exception as e:
            failed_count += 1
            print(f"Broadcast failed for {target_user_id}: {e}")
    
    await status_msg.edit_text(
        f"✅ **Broadcast Complete**\n\n"
        f"✅ Success: {success_count}\n"
        f"❌ Failed: {failed_count}\n"
        f"📊 Total: {len(users)}"
    )
    
    del user_states[user_id]
    
    await client.send_message(
        user_id,
        "Broadcast completed.",
        reply_markup=admin_menu_keyboard()
    )

@app.on_message(filters.regex(f"^{Buttons.ACCESS_USERS}$") & filters.private)
async def access_users(client, message: Message):
    if not is_owner(message.from_user.id):
        return
    
    user_id = message.from_user.id
    user_states[user_id] = States.WAITING_USER_ID
    
    await message.reply_text(
        "👥 **Grant Access**\n\n"
        "Send me the user ID to grant access.\n"
        "Send /cancel to cancel.",
        reply_markup=cancel_keyboard()
    )

async def process_grant_access(client, message: Message, text):
    user_id = message.from_user.id
    
    try:
        target_user_id = int(text.strip())
        db.grant_access(target_user_id)
        
        await message.reply_text(f"✅ Access granted to user: {target_user_id}")
        
        # Notify user
        try:
            await client.send_message(
                target_user_id,
                "🎉 **Access Granted!**\n\n"
                "You now have access to use this bot!\n"
                "Use /start to begin."
            )
        except:
            pass
        
    except ValueError:
        await message.reply_text("⚠️ Invalid user ID. Please send a numeric ID.")
        return
    
    del user_states[user_id]
    
    await client.send_message(
        user_id,
        "Access granted.",
        reply_markup=admin_menu_keyboard()
    )

@app.on_message(filters.regex(f"^{Buttons.MAINTENANCE}$") & filters.private)
async def maintenance_menu(client, message: Message):
    if not is_owner(message.from_user.id):
        return
    
    status = "ON" if Config.MAINTENANCE_MODE else "OFF"
    
    await message.reply_text(
        f"🔧 **Maintenance Mode**\n\n"
        f"Current Status: **{status}**\n\n"
        f"Toggle maintenance mode:",
        reply_markup=maintenance_keyboard()
    )

@app.on_message(filters.regex(f"^{Buttons.MAINTENANCE_ON}$") & filters.private)
async def maintenance_on(client, message: Message):
    if not is_owner(message.from_user.id):
        return
    
    Config.MAINTENANCE_MODE = True
    await message.reply_text(
        "✅ Maintenance mode is now **ON**\n\n"
        "Only you can use the bot now.",
        reply_markup=admin_menu_keyboard()
    )

@app.on_message(filters.regex(f"^{Buttons.MAINTENANCE_OFF}$") & filters.private)
async def maintenance_off(client, message: Message):
    if not is_owner(message.from_user.id):
        return
    
    Config.MAINTENANCE_MODE = False
    await message.reply_text(
        "✅ Maintenance mode is now **OFF**\n\n"
        "All authorized users can use the bot.",
        reply_markup=admin_menu_keyboard()
    )

@app.on_message(filters.regex(f"^{Buttons.REPORT}$") & filters.private)
async def report_menu(client, message: Message):
    if not is_owner(message.from_user.id):
        return
    
    # Server stats
    cpu_percent = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    # Bot stats
    total_users = db.get_total_users()
    total_stats = db.get_total_stats()
    
    report_text = f"""
📊 **Bot Report**

**Server Statistics:**
🖥️ CPU Usage: {cpu_percent}%
💾 RAM: {ram.percent}% ({get_readable_file_size(ram.used)} / {get_readable_file_size(ram.total)})
💿 Disk: {disk.percent}% ({get_readable_file_size(disk.used)} / {get_readable_file_size(disk.total)})

**User Statistics:**
👥 Total Users: {total_users}

**Operation Statistics:**
📦 Total Zipped: {total_stats['total_zipped']}
📂 Total Unzipped: {total_stats['total_unzipped']}
🌐 Total Leeched: {total_stats['total_leeched']}
💾 Total Data: {get_readable_file_size(total_stats['total_size'])}

**Bot Status:**
🤖 Status: ✅ Online
🔧 Maintenance: {'ON' if Config.MAINTENANCE_MODE else 'OFF'}
"""
    
    await message.reply_text(report_text)

# Cancel Command
@app.on_message(filters.command("cancel") & filters.private)
async def cancel_operation(client, message: Message):
    user_id = message.from_user.id
    
    if user_id in user_states:
        # Cleanup files
        if user_id in user_data:
            files_to_cleanup = []
            
            if 'files' in user_data[user_id]:
                files_to_cleanup.extend(user_data[user_id]['files'])
            if 'zip_file' in user_data[user_id]:
                files_to_cleanup.append(user_data[user_id]['zip_file'])
            if 'zip_output' in user_data[user_id]:
                files_to_cleanup.append(user_data[user_id]['zip_output'])
            if 'extract_path' in user_data[user_id]:
                files_to_cleanup.append(user_data[user_id]['extract_path'])
            
            cleanup_files(files_to_cleanup)
            del user_data[user_id]
        
        del user_states[user_id]
        
        await message.reply_text(
            "❌ Operation cancelled.",
            reply_markup=main_menu_keyboard(is_owner(user_id))
        )
    else:
        await message.reply_text("No active operation to cancel.")

# Run bot
if __name__ == "__main__":
    print("🤖 Bot is starting...")
    print(f"✅ Bot Token: {Config.BOT_TOKEN[:10]}...")
    print(f"✅ Owner ID: {Config.OWNER_ID}")
    app.run()

