from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from database import Database
from config import UserStates
from keyboards.main_menus import get_menu_type_keyboard, get_main_menu
from filters.role_filter import RoleFilter

router = Router()
db = Database()


# Только для работников
@router.message(Command("suggest"))
async def worker_suggest_food(message: types.Message, state: FSMContext):
    """Начинает процесс предложения блюда"""
    await message.answer("🍴 Напишите ваше предложение по блюду:")
    await state.set_state(UserStates.waiting_for_food_suggestion)


@router.message(UserStates.waiting_for_food_suggestion, F.text)
async def process_food_suggestion(message: types.Message, state: FSMContext):
    """Обрабатывает предложение блюда"""
    user_id = message.from_user.id
    suggestion = message.text

    db.add_food_suggestion(user_id, suggestion)
    await message.answer("✅ Ваше предложение сохранено! Повар его рассмотрит.")
    await state.clear()


@router.message(Command("allergy"))
@router.message(F.text == "⚙️ Настройки профиля")
async def set_allergy(message: types.Message, state: FSMContext, user_role: str):
    """Начинает процесс указания аллергий"""
    await message.answer("⚠️ Укажите ваши аллергии или ограничения в питании (через запятую):")
    await state.set_state(UserStates.waiting_for_allergy)


@router.message(UserStates.waiting_for_allergy, F.text)
async def process_allergy(message: types.Message, state: FSMContext, user_role: str):
    """Обрабатывает указание аллергий"""
    user_id = message.from_user.id
    allergies = message.text

    db.update_user_allergies(user_id, allergies)
    await message.answer(f"✅ Ваши аллергии сохранены: {allergies}")
    await state.clear()


@router.message(Command("set_menu"))
async def set_menu_type(message: types.Message, state: FSMContext, user_role: str):
    """Позволяет выбрать тип меню"""
    await message.answer("Выберите тип меню:", reply_markup=get_menu_type_keyboard())
    await state.set_state(UserStates.waiting_for_menu_type)


@router.message(UserStates.waiting_for_menu_type, F.text)
async def process_menu_type(message: types.Message, state: FSMContext, user_role: str):
    """Обрабатывает выбор типа меню"""
    user_id = message.from_user.id
    menu_text = message.text

    # Находим ключ по значению
    menu_type = 'regular'
    menu_type_names = {
        'Обычное': 'regular',
        'Веганское': 'vegan',
        'Халяльное': 'halal',
        'Диабетическое': 'diabetic'
    }

    if menu_text in menu_type_names:
        menu_type = menu_type_names[menu_text]

    db.update_user_menu_type(user_id, menu_type)

    await message.answer(
        f"✅ Тип меню установлен: {menu_text}",
        reply_markup=get_main_menu(user_role)
    )
    await state.clear()