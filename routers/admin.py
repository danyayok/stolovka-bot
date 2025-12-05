from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from database import Database
from config import AdminStates, ROLES
from keyboards.main_menus import get_main_menu
from filters.role_filter import RoleFilter

router = Router()
db = Database()


@router.message(F.text == "👥 Управление пользователями")
async def admin_manage_users(message: types.Message):
    """Показывает список всех пользователей"""
    users = db.get_all_users()
    if not users:
        await message.answer("👥 Пользователей пока нет")
        return

    users_text = "👥 <b>Пользователи:</b>\n"
    for user_id, role in users:
        users_text += f"ID: {user_id} - Роль: {ROLES.get(role, role)}\n"

    await message.answer(users_text)
    await message.answer("Для изменения роли отправьте команду /set_role")


@router.message(Command("set_role"))
async def admin_set_role_start(message: types.Message, state: FSMContext):
    """Начинает процесс изменения роли пользователя"""
    await message.answer("Введите ID пользователя для изменения роли:")
    await state.set_state(AdminStates.waiting_for_user_id)


@router.message(AdminStates.waiting_for_user_id, F.text)
async def process_user_id(message: types.Message, state: FSMContext, user_role: str):
    """Обрабатывает ID пользователя"""
    try:
        user_id = int(message.text)
        await state.update_data(target_user_id=user_id)

        # Создаем клавиатуру с ролями
        keyboard = types.ReplyKeyboardMarkup(
            keyboard=[[types.KeyboardButton(text=value)] for value in ROLES.values()] +
                     [[types.KeyboardButton(text="🔙 Отмена")]],
            resize_keyboard=True
        )

        await message.answer("Выберите новую роль:", reply_markup=keyboard)
        await state.set_state(AdminStates.waiting_for_new_role)
    except ValueError:
        await message.answer("Пожалуйста, введите числовой ID:")


@router.message(AdminStates.waiting_for_new_role, F.text)
async def process_new_role(message: types.Message, state: FSMContext, user_role: str):
    """Обрабатывает выбор новой роли"""
    data = await state.get_data()
    user_id = data['target_user_id']

    # Находим ключ роли по значению
    new_role = 'employee'
    for key, value in ROLES.items():
        if value == message.text:
            new_role = key
            break

    db.update_user_role(user_id, new_role)

    await message.answer(
        f"✅ Роль пользователя {user_id} изменена на: {message.text}",
        reply_markup=get_main_menu(user_role)
    )
    await state.clear()