from aiogram import BaseMiddleware
from aiogram.types import Message
from typing import Callable, Dict, Any, Awaitable
from database import Database

db = Database()


class RoleMiddleware(BaseMiddleware):
    async def __call__(
            self,
            handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
            event: Message,
            data: Dict[str, Any]
    ) -> Any:
        # Добавляем информацию о пользователе в данные
        user_id = event.from_user.id
        user = db.get_user(user_id)

        if user:
            data['user_role'] = user[1]
            data['user_menu_type'] = user[2]
            data['user_allergies'] = user[3]
        else:
            # Если пользователя нет в БД, добавляем его как работника
            db.add_user(user_id)
            data['user_role'] = 'employee'
            data['user_menu_type'] = 'regular'
            data['user_allergies'] = ''

        return await handler(event, data)