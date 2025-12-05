from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from database import Database
from config import UserStates
from keyboards.main_menus import get_main_menu
from filters.role_filter import ChefOrAdminFilter

router = Router()
db = Database()


# Хэндлеры доступные всем
@router.message(Command("start"))
async def cmd_start(message: types.Message, user_role: str):
    """Главная команда - показывает меню в зависимости от роли"""
    await message.answer(
        f"Добро пожаловать в систему управления обедами!\n"
        f"Ваша роль: {user_role}\n"
        f"Выберите действие:",
        reply_markup=get_main_menu(user_role)
    )


@router.message(Command("help"))
@router.message(F.text == "❓ Помощь")
async def cmd_help(message: types.Message):
    """Показывает справку по командам"""
    help_text = """
📋 <b>Доступные команды:</b>

<b>Для всех:</b>
/start - Главное меню
/menu - Текущее меню
/warehouse - Показать склад
/infrastructure - Проверить свет/воду

<b>Для работников:</b>
/suggest - Предложить блюдо
/allergy - Указать аллергии

<b>Для поваров:</b>
/add_product - Добавить продукт
/announce - Объявить обед

<b>Для администраторов:</b>
/set_role - Изменить роль пользователя
"""
    await message.answer(help_text)


@router.message(Command("menu"))
@router.message(F.text == "📋 Посмотреть меню")
async def show_menu(message: types.Message, user_menu_type: str):
    """Показывает меню в зависимости от типа пользователя"""
    menu_examples = {
        'regular': "🍖 Куриная отбивная с гречкой\n🥗 Салат овощной\n🍎 Компот",
        'vegan': "🌱 Чечевичный суп\n🥦 Овощи на гриле\n🍵 Соевое молоко",
        'halal': "🥩 Говядина тушеная с рисом\n🥒 Салат из свежих овощей\n🍹 Сок",
        'diabetic': "🐟 Рыба на пару\n🥬 Салат из капусты\n🍶 Кефир"
    }

    warehouse = db.get_warehouse()
    products = "\n".join([f"{name}: {weight} {unit}" for name, weight, unit in warehouse[:5]])

    menu_type_names = {
        'regular': 'Обычное',
        'vegan': 'Веганское',
        'halal': 'Халяльное',
        'diabetic': 'Диабетическое'
    }

    await message.answer(
        f"🍽 <b>Меню ({menu_type_names.get(user_menu_type, 'Обычное')}):</b>\n"
        f"{menu_examples.get(user_menu_type, menu_examples['regular'])}\n\n"
        f"📦 <b>На складе есть:</b>\n{products}\n\n"
        f"<i>Примечание: Меню генерируется автоматически на основе продуктов на складе</i>"
    )


@router.message(Command("warehouse"))
@router.message(F.text == "📋 Посмотреть склад")
async def show_warehouse(message: types.Message):
    """Показывает содержимое склада"""
    warehouse = db.get_warehouse()
    if not warehouse:
        await message.answer("📦 Склад пуст!")
        return

    warehouse_text = "📦 <b>Склад:</b>\n"
    for name, weight, unit in warehouse:
        warehouse_text += f"• {name}: {weight} {unit}\n"

    await message.answer(warehouse_text)


@router.message(Command("infrastructure"))
@router.message(F.text == "⚡ Проверить свет/воду")
async def show_infrastructure(message: types.Message):
    """Показывает статус инфраструктуры"""
    infra = db.get_infrastructure()
    if infra:
        electricity = "✅ ЕСТЬ" if infra[0] else "❌ НЕТ"
        water = "✅ ЕСТЬ" if infra[1] else "❌ НЕТ"
        await message.answer(
            f"⚡ <b>Электричество:</b> {electricity}\n"
            f"💧 <b>Вода:</b> {water}"
        )
    else:
        await message.answer("Информация о коммуникациях отсутствует")


@router.callback_query(F.data.in_(["elec_on", "elec_off", "water_on", "water_off"]))
async def callback_infrastructure(callback_query: types.CallbackQuery):
    """Обработчик инлайн.кнопок для управления инфраструктурой"""
    data = callback_query.data

    if data == "elec_on":
        db.update_infrastructure(electricity=True)
        await callback_query.message.edit_text("✅ Свет включен")
    elif data == "elec_off":
        db.update_infrastructure(electricity=False)
        await callback_query.message.edit_text("❌ Свет выключен")
    elif data == "water_on":
        db.update_infrastructure(water=True)
        await callback_query.message.edit_text("✅ Вода включена")
    elif data == "water_off":
        db.update_infrastructure(water=False)
        await callback_query.message.edit_text("❌ Вода выключена")

    await callback_query.answer()