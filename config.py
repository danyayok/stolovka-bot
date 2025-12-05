import os

from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

# Инициализация хранилища
storage = MemoryStorage()

# Состояния для FSM
class UserStates(StatesGroup):
    waiting_for_allergy = State()
    waiting_for_food_suggestion = State()
    waiting_for_menu_type = State()

class ChefStates(StatesGroup):
    waiting_for_product_name = State()
    waiting_for_product_weight = State()
    waiting_for_product_unit = State()
    waiting_for_menu_announcement = State()

class AdminStates(StatesGroup):
    waiting_for_user_id = State()
    waiting_for_new_role = State()

# Роли пользователей
ROLES = {
    'admin': 'Администратор',
    'chef': 'Повар',
    'employee': 'Работник'
}

# Типы меню
MENU_TYPES = {
    'regular': 'Обычное',
    'vegan': 'Веганское',
    'halal': 'Халяльное',
    'diabetic': 'Диабетическое'
}

BOT_TOKEN = os.getenv("BOT_TOKEN")