import os
import zipfile
import time
import aiohttp
import asyncio
from pathlib import Path
from pyrogram.types import Message

def get_readable_file_size(size_in_bytes):
    """Convert bytes to human readable format"""
    if size_in_bytes is None:
        return "0B"
    
    SIZE_UNITS = ['B', 'KB', 'MB', 'GB', 'TB']
    index = 0
    size = float(size_in_bytes)
    
    while size >= 1024.0 and index < len(SIZE_UNITS) - 1:
        index += 1
        size /= 1024.0
    
    return f"{size:.2f} {SIZE_UNITS[index]}"

def get_readable_time(seconds):
    """Convert seconds to human readable time"""
    result = ""
    (days, remainder) = divmod(seconds, 86400)
    days = int(days)
    if days != 0:
        result += f"{days}d "
    (hours, remainder) = divmod(remainder, 3600)
    hours = int(hours)
    if hours != 0:
        result += f"{hours}h "
    (minutes, seconds) = divmod(remainder, 60)
    minutes = int(minutes)
    seconds = int(seconds)
    if minutes != 0:
        result += f"{minutes}m "
    if seconds != 0:
        result += f"{seconds}s"
    return result

def progress_bar(current, total, width=30):
    """Create a progress bar"""
    percentage = current * 100 / total
    filled = int(width * current // total)
    bar = '█' * filled + '░' * (width - filled)
    return f"[{bar}] {percentage:.1f}%"

async def progress_callback(current, total, message: Message, text="", start_time=None):
    """Progress callback for pyrogram"""
    try:
        if start_time is None:
            start_time = time.time()
        
        elapsed_time = time.time() - start_time
        percentage = current * 100 / total
        speed = current / elapsed_time if elapsed_time > 0 else 0
        eta = (total - current) / speed if speed > 0 else 0
        
        progress_text = f"""
{text}

{progress_bar(current, total)}

📊 **Progress:** {get_readable_file_size(current)} / {get_readable_file_size(total)}
⚡ **Speed:** {get_readable_file_size(speed)}/s
⏱️ **ETA:** {get_readable_time(eta)}
"""
        
        # Update every 3 seconds or at completion
        if percentage % 5 < 1 or current == total:
            await message.edit_text(progress_text)
    except Exception as e:
        print(f"Progress error: {e}")

async def zip_files(file_paths, output_path, password=None, progress_message=None):
    """ZIP multiple files with optional password"""
    try:
        start_time = time.time()
        total_size = sum(os.path.getsize(f) for f in file_paths)
        processed_size = 0
        
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            if password:
                zipf.setpassword(password.encode())
            
            for file_path in file_paths:
                file_name = os.path.basename(file_path)
                file_size = os.path.getsize(file_path)
                
                # Add file to zip
                zipf.write(file_path, arcname=file_name)
                processed_size += file_size
                
                # Update progress
                if progress_message:
                    percentage = (processed_size / total_size) * 100
                    await progress_message.edit_text(
                        f"**📦 Creating ZIP...**\n\n"
                        f"{progress_bar(processed_size, total_size)}\n\n"
                        f"📁 File: {file_name}\n"
                        f"📊 Progress: {get_readable_file_size(processed_size)} / {get_readable_file_size(total_size)}\n"
                        f"⏱️ Time: {get_readable_time(time.time() - start_time)}"
                    )
        
        return True, output_path
    except Exception as e:
        return False, str(e)

async def unzip_file(zip_path, extract_path, password=None, progress_message=None):
    """Extract ZIP file with optional password"""
    try:
        start_time = time.time()
        extracted_files = []
        
        with zipfile.ZipFile(zip_path, 'r') as zipf:
            file_list = zipf.namelist()
            total_files = len(file_list)
            
            if password:
                zipf.setpassword(password.encode())
            
            for index, file_name in enumerate(file_list, 1):
                zipf.extract(file_name, extract_path)
                extracted_files.append(os.path.join(extract_path, file_name))
                
                # Update progress
                if progress_message:
                    percentage = (index / total_files) * 100
                    await progress_message.edit_text(
                        f"**📂 Extracting ZIP...**\n\n"
                        f"{progress_bar(index, total_files)}\n\n"
                        f"📁 File: {file_name}\n"
                        f"📊 Progress: {index}/{total_files} files\n"
                        f"⏱️ Time: {get_readable_time(time.time() - start_time)}"
                    )
        
        return True, extracted_files
    except Exception as e:
        return False, str(e)

async def download_file(url, output_path, progress_message=None):
    """Download file from URL with progress"""
    try:
        start_time = time.time()
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status != 200:
                    return False, f"HTTP Error: {response.status}"
                
                total_size = int(response.headers.get('content-length', 0))
                downloaded = 0
                
                with open(output_path, 'wb') as f:
                    async for chunk in response.content.iter_chunked(1024 * 1024):  # 1MB chunks
                        f.write(chunk)
                        downloaded += len(chunk)
                        
                        # Update progress
                        if progress_message and total_size > 0:
                            elapsed = time.time() - start_time
                            speed = downloaded / elapsed if elapsed > 0 else 0
                            eta = (total_size - downloaded) / speed if speed > 0 else 0
                            
                            if downloaded % (5 * 1024 * 1024) == 0 or downloaded == total_size:  # Update every 5MB
                                await progress_message.edit_text(
                                    f"**🌐 Downloading...**\n\n"
                                    f"{progress_bar(downloaded, total_size)}\n\n"
                                    f"📊 Downloaded: {get_readable_file_size(downloaded)} / {get_readable_file_size(total_size)}\n"
                                    f"⚡ Speed: {get_readable_file_size(speed)}/s\n"
                                    f"⏱️ ETA: {get_readable_time(eta)}"
                                )
        
        return True, output_path
    except Exception as e:
        return False, str(e)

def cleanup_files(file_paths):
    """Delete temporary files"""
    for file_path in file_paths:
        try:
            if os.path.isfile(file_path):
                os.remove(file_path)
            elif os.path.isdir(file_path):
                import shutil
                shutil.rmtree(file_path)
        except Exception as e:
            print(f"Cleanup error for {file_path}: {e}")

def ensure_directory(path):
    """Create directory if it doesn't exist"""
    Path(path).mkdir(parents=True, exist_ok=True)
