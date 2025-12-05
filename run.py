import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from config import storage
from database import Database
from middlewares.role_middleware import RoleMiddleware
from routers import common, employee, chef, admin

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация базы данных
db = Database()

# Токен вашего бота (замените на свой)
API_TOKEN = 'YOUR_BOT_TOKEN_HERE'


async def main():
    # Инициализация бота и диспетчера
    bot = Bot(token=API_TOKEN, parse_mode=ParseMode.HTML)
    dp = Dispatcher(storage=storage)

    # Подключаем middleware для ролей
    dp.update.middleware(RoleMiddleware())

    # Подключаем все роутеры
    dp.include_router(common.router)
    dp.include_router(employee.router)
    dp.include_router(chef.router)
    dp.include_router(admin.router)

    # Запускаем бота
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())