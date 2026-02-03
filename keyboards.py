from pyrogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from config import Buttons

def main_menu_keyboard(is_admin=False):
    """Main menu keyboard"""
    buttons = [
        [KeyboardButton(Buttons.TOOLS)],
        [KeyboardButton(Buttons.ABOUT), KeyboardButton(Buttons.HELP)],
        [KeyboardButton(Buttons.STATUS)]
    ]
    
    if is_admin:
        buttons.append([KeyboardButton(Buttons.ADMIN)])
    
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

def tools_menu_keyboard():
    """Tools menu keyboard"""
    buttons = [
        [KeyboardButton(Buttons.ZIP), KeyboardButton(Buttons.UNZIP)],
        [KeyboardButton(Buttons.LEECH)],
        [KeyboardButton(Buttons.BACK)]
    ]
    
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

def admin_menu_keyboard():
    """Admin menu keyboard"""
    buttons = [
        [KeyboardButton(Buttons.BROADCAST), KeyboardButton(Buttons.ACCESS_USERS)],
        [KeyboardButton(Buttons.MAINTENANCE), KeyboardButton(Buttons.REPORT)],
        [KeyboardButton(Buttons.BACK)]
    ]
    
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

def maintenance_keyboard():
    """Maintenance control keyboard"""
    buttons = [
        [KeyboardButton(Buttons.MAINTENANCE_ON), KeyboardButton(Buttons.MAINTENANCE_OFF)],
        [KeyboardButton(Buttons.BACK)]
    ]
    
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

def cancel_keyboard():
    """Cancel operation keyboard"""
    buttons = [
        [KeyboardButton(Buttons.CANCEL)]
    ]
    
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

def upload_choice_inline_keyboard():
    """Inline keyboard for upload confirmation"""
    buttons = [
        [
            InlineKeyboardButton("✅ Yes, Upload", callback_data="upload_yes"),
            InlineKeyboardButton("❌ No, Cancel", callback_data="upload_no")
        ]
    ]
    
    return InlineKeyboardMarkup(buttons)

def remove_keyboard():
    """Remove keyboard"""
    from pyrogram.types import ReplyKeyboardRemove
    return ReplyKeyboardRemove()
