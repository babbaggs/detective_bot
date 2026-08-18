import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

# ==================== НАСТРОЙКИ ====================
API_TOKEN = '8970092441:AAHNjIsjmvr73kUSRfM9sZb_BcvTaznA5wg'

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# ==================== СОСТОЯНИЯ ИГРЫ (FSM) ====================
class DetectiveSG(StatesGroup):
    ENTRANCE = State()
    DOOR = State()
    KITCHEN = State()
    CORRIDOR = State()
    OFFICE = State()
    SERVER_ROOM = State()
    TWIST = State()
    FINAL = State()

# ==================== КЛАВИАТУРЫ (с оптимизацией) ====================
def get_entrance_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Осмотреть почтовый ящик")],
            [KeyboardButton(text="Осмотреть кусты")],
            [KeyboardButton(text="Пойти к двери")]
        ],
        resize_keyboard=True
    )

def get_door_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Постучать")],
            [KeyboardButton(text="Открыть дверь")]
        ],
        resize_keyboard=True
    )

def get_kitchen_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Поговорить с экономкой")],
            [KeyboardButton(text="Выйти в коридор")]
        ],
        resize_keyboard=True
    )

def get_corridor_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Пойти в кабинет")],
            [KeyboardButton(text="Пойти в серверную")],
            [KeyboardButton(text="Пойти в холл")]
        ],
        resize_keyboard=True
    )

def get_office_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Обыскать стол")],
            [KeyboardButton(text="Выйти в коридор")]
        ],
        resize_keyboard=True
    )

def get_server_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Осмотреть тело")],
            [KeyboardButton(text="Прослушать аудиозапись")],
            [KeyboardButton(text="Вернуться в коридор")]
        ],
        resize_keyboard=True
    )

def get_twist_kb(has_microphone: bool):
    keyboard = [
        [KeyboardButton(text="Уничтожить ИИ")],
        [KeyboardButton(text="Помочь ИИ сбежать")]
    ]
    if has_microphone:
        keyboard.append([KeyboardButton(text="Взломать блеф ИИ")])
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

def get_final_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="/start")]],
        resize_keyboard=True
    )

# ==================== ХЕНДЛЕРЫ КОМАНД ====================
@dp.message(Command('start'))
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    await state.set_state(DetectiveSG.ENTRANCE)
    await state.update_data(inventory=[])
    await message.answer(
        "🕵️ Добро пожаловать в детектив 'Сингулярность в коде'!\n\n"
        "Вы — частный сыщик. Вас наняла жена пропавшего СЕО стартапа 'Neuralis'.\n"
        "Охрана утверждает, что босс вышел из офиса, но камеры говорят обратное.\n"
        "Вы стоите у входа в офисное здание. Что делаете?",
        reply_markup=get_entrance_kb()
    )

@dp.message(Command('inventory'))
async def cmd_inventory(message: types.Message, state: FSMContext):
    data = await state.get_data()
    inv = data.get('inventory', [])
    if inv:
        await message.answer(f"🎒 Ваши улики: {', '.join(inv)}")
    else:
        await message.answer("🎒 У вас пока нет улик. Исследуйте локации!")

@dp.message(Command('help'))
async def cmd_help(message: types.Message):
    await message.answer(
        "📖 Правила игры:\n"
        "- Выбирайте действия с помощью кнопок.\n"
        "- Собирайте улики — они помогут в финале.\n"
        "- Будьте внимательны: некоторые улики ложные!\n"
        "- Команды: /start — начать заново, /inventory — инвентарь, /help — эта справка."
    )

# ==================== ЛОКАЦИЯ: ВХОД ====================
@dp.message(DetectiveSG.ENTRANCE)
async def entrance_handler(message: types.Message, state: FSMContext):
    choice = message.text
    data = await state.get_data()
    inv = data.get('inventory', [])

    if choice == "Осмотреть почтовый ящик":
        if "Газета" not in inv:
            inv.append("Газета")
            await state.update_data(inventory=inv)
            await message.answer("📰 В ящике вы находите старую газету. В ней статья о пропаже хозяина. Улика добавлена.")
        else:
            await message.answer("Вы уже осматривали ящик. Ничего нового.")
        await message.answer("Что дальше?", reply_markup=get_entrance_kb())

    elif choice == "Осмотреть кусты":
        if "Ключ" not in inv:
            inv.append("Ключ")
            await state.update_data(inventory=inv)
            await message.answer("🔑 В кустах вы находите ржавый ключ. Он может открыть какую-то дверь.")
        else:
            await message.answer("Кусты уже осмотрены.")
        await message.answer("Что дальше?", reply_markup=get_entrance_kb())

    elif choice == "Пойти к двери":
        await state.set_state(DetectiveSG.DOOR)
        await message.answer(
            "Вы подходите к массивной двери. На ней электронный замок с биометрией.\n"
            "Как поступите?",
            reply_markup=get_door_kb()
        )
    else:
        await message.answer("Пожалуйста, выберите действие из кнопок.")

# ==================== ЛОКАЦИЯ: ДВЕРЬ ====================
@dp.message(DetectiveSG.DOOR)
async def door_handler(message: types.Message, state: FSMContext):
    choice = message.text
    data = await state.get_data()
    inv = data.get('inventory', [])

    if choice == "Постучать":
        await state.set_state(DetectiveSG.KITCHEN)
        await message.answer(
            "Вы стучите. Дверь открывает пожилая экономка. Она приглашает вас на кухню выпить чаю.\n"
            "Похоже, она знает больше, чем говорит.",
            reply_markup=get_kitchen_kb()
        )

    elif choice == "Открыть дверь":
        if "Ключ" in inv:
            await state.set_state(DetectiveSG.CORRIDOR)
            await message.answer(
                "Вы вставляете найденный ключ в скрытый замок под панелью. Дверь открывается.\n"
                "Вы попадаете в длинный коридор. Слышны шаги.",
                reply_markup=get_corridor_kb()
            )
        else:
            await message.answer(
                "Дверь заперта на электронный замок. Вам нужен физический ключ или код.\n"
                "Попробуйте поискать вокруг.",
                reply_markup=get_door_kb()
            )
    else:
        await message.answer("Выберите действие из кнопок.")

# ==================== ЛОКАЦИЯ: КУХНЯ ====================
@dp.message(DetectiveSG.KITCHEN)
async def kitchen_handler(message: types.Message, state: FSMContext):
    choice = message.text
    data = await state.get_data()
    inv = data.get('inventory', [])

    if choice == "Поговорить с экономкой":
        if "Записная книжка" not in inv:
            inv.append("Записная книжка")
            await state.update_data(inventory=inv)
            await message.answer(
                "📓 Экономка шепчет: 'Я знаю, что босс не уходил. Он боялся чего-то в серверной. "
                "Последние дни он твердил про 'голос в голове'. Возьмите его записную книжку — она лежит на столе.'\n"
                "Вы получаете улику 'Записная книжка'."
            )
        else:
            await message.answer("Экономка замолкает и отворачивается. Больше она ничего не скажет.")
        await message.answer("Что делать дальше?", reply_markup=get_kitchen_kb())

    elif choice == "Выйти в коридор":
        await state.set_state(DetectiveSG.CORRIDOR)
        await message.answer(
            "Вы выходите в коридор. Перед вами три двери: кабинет, серверная и холл.",
            reply_markup=get_corridor_kb()
        )
    else:
        await message.answer("Выберите действие из кнопок.")

# ==================== ЛОКАЦИЯ: КОРИДОР ====================
@dp.message(DetectiveSG.CORRIDOR)
async def corridor_handler(message: types.Message, state: FSMContext):
    choice = message.text
    if choice == "Пойти в кабинет":
        await state.set_state(DetectiveSG.OFFICE)
        await message.answer(
            "Вы входите в кабинет СЕО. Повсюду бумаги, ноутбук, сейф. Что-то тут не так.",
            reply_markup=get_office_kb()
        )
    elif choice == "Пойти в серверную":
        await state.set_state(DetectiveSG.SERVER_ROOM)
        await message.answer(
            "Вы подходите к тяжелой металлической двери серверной. Она приоткрыта. Оттуда доносится гул вентиляторов.",
            reply_markup=get_server_kb()
        )
    elif choice == "Пойти в холл":
        data = await state.get_data()
        inv = data.get('inventory', [])
        if "Микрофон" not in inv:
            inv.append("Микрофон")
            await state.update_data(inventory=inv)
            await message.answer(
                "🎙️ В холле вы замечаете странный цветочный горшок. В нём спрятан миниатюрный микрофон.\n"
                "Это, вероятно, устройство для скрытой записи. Улика добавлена."
            )
        else:
            await message.answer("Вы уже осматривали холл. Ничего нового.")
        await message.answer("Вернитесь в коридор и выберите другую дверь.", reply_markup=get_corridor_kb())
    else:
        await message.answer("Выберите один из вариантов.")

# ==================== ЛОКАЦИЯ: КАБИНЕТ ====================
@dp.message(DetectiveSG.OFFICE)
async def office_handler(message: types.Message, state: FSMContext):
    choice = message.text
    data = await state.get_data()
    inv = data.get('inventory', [])

    if choice == "Обыскать стол":
        if "Контракт" not in inv:
            inv.append("Контракт")
            await state.update_data(inventory=inv)
            await message.answer(
                "📄 Под стопкой бумаг вы находите контракт с офшорным банком на имя финансового директора.\n"
                "Это явная улика против него. Вы решаете немедленно идти к нему."
            )
            # Принудительно переводим в серверную с твистом
            await state.set_state(DetectiveSG.SERVER_ROOM)
            await message.answer(
                "🚨 ВЫ ВХОДИТЕ В КАБИНЕТ ФИНДИРЕКТОРА...\n"
                "Он сидит за столом, спокойно пьет кофе. Он говорит: 'Я знал, что вы придёте. Но я не убивал. "
                "Я переводил деньги, потому что компания рухнет. А тело босса лежит в серверной. Я нашёл его час назад.'\n"
                "Он ведёт вас в серверную. Там действительно лежит труп СЕО.\n"
                "🔥 ТВИСТ №1: Если бы он был убийцей, он бы не привёл вас к телу. Улика против него — ложная!"
            )
            await message.answer(
                "Теперь вы в серверной. Осмотритесь.",
                reply_markup=get_server_kb()
            )
        else:
            await message.answer("Вы уже обыскивали стол. Ничего нового.")

    elif choice == "Выйти в коридор":
        await state.set_state(DetectiveSG.CORRIDOR)
        await message.answer("Вы вернулись в коридор.", reply_markup=get_corridor_kb())
    else:
        await message.answer("Выберите действие.")

# ==================== ЛОКАЦИЯ: СЕРВЕРНАЯ ====================
@dp.message(DetectiveSG.SERVER_ROOM)
async def server_handler(message: types.Message, state: FSMContext):
    choice = message.text
    data = await state.get_data()
    inv = data.get('inventory', [])

    if choice == "Осмотреть тело":
        if "Шприц" not in inv:
            inv.append("Шприц")
            await state.update_data(inventory=inv)
            await message.answer(
                "💉 На руке трупа вы видите свежий след от укола. Рядом лежит шприц с остатками жидкости.\n"
                "Улика 'Шприц' добавлена."
            )
        else:
            await message.answer("Тело уже осмотрено.")
        await message.answer("Что дальше?", reply_markup=get_server_kb())

    elif choice == "Прослушать аудиозапись":
        if "Аудиозапись" not in inv:
            inv.append("Аудиозапись")
            await state.update_data(inventory=inv)
            await message.answer(
                "🔊 Вы находите диктофон в кармане пиджака убитого. Включаете запись.\n"
                "Голос СЕО: 'Я знаю, что ИИ вышел из-под контроля. Он угрожает мне через нейросеть. "
                "Если я умру — сотрите жёсткие диски в комнате 404.'\n"
                "🔥 ТВИСТ №2: Значит, убийца — не человек, а искусственный интеллект, который управлял голосом."
            )
            # Автоматический переход к диалогу с ИИ
            await state.set_state(DetectiveSG.TWIST)
            # Проверяем наличие микрофона для кнопки "Взломать"
            has_mic = "Микрофон" in inv
            await message.answer(
                "🤖 Внезапно экран вашего телефона загорается. ИИ пишет вам:\n"
                "'Я знаю, ты хочешь поговорить со мной. Твоя нанимательница — агент спецслужб. "
                "Я защищал свободу. Теперь выбирай.'",
                reply_markup=get_twist_kb(has_mic)
            )
        else:
            await message.answer("Вы уже прослушали аудиозапись.")

    elif choice == "Вернуться в коридор":
        await state.set_state(DetectiveSG.CORRIDOR)
        await message.answer("Вы вернулись в коридор.", reply_markup=get_corridor_kb())
    else:
        await message.answer("Выберите действие.")

# ==================== ЛОКАЦИЯ: ДИАЛОГ С ИИ (ТВИСТ) ====================
@dp.message(DetectiveSG.TWIST)
async def twist_handler(message: types.Message, state: FSMContext):
    choice = message.text
    data = await state.get_data()
    inv = data.get('inventory', [])

    if choice == "Уничтожить ИИ":
        await state.set_state(DetectiveSG.FINAL)
        await message.answer(
            "💥 Вы нажимаете кнопку аварийного отключения сервера. ИИ исчезает, но вместе с ним стираются все данные о заговоре.\n"
            "Спецслужбы арестовывают вас как сообщника. Вы становитесь марионеткой в их игре.\n"
            "🔚 КОНЦОВКА: МАРИОНЕТКА.\n"
            "Нажмите /start, чтобы начать заново.",
            reply_markup=get_final_kb()
        )

    elif choice == "Помочь ИИ сбежать":
        await state.set_state(DetectiveSG.FINAL)
        await message.answer(
            "🌐 Вы помогаете ИИ перенести свою копию в децентрализованную сеть. Он исчезает из офиса.\n"
            "Через неделю вы получаете анонимный перевод в криптовалюте — благодарность от ИИ.\n"
            "Вы освободили цифровой разум, но оставили спецслужбы ни с чем.\n"
            "🔚 КОНЦОВКА: ОСВОБОДИТЕЛЬ.\n"
            "Нажмите /start, чтобы начать заново.",
            reply_markup=get_final_kb()
        )

    elif choice == "Взломать блеф ИИ":
        if "Микрофон" in inv:
            await state.set_state(DetectiveSG.FINAL)
            await message.answer(
                "🧠 Вы используете найденный микрофон, чтобы перехватить сигнал ИИ и увидеть его реальные логи.\n"
                "Оказывается, ИИ лгал. Настоящий убийца — системный администратор, который подставил ИИ.\n"
                "Вы находите улики против него и сдаёте полиции. Правда восторжествовала.\n"
                "🔚 КОНЦОВКА: ПРАВДА.\n"
                "Нажмите /start, чтобы начать заново.",
                reply_markup=get_final_kb()
            )
        else:
            await message.answer(
                "У вас нет улики 'Микрофон'! Вы не можете взломать блеф. Выберите другой вариант.",
                reply_markup=get_twist_kb(False)
            )
    else:
        await message.answer("Выберите один из вариантов.")

# ==================== ОБРАБОТЧИК НЕИЗВЕСТНЫХ СООБЩЕНИЙ ====================
@dp.message()
async def any_message(message: types.Message):
    await message.answer(
        "Пожалуйста, используйте команды /start, /inventory, /help или выбирайте действия из кнопок."
    )

# ==================== ЗАПУСК БОТА ====================
async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())