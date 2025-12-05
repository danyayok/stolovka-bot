from aiogram.filters import Filter
from aiogram import types
from database import Database

db = Database()


class RoleFilter(Filter):
    def __init__(self, role: str):
        self.role = role

    async def __call__(self, message: types.Message) -> bool:
        user_id = message.from_user.id
        user = db.get_user(user_id)
        if user:
            return user[1] == self.role
        return False


class ChefOrAdminFilter(Filter):
    async def __call__(self, message: types.Message) -> bool:
        user_id = message.from_user.id
        user = db.get_user(user_id)
        if user:
            return user[1] in ['chef', 'admin']
        return False