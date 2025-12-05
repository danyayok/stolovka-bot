from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from database import Database
from config import ChefStates
from keyboards.main_menus import (
    get_warehouse_management_keyboard,
    get_meal_announcement_keyboard,
    get_infrastructure_keyboard,
    get_main_menu
)
from filters.role_filter import RoleFilter

router = Router()
db = Database()


# Хэндлеры для поваров
@router.message(F.text == "📦 Управление складом")
async def chef_manage_warehouse(message: types.Message, user_role: str):
    """Показывает меню управления складом"""
    await message.answer("Управление складом:", reply_markup=get_warehouse_management_keyboard())


@router.message(F.text == "➕ Добавить продукт")
async def chef_add_product_start(message: types.Message, state: FSMContext):
    """Начинает процесс добавления продукта"""
    await message.answer("Введите название продукта:", reply_markup=types.ReplyKeyboardRemove())
    await state.set_state(ChefStates.waiting_for_product_name)


@router.message(ChefStates.waiting_for_product_name, F.text)
async def process_product_name(message: types.Message, state: FSMContext):
    """Обрабатывает название продукта"""
    await state.update_data(product_name=message.text)
    await message.answer("Введите количество:")
    await state.set_state(ChefStates.waiting_for_product_weight)


@router.message(ChefStates.waiting_for_product_weight, F.text)
async def process_product_weight(message: types.Message, state: FSMContext):
    """Обрабатывает количество продукта"""
    try:
        weight = float(message.text)
        await state.update_data(product_weight=weight)
        await message.answer("Введите единицу измерения (кг, л, шт и т.д.):")
        await state.set_state(ChefStates.waiting_for_product_unit)
    except ValueError:
        await message.answer("Пожалуйста, введите число:")


@router.message(ChefStates.waiting_for_product_unit, F.text)
async def process_product_unit(message: types.Message, state: FSMContext, user_role: str):
    """Обрабатывает единицу измерения и сохраняет продукт"""
    data = await state.get_data()
    db.add_product(data['product_name'], data['product_weight'], message.text)

    await message.answer(
        f"✅ Продукт добавлен:\n"
        f"{data['product_name']}: {data['product_weight']} {message.text}",
        reply_markup=get_main_menu(user_role)
    )
    await state.clear()


@router.message(F.text == "📋 Предложения от сотрудников")
async def chef_show_suggestions(message: types.Message):
    """Показывает все предложения от сотрудников"""
    suggestions = db.get_all_suggestions()
    if not suggestions:
        await message.answer("📭 Предложений от сотрудников пока нет")
        return

    suggestions_text = "📋 <b>Предложения от сотрудников:</b>\n"
    for user_id, user_suggestions in suggestions:
        suggestions_text += f"\n👤 Пользователь {user_id}:\n{user_suggestions}\n"

    if len(suggestions_text) > 4000:
        for i in range(0, len(suggestions_text), 4000):
            await message.answer(suggestions_text[i:i + 4000])
    else:
        await message.answer(suggestions_text)


@router.message(F.text == "🍽️ Объявить обед")
async def chef_announce_meal(message: types.Message, state: FSMContext):
    """Начинает процесс объявления приема пищи"""
    await message.answer("Выберите тип приема пищи для объявления:", reply_markup=get_meal_announcement_keyboard())
    await state.set_state(ChefStates.waiting_for_menu_announcement)


@router.message(ChefStates.waiting_for_menu_announcement, F.text)
async def process_meal_announcement(message: types.Message, state: FSMContext, user_role: str):
    """Обрабатывает объявление приема пищи"""
    meal_type = message.text
    await message.answer(
        f"✅ Объявление о {meal_type.lower()} отправлено всем сотрудникам!\n"
        f"Сообщение: 'Через 15 минут начинается {meal_type.lower()}! Приглашаем всех в столовую.'",
        reply_markup=get_main_menu(user_role)
    )
    await state.clear()


@router.message(Command("toggle_infra"))
async def chef_toggle_infrastructure(message: types.Message):
    """Показывает клавиатуру для управления инфраструктурой"""
    await message.answer("Управление коммуникациями:", reply_markup=get_infrastructure_keyboard())