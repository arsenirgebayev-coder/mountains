import asyncio
import aiosqlite
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

TOKEN = "7905746058:AAEZiSD05b2V19tZXqCArMcNAgtb2aSY25s"
bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# ===== FSM =====
class TripStates(StatesGroup):
    choosing_language = State()
    choosing_mountain = State()
    start_time = State()
    end_time = State()
    people = State()

# ===== Database =====
async def init_db():
    async with aiosqlite.connect("trips.db") as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS trips(
            user_id INTEGER,
            mountain TEXT,
            start TEXT,
            end TEXT,
            people INTEGER,
            lang TEXT
        )
        """)
        await db.commit()

# ===== Data =====
mountains = {
    "Кок-Жайляу": {"ru":{"description":"📍 Кок-Жайляу — плато ~1450–1750 м, поход ~5–7 ч.","youtube":"https://www.youtube.com/watch?v=XzcXvyz8JPE","map":"https://goo.gl/maps/example1","difficulty":"Средний"},
                    "en":{"description":"📍 Kok-Zhailau — plateau ~1450–1750 m, hike ~5–7h.","youtube":"https://www.youtube.com/watch?v=XzcXvyz8JPE","map":"https://goo.gl/maps/example1","difficulty":"Medium"},
                    "kz":{"description":"📍 Көк-Жайлау — 1450–1750 м, жорық ~5–7 сағ.","youtube":"https://www.youtube.com/watch?v=XzcXvyz8JPE","map":"https://goo.gl/maps/example1","difficulty":"Орташа"}} ,
    "Пик Чимбулачки": {"ru":{"description":"📍 Пик Чимбулачки — маршрут через Шымбулак, ~6–8 ч.","youtube":"https://www.youtube.com/watch?v=F-yuTdpLW-o","map":"https://goo.gl/maps/example2","difficulty":"Средний"},
                        "en":{"description":"📍 Chimbulachki Peak — route via Shymbulak, ~6–8h.","youtube":"https://www.youtube.com/watch?v=F-yuTdpLW-o","map":"https://goo.gl/maps/example2","difficulty":"Medium"},
                        "kz":{"description":"📍 Чимбулачки шыңы — Шымбұлақ арқылы маршрут, ~6–8 сағ.","youtube":"https://www.youtube.com/watch?v=F-yuTdpLW-o","map":"https://goo.gl/maps/example2","difficulty":"Орташа"}},
    "Мынжылки": {"ru":{"description":"📍 Мынжылки — живописная зона, часто 2-дневные треки.","youtube":"https://www.youtube.com/watch?v=Bk-q5Y3ey9Y","map":"https://goo.gl/maps/example3","difficulty":"Лёгкий"},
                  "en":{"description":"📍 Mynzhylky — scenic area, often 2-day tracks.","youtube":"https://www.youtube.com/watch?v=Bk-q5Y3ey9Y","map":"https://goo.gl/maps/example3","difficulty":"Easy"},
                  "kz":{"description":"📍 Мынжылқы — көркем аймақ, көбіне 2 күндік тректер.","youtube":"https://www.youtube.com/watch?v=Bk-q5Y3ey9Y","map":"https://goo.gl/maps/example3","difficulty":"Оңай"}},
    "Поляна Терра": {"ru":{"description":"📍 Поляна Терра — длинный маршрут через леса и луга.","youtube":"https://www.youtube.com/watch?v=yBLIybdHpi8","map":"https://goo.gl/maps/example4","difficulty":"Средний"},
                     "en":{"description":"📍 Terra Field — long route through forests and meadows.","youtube":"https://www.youtube.com/watch?v=yBLIybdHpi8","map":"https://goo.gl/maps/example4","difficulty":"Medium"},
                     "kz":{"description":"📍 Терра даласы — ормандар мен шалғындар арқылы ұзын маршрут.","youtube":"https://www.youtube.com/watch?v=yBLIybdHpi8","map":"https://goo.gl/maps/example4","difficulty":"Орташа"}},
    "Ледник Богдановича": {"ru":{"description":"📍 Ледник Богдановича — ледниковая зона, популярный летний маршрут.","youtube":"https://www.youtube.com/watch?v=FkrH2CvpUuo","map":"https://goo.gl/maps/example5","difficulty":"Сложный"},
                           "en":{"description":"📍 Bogdanovich Glacier — glacier area, popular summer route.","youtube":"https://www.youtube.com/watch?v=FkrH2CvpUuo","map":"https://goo.gl/maps/example5","difficulty":"Hard"},"kz":{"description":"📍 Богданович мұздығы — мұздық аймағы, танымал жазғы маршрут.","youtube":"https://www.youtube.com/watch?v=FkrH2CvpUuo","map":"https://goo.gl/maps/example5","difficulty":"Қиын"}}
}

guides = {
    "ru":"Наши гиды:\n- https://www.instagram.com/yershat.a.a\n- https://www.instagram.com/__mountain_wolf__\n- https://www.instagram.com/gorny_club_almaty\n- https://www.instagram.com/pashasnow",
    "en":"Our guides:\n- https://www.instagram.com/yershat.a.a\n- https://www.instagram.com/__mountain_wolf__\n- https://www.instagram.com/gorny_club_almaty\n- https://www.instagram.com/pashasnow",
    "kz":"Біздің гидтер:\n- https://www.instagram.com/yershat.a.a\n- https://www.instagram.com/__mountain_wolf__\n- https://www.instagram.com/gorny_club_almaty\n- https://www.instagram.com/pashasnow"
}

communities = {
    "ru":"Горные сообщества:\n- https://www.instagram.com/140_climbers\n- https://www.instagram.com/fhclimbers\n- https://www.instagram.com/alpine_jastar",
    "en":"Mountain communities:\n- https://www.instagram.com/140_climbers\n- https://www.instagram.com/fhclimbers\n- https://www.instagram.com/alpine_jastar",
    "kz":"Тау қауымдастықтары:\n- https://www.instagram.com/140_climbers\n- https://www.instagram.com/fhclimbers\n- https://www.instagram.com/alpine_jastar"
}

clubs = {
    "ru":"Горные секции:\n- https://www.instagram.com/alpineasiateam_gd\n- https://www.instagram.com/taunamys\n- https://www.instagram.com/kazmountclub\n- https://www.instagram.com/burevestnik_kaznu\n- https://www.instagram.com/q14_mountain_club",
    "en":"Mountain clubs:\n- https://www.instagram.com/alpineasiateam_gd\n- https://www.instagram.com/taunamys\n- https://www.instagram.com/kazmountclub\n- https://www.instagram.com/burevestnik_kaznu\n- https://www.instagram.com/q14_mountain_club",
    "kz":"Тау клубтары:\n- https://www.instagram.com/alpineasiateam_gd\n- https://www.instagram.com/taunamys\n- https://www.instagram.com/kazmountclub\n- https://www.instagram.com/burevestnik_kaznu\n- https://www.instagram.com/q14_mountain_club"
}

tips = {
    "ru":"🏔 Советы:\n• Прогноз погоды\n• Вода и еда\n• Тёплая одежда\n• Заряженный телефон\n• Сообщи маршрут\n• Удобная обувь\n• Не поздно выходить\n• Не мусорить\n• Держись тропы\n• Следи за здоровьем",
    "en":"🏔 Tips:\n• Check weather\n• Water and food\n• Warm clothes\n• Charged phone\n• Inform route\n• Proper shoes\n• Don’t start late\n• Don’t litter\n• Stay on trail\n• Watch your health",
    "kz":"🏔 Кеңестер:\n• Ауа райын тексеру\n• Су және тамақ\n• Жылы киім\n• Зарядталған телефон\n• Маршрутты хабарлау\n• Ыңғайлы аяқ киім\n• Кеш шықпаңыз\n• Қоқыс тастамау\n• Соқпақтан шықпаңыз\n• Денсаулықты бақылау"
}

prompts_main = {
    "choose_route":{"ru":"🏔 Выберите маршрут:","en":"🏔 Choose a route:","kz":"🏔 Маршрутты таңдаңыз:"},
    "no_trips":{"ru":"Походов пока нет.","en":"No trips yet.","kz":"Жорықтар жоқ."},
    "enter_number":{"ru":"Введите число цифрами.","en":"Enter number as digits.","kz":"Санды цифрмен енгізіңіз."},
    "trip_saved":{"ru":"✅ План похода сохранён.","en":"✅ Trip plan saved.","kz":"✅ Жорық жоспары сақталды."},
    "emergency":{"ru":"📞 Экстренный номер: 112","en":"📞 Emergency number: 112","kz":"📞 Төтенше жағдай нөмірі: 112"}
}

prompts_fsm = {
    "start_time":{"ru":"🗓 Дата и время начала похода:","en":"🗓 Start date/time:","kz":"🗓 Жорық басталу күні мен уақыты:"},
    "end_time":{"ru":"🗓 Дата и время окончания похода:","en":"🗓 End date/time:","kz":"🗓 Жорық аяқталу күні мен уақыты:"},
    "people":{"ru":"👥 Сколько человек в походе?","en":"👥 How many people?","kz":"👥 Жорыққа қанша адам?"}
}

# ===== Keyboard per language =====
def kb_for_lang(lang):
    if lang=="ru":
        return ReplyKeyboardMarkup(keyboard=[
            [KeyboardButton(text="Кок-Жайляу"),KeyboardButton(text="Пик Чимбулачки")],
            [KeyboardButton(text="Мынжылки"),KeyboardButton(text="Поляна Терра")],
            [KeyboardButton(text="Ледник Богдановича"),KeyboardButton(text="Мои походы")],[KeyboardButton(text="Гиды"),KeyboardButton(text="Комьюнити")],
            [KeyboardButton(text="Секции"),KeyboardButton(text="ℹ️ Советы")],
            [KeyboardButton(text="❓ МЧС 112"),KeyboardButton(text="🌐 Язык")]
        ], resize_keyboard=True)
    elif lang=="en":
        return ReplyKeyboardMarkup(keyboard=[
            [KeyboardButton(text="Kok-Zhailau"),KeyboardButton(text="Chimbulachki Peak")],
            [KeyboardButton(text="Mynzhylky"),KeyboardButton(text="Terra Field")],
            [KeyboardButton(text="Bogdanovich Glacier"),KeyboardButton(text="My trips")],
            [KeyboardButton(text="Guides"),KeyboardButton(text="Communities")],
            [KeyboardButton(text="Clubs"),KeyboardButton(text="ℹ️ Tips")],
            [KeyboardButton(text="❓ Emergency 112"),KeyboardButton(text="🌐 Language")]
        ], resize_keyboard=True)
    elif lang=="kz":
        return ReplyKeyboardMarkup(keyboard=[
            [KeyboardButton(text="Көк-Жайлау"),KeyboardButton(text="Чимбулачки шыңы")],
            [KeyboardButton(text="Мынжылқы"),KeyboardButton(text="Терра даласы")],
            [KeyboardButton(text="Богданович мұздығы"),KeyboardButton(text="Менің жорықтарым")],
            [KeyboardButton(text="Гидтер"),KeyboardButton(text="Қауымдастықтар")],
            [KeyboardButton(text="Клубтар"),KeyboardButton(text="ℹ️ Кеңестер")],
            [KeyboardButton(text="❓ 112"),KeyboardButton(text="🌐 Тіл")]
        ], resize_keyboard=True)

# ===== Start =====
@dp.message(Command("start"))
async def start(msg: types.Message, state: FSMContext):
    await state.set_state(TripStates.choosing_language)
    kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Русский"),KeyboardButton(text="English"),KeyboardButton(text="Қазақша")]], resize_keyboard=True)
    await msg.answer("Выберите язык / Choose language / Тілді таңдаңыз:", reply_markup=kb)