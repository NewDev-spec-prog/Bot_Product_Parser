from aiogram import Bot, Dispatcher, F
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, CallbackQuery
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import asyncio
import aiohttp
from keyboards import main_keyboard, cancel_keyb
from function.Parser_Product import get_product
from function.Data_Base_Prod import Data_Base
from dotenv import load_dotenv
import os
dp = Dispatcher()
@dp.message(CommandStart())
async def start(message: Message, main_keyboard):
    await message.answer('Приветствую в новом боте!', reply_markup=main_keyboard)

class Main(StatesGroup):
    class Registration(StatesGroup):
        category = State()
        URLs = State()
    class Check(StatesGroup):
        check = State()

@dp.callback_query(F.data.in_(['add', 'check', 'cancel']))
async def but(callback: CallbackQuery, state: FSMContext, main_keyboard):
    await callback.message.delete()
    st = await state.get_state()
    if not st:
        if callback.data == 'check':
            await state.set_state(Main.Check.check)
            await callback.message.answer('Введите категорию', reply_markup=cancel_keyb())
        elif callback.data == 'add':
            await callback.message.answer('Хорошо, введите название категории', reply_markup=cancel_keyb())
            await state.set_state(Main.Registration.category)
    else:
        await state.clear()
        await callback.message.answer('Выберет пункт', reply_markup=main_keyboard)
@dp.message(Main.Check.check)
async def cat(message: Message, state: FSMContext, db, main_keyboard):
    result = await db.check(message.from_user.id, message.text)
    if result == 0:
        await message.answer('Категория не найдена, повторите ввод')
    else:
        await message.answer('Начал поиск, это может занять несколько секунд...')
        res = await db.get_price(message.from_user.id, message.text)
        if res == 0:
            await message.answer('Все ссылки более недействительны')
        else:
            await message.answer(f'{res}')
        await state.clear()
        await message.answer('Выберет пункт', reply_markup=main_keyboard)
@dp.message(Main.Registration.category)
async def url(message: Message, state: FSMContext):
    await state.update_data(category = message.text)
    await message.answer(f'Отлично, категория {message.text} внесена, введите ссылку')
    await state.set_state(Main.Registration.URLs)
@dp.message(Main.Registration.URLs)
async def cycle_start(message: Message, state: FSMContext, db):
    data = await state.get_data()
    result = await db.insert_info(message.from_user.id, data['category'], message.text)
    if result not in (1, 0, -1, -2, -3) and 'https://www.pepper.ru/' in message.text:
        await message.answer('Ссылка внесена, остановиться или еще?', reply_markup=cancel_keyb())
    else:
        if result == -2:
            await message.answer('Ошибка в написании ссылки, повторите ввод', reply_markup=cancel_keyb())
        elif result == 0:
            await message.answer('Указана ссылка не на тот источник, повторите ввод', reply_markup=cancel_keyb())
        elif result == -1:
            await message.answer('Сервер не ответил, повторите ввод', reply_markup=cancel_keyb())
        elif result == 1:
            await message.answer('Запрос был отклонен, повторите ввод', reply_markup=cancel_keyb())
        elif result == -3:
            await message.answer('Ссылка уже внесена, введите другую', reply_markup=cancel_keyb())
async def main():
    load_dotenv('config.env')
    token = os.getenv('token')
    bot = Bot(token=token)
    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        dp['session'] = session
        kb = main_keyboard()
        dp['main_keyboard'] = kb
        db = Data_Base(session)
        dp['db'] = db
        await db.create()
        await dp.start_polling(bot)

try:
    print('Бот запущен')
    asyncio.run(main())
except KeyboardInterrupt:
    print('Бот остановлен')