from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

def main_keyboard():
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Добавить товар', callback_data='add'), InlineKeyboardButton(text='Запрос на проверку', callback_data='check')]])
    return kb

def cancel_keyb():
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Отмена', callback_data='cancel')]])
    return kb