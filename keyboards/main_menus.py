from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from config import ROLES, MENU_TYPES


def get_main_menu(role: str) -> ReplyKeyboardMarkup:
    """Возвращает главное меню в зависимости от роли пользователя"""
    keyboard = []

    if role == 'admin':
        keyboard.append([KeyboardButton(text="👥 Управление пользователями")])
        keyboard.append([KeyboardButton(text="📊 Статистика")])

    if role == 'chef':
        keyboard.append([KeyboardButton(text="📦 Управление складом")])
        keyboard.append([KeyboardButton(text="🍽️ Объявить обед")])
        keyboard.append([KeyboardButton(text="📋 Предложения от сотрудников")])

    if role in ['chef', 'admin', 'employee']:
        keyboard.append([KeyboardButton(text="📋 Посмотреть меню")])
        keyboard.append([KeyboardButton(text="⚡ Проверить свет/воду")])

    keyboard.append([KeyboardButton(text="⚙️ Настройки профиля")])
    keyboard.append([KeyboardButton(text="❓ Помощь")])

    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_menu_type_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура для выбора типа меню"""
    keyboard = [[KeyboardButton(text=value)] for value in MENU_TYPES.values()]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_warehouse_management_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура для управления складом"""
    keyboard = [
        [KeyboardButton(text="➕ Добавить продукт")],
        [KeyboardButton(text="📋 Посмотреть склад")],
        [KeyboardButton(text="🔙 Назад")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_meal_announcement_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура для объявления приема пищи"""
    keyboard = [
        [KeyboardButton(text="🍳 Завтрак")],
        [KeyboardButton(text="🍲 Обед")],
        [KeyboardButton(text="🍽 Ужин")],
        [KeyboardButton(text="🔙 Назад")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_infrastructure_keyboard() -> InlineKeyboardMarkup:
    """Инлайн-клавиатура для управления инфраструктурой"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="⚡ Свет ВКЛ", callback_data="elec_on"),
            InlineKeyboardButton(text="⚡ Свет ВЫКЛ", callback_data="elec_off")
        ],
        [
            InlineKeyboardButton(text="💧 Вода ВКЛ", callback_data="water_on"),
            InlineKeyboardButton(text="💧 Вода ВЫКЛ", callback_data="water_off")
        ]
    ])