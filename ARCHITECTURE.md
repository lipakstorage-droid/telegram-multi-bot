# 🏗️ Bot Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────┐
│                     Telegram User                        │
└─────────────────────────────────────────────────────────┘
                          │
                          │ MTProto API
                          ▼
┌─────────────────────────────────────────────────────────┐
│                   Pyrogram Client                        │
│                  (Multi-Purpose Bot)                     │
└─────────────────────────────────────────────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
        ▼                 ▼                 ▼
   ┌────────┐      ┌──────────┐      ┌──────────┐
   │  User  │      │  Admin   │      │  File    │
   │ Module │      │  Module  │      │ Operations│
   └────────┘      └──────────┘      └──────────┘
        │                 │                 │
        │                 │                 │
        ▼                 ▼                 ▼
   ┌────────────────────────────────────────────┐
   │           SQLite Database                  │
   │  (users.db - Users, Stats, Permissions)   │
   └────────────────────────────────────────────┘
```

## Module Structure

### 1. Core Modules

#### bot.py (Main Controller)
- Handles all user interactions
- Manages conversation states
- Coordinates between modules
- Implements all command handlers

#### config.py (Configuration)
- Bot credentials
- Message templates
- Button labels
- System constants

#### database.py (Data Layer)
- User management
- Access control
- Statistics tracking
- Database operations

#### utils.py (Helper Functions)
- File operations (ZIP/UNZIP)
- Progress tracking
- Download management
- File cleanup

#### keyboards.py (UI Components)
- Main menu keyboard
- Tools menu keyboard
- Admin keyboard
- Inline keyboards

## Data Flow

### User Registration Flow
```
User sends /start
      │
      ▼
Check if user exists in DB
      │
      ├─ Yes ─→ Check access status
      │              │
      │              ├─ Has Access ─→ Show Main Menu
      │              │
      │              └─ No Access ─→ Show Access Denied
      │                                    │
      │                                    └─→ Notify Owner
      │
      └─ No ─→ Add to DB (no access)
                    │
                    └─→ Notify Owner
```

### ZIP Operation Flow
```
User clicks ZIP button
      │
      ▼
Bot asks for files
      │
      ▼
User uploads files ←─────┐
      │                  │
      ├─ More files? ────┘
      │
      ▼
User sends /done
      │
      ▼
Bot asks for password
      │
      ├─ Password provided
      │  or /nopassword
      ▼
Create ZIP archive
      │
      ▼
Show progress bar
      │
      ▼
Ask: Upload or Cancel?
      │
      ├─ Upload ─→ Send to user
      │                  │
      │                  └─→ Update stats
      │
      └─ Cancel ─→ Delete files
```

### UNZIP Operation Flow
```
User clicks UNZIP button
      │
      ▼
Bot asks for ZIP file
      │
      ▼
User uploads ZIP
      │
      ▼
Bot asks for password
      │
      ├─ Password provided
      │  or /nopassword
      ▼
Extract ZIP archive
      │
      ▼
Show progress bar
      │
      ▼
Ask: Upload or Cancel?
      │
      ├─ Upload ─→ Send files to user
      │                  │
      │                  └─→ Update stats
      │
      └─ Cancel ─→ Delete files
```

### LEECH Operation Flow
```
User clicks LEECH button
      │
      ▼
Bot asks for URL
      │
      ▼
User sends URL
      │
      ▼
Validate URL
      │
      ├─ Valid ─→ Start download
      │                │
      │                ▼
      │          Show progress bar
      │                │
      │                ▼
      │          Upload to Telegram
      │                │
      │                └─→ Update stats
      │
      └─ Invalid ─→ Show error
```

### Admin Functions Flow

#### Broadcast
```
Owner clicks Broadcast
      │
      ▼
Bot asks for message
      │
      ▼
Owner sends message
      │
      ▼
Get all users from DB
      │
      ▼
Send to each user ←──┐
      │              │
      ├─ More? ──────┘
      │
      ▼
Show summary report
```

#### Grant Access
```
Owner clicks Access Users
      │
      ▼
Bot asks for user ID
      │
      ▼
Owner sends ID
      │
      ▼
Update DB (grant access)
      │
      ├─→ Notify owner (success)
      │
      └─→ Notify user (you have access)
```

## State Management

### User States Dictionary
```python
user_states = {
    user_id: state_value
}

States:
- IDLE = 0 (default)
- WAITING_FILES_ZIP = 1
- WAITING_PASSWORD_ZIP = 2
- WAITING_FILE_UNZIP = 3
- WAITING_PASSWORD_UNZIP = 4
- WAITING_URL_LEECH = 5
- WAITING_BROADCAST = 6
- WAITING_USER_ID = 7
```

### User Data Dictionary
```python
user_data = {
    user_id: {
        'files': [],              # For ZIP
        'zip_file': path,         # For UNZIP
        'zip_output': path,       # ZIP result
        'extracted_files': [],    # UNZIP result
        'extract_path': path      # UNZIP location
    }
}
```

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    first_name TEXT,
    has_access INTEGER DEFAULT 0,
    join_date TEXT,
    last_used TEXT
)
```

### Stats Table
```sql
CREATE TABLE stats (
    user_id INTEGER,
    files_zipped INTEGER DEFAULT 0,
    files_unzipped INTEGER DEFAULT 0,
    files_leeched INTEGER DEFAULT 0,
    total_size INTEGER DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
)
```

## Security Layers

### Layer 1: Access Control
- Check if user exists in database
- Verify access permission
- Allow only authorized users

### Layer 2: Owner Verification
- Admin features restricted to owner
- Maintenance mode control
- User management privileges

### Layer 3: Maintenance Mode
- When enabled, only owner can use bot
- Useful during updates or maintenance
- Can be toggled on/off by owner

### Layer 4: File Cleanup
- Automatic cleanup after operations
- Prevents disk space issues
- Removes temporary files

## Error Handling

### Network Errors
- Retry mechanism for downloads
- Timeout handling
- Connection failure recovery

### File Errors
- Size validation (4GB limit)
- Format validation
- Disk space check

### Database Errors
- Transaction rollback
- Connection pooling
- Error logging

## Performance Optimization

### Progress Tracking
- Update every 3-5 seconds
- Avoid excessive API calls
- Show meaningful information

### File Handling
- Stream large files
- Chunk-based processing
- Memory-efficient operations

### Database Queries
- Use indexes on user_id
- Batch operations where possible
- Connection reuse

## Deployment Considerations

### Google Colab
- Free tier limitations (12 hours)
- Automatic session management
- Easy credential handling via Secrets

### VPS Deployment
- 24/7 availability
- Better performance
- Full control over resources
- Use systemd or PM2 for auto-restart

### Docker Deployment (Optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "bot.py"]
```

## Scalability

### Current Limitations
- Single-threaded operation
- File storage on local disk
- SQLite database

### Future Enhancements
- Cloud storage integration (S3, GDrive)
- PostgreSQL for better concurrency
- Redis for session management
- Load balancing for multiple bot instances

## Monitoring

### Metrics to Track
- Active users count
- Operations per hour
- Error rate
- Disk usage
- Memory usage
- Response time

### Logging
- Operation logs
- Error logs
- User activity logs
- System performance logs

---

This architecture provides a solid foundation for a scalable, maintainable Telegram bot with comprehensive file management capabilities.
