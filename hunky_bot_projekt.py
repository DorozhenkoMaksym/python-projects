from aiogram import Bot, types
from aiogram.types import ReplyKeyboardMarkup , KeyboardButton, Message
from aiogram.dispatcher import Dispatcher
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.utils import executor
# from googletrans import Translator
bot = Bot(token="8194915675:AAHiURroPfYM2E3L-uDIjWmMUFTR3d9X5P8")
dp = Dispatcher(bot, storage=MemoryStorage())
# translator = Translator()
class Bot_states(StatesGroup):
    Vacansy_state = State()
    Resume_state = State()
    Create_vacancy_state = State()
    Scroll_vacancy = State()
    Scroll_resume = State()
    Liked = State()
    # City = State()


choice_1 = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="/new_vacancy"),
        KeyboardButton(text="/new_resume")
        ]
    ],
    resize_keyboard=True
)

# command start
@dp.message_handler(commands=["start"])
async def f_1(message: Message):
    command = ["/start","/new_vacancy","/new_resume","/vacancies","/resumes","/liked","/liked_resume"]
    str_command = str()
    counter = 0
    for i in command:
        counter += 1
        str_command += f"\n{counter}.{i}"

    await message.answer(f"For your convenience, all the commands are collected here {str_command}")
    await message.answer("Are you looking for a job or want to make a vacancy?",reply_markup=choice_1)


#User Vacancy
@dp.message_handler(commands=["new_vacancy"])
async def new_vacancy(message: Message,state: FSMContext):
    # await message.answer("Entry city where you want to search employees")
    # await Bot_states.City.set()
    await message.answer("Enter your vacancy")
    await Bot_states.Create_vacancy_state.set()

#
# @dp.message_handler(state=Bot_states.City)
# async def user_city(message: Message, state: FSMContext):
#     user_city = message.text
#     await state.finish()

@dp.message_handler(state=Bot_states.Create_vacancy_state)
async def f_3(message: Message, state: FSMContext):
    user_vacancy = message.text
    user_name = (message.from_user.username)
    with open("vacancy.txt","a", encoding="utf-8") as vacancy_file:
        vacancy_file.write(f"\n-*-User:{user_name}-*-\n!!!{user_vacancy}!!!")
        await message.answer("Now to scroll the resumes feed, enter /resumes")
        await state.finish()




#User Resume
@dp.message_handler(commands=["new_resume"])
async def new_resume(message: Message, state: FSMContext):
    await message.answer("Enter your resume")
    await Bot_states.Resume_state.set()


@dp.message_handler(state=Bot_states.Resume_state)
async def f_3(message: Message,state: FSMContext):
    user_resume = message.text
    user_name = message.from_user.username
    print(message)
    with open("resume.txt","a",encoding="utf-8") as resume_file:
        resume_file.write(f"\n-*-User:{user_name}-*-\n!!!{user_resume}!!!")
        await message.answer("Now to scroll the vacancies feed, enter /vacancies")
        await state.finish()




# division into separate resumes
def load_resumes():
    with open('resume.txt', 'r', encoding="utf-8") as f:
        resumes = []
        one_resume = str()
        check_delimetr = None
        inside_block = False
        for line in f:
            if "User:" in line and check_delimetr == None:
                check_delimetr = 1
                one_resume += line + "\n"
                inside_block = True
                last_one = True

            elif inside_block:
                if "User:" in line:
                    resumes.append(one_resume)
                    inside_block = False
                    one_resume = "\n"
                    one_resume += line + "\n"
                else:
                    one_resume += line + "\n"




            elif "User:" in line and check_delimetr == 1:
                resumes.append(one_resume)
                one_resume = ""
                one_resume += line + "\n"
                check_delimetr = 1
            else:
                one_resume += line
        else:
            resumes.append(one_resume)


    return resumes

resumes = load_resumes()
print(resumes)
# Словарь для хранения текущей страницы каждого пользователя
user_states_2 = {}

# scroll resumes
@dp.message_handler(commands=['resumes'])
async def send_resumes_list(message: Message):
    user_id = message.from_user.id
    user_states_2[user_id] = 0  # начинаем с первой страницы

    resume_text = resumes[0]
    keyboard = create_keyboard_resume()
    await message.answer(resume_text, reply_markup=keyboard)

def create_keyboard_resume():
    buttons = [
        types.InlineKeyboardButton('⬅️ Назад', callback_data='prev_2'),
        types.InlineKeyboardButton("👍 like", callback_data='like_2'),
        types.InlineKeyboardButton('Вперед ➡️', callback_data='next_2')
    ]
    keyboard = types.InlineKeyboardMarkup(row_width=3)
    keyboard.add(*buttons)
    return keyboard

@dp.callback_query_handler(lambda c: c.data in ['next_2',"like_2", 'prev_2'])
async def paginate_resume(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    user_name = callback_query.from_user.username
    # Получаем текущую страницу пользователя или устанавливаем в 0
    current_page = user_states_2.get(user_id, 0)

    if callback_query.data == 'next_2':
        if current_page < len(resumes) - 1:
            current_page += 1
        else:
            # Можно сделать так, чтобы цикл возвращался к первой странице или оставался на последней
            current_page = 0  # возвращаемся к первой странице
    elif callback_query.data == "like_2":
        with open("liked_resumes.txt", "a", encoding="utf-8") as liked:
            liked.write(f"+!+User:{user_name} liked {resumes[current_page]}\n")
        if current_page < len(resumes) - 1:
            current_page += 1
        else:
            current_page = 0
    elif callback_query.data == 'prev_2':
        if current_page > 0:
            current_page -= 1
        else:
            # Аналогично, можно сделать цикл или остановиться на первой странице
            current_page = len(resumes) - 1  # переходим к последней странице

    # Обновляем состояние пользователя
    user_states_2[user_id] = current_page
    # Обновляем сообщение с помощью edit_message_text
    resume_text = resumes[current_page]
    keyboard = create_keyboard_resume()

    await callback_query.message.edit_text(resume_text, reply_markup=keyboard)
    await callback_query.answer()







# Функция для чтения вакансий
def load_vacancies():
    with open('vacancy.txt', 'r', encoding="utf-8") as f:
        user_page = {}
        vacancies = []
        one_vacancy = str()
        check_delimetr = None
        inside_block = False
        for line in f:
            if "User:" in line and check_delimetr == None:
                check_delimetr = 1
                one_vacancy += line + "\n"
                inside_block = True

            elif inside_block:
                if "User:" in line:
                    vacancies.append(one_vacancy)
                    inside_block = False
                    one_vacancy = "\n"
                    one_vacancy += line + "\n"
                else:
                    one_vacancy += line




            elif "User:" in line and check_delimetr == 1:
                vacancies.append(one_vacancy)
                one_vacancy = ""
                one_vacancy += line + "\n"
                check_delimetr = 1
            else:
                one_vacancy += line
        else:
            vacancies.append(one_vacancy)


    return vacancies



# global list for all vacancies
vacancies = load_vacancies()

# Словарь хранящий текущие страницы каждого пользователя
user_states = {}

# scroll vacancies
@dp.message_handler(commands=['vacancies'])
async def send_vacancy_list(message: Message):
    user_id = message.from_user.id
    user_states[user_id] = 0  # начинаем с первой страницы

    vacancy_text = vacancies[0]
    keyboard = create_keyboard()
    await message.answer(vacancy_text, reply_markup=keyboard)

def create_keyboard():
    buttons = [
        types.InlineKeyboardButton('⬅️ Назад', callback_data='prev'),
        types.InlineKeyboardButton("👍 like", callback_data='like'),
        types.InlineKeyboardButton('Вперед ➡️', callback_data='next')
    ]
    keyboard = types.InlineKeyboardMarkup(row_width=3)
    keyboard.add(*buttons)
    return keyboard

@dp.callback_query_handler(lambda c: c.data in ['next',"like", 'prev'])
async def paginate(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    user_name = callback_query.from_user.username
    # Получаем текущую страницу пользователя или устанавливаем в 0
    current_page = user_states.get(user_id, 0)

    if callback_query.data == 'next':
        if current_page < len(vacancies) - 1:
            current_page += 1
        else:
            current_page = 0  # возвращаемся к первой странице
    elif callback_query.data == "like":
        with open("user_liked.txt", "a",encoding="utf-8") as liked:
            liked.write(f"+!+User:{user_name} liked {vacancies[current_page]}\n")
        if current_page < len(vacancies) - 1:
            current_page += 1
        else:
            current_page = 0
    elif callback_query.data == 'prev':
        if current_page > 0:
            current_page -= 1
        else:
            # Аналогично, можно сделать цикл или остановиться на первой странице
            current_page = len(vacancies) - 1  # переходим к последней странице

    # Обновляем состояние пользователя
    user_states[user_id] = current_page
    # Обновляем сообщение с помощью edit_message_text
    vacancy_text = vacancies[current_page]
    keyboard = create_keyboard()

    await callback_query.message.edit_text(vacancy_text, reply_markup=keyboard)
    await callback_query.answer()


# show all liked vacancies
@dp.message_handler(commands="liked")
async def load_liked(message: Message):
    user_name = message.from_user.username
    liked_full = []
    one_liked = str()
    inside_block = False
    user_liked = ""
    user_text = message.text
    print(user_liked,liked_full)
    with open("user_liked.txt", "r", encoding="utf-8") as liked:
        for line in liked.readlines():
            if f"+!+User:{user_name}" in line:
                inside_block = True
                one_liked += line+"\n"

            elif inside_block:
                if line.startswith("+!+User:"):
                    liked_full.append(one_liked)
                    inside_block = False
                    one_liked = "\n"

                else:
                    one_liked += line
                    liked_full.append(one_liked)

    for i in liked_full:
        user_liked = i


    await message.answer(user_liked)

#show all liked resumes
@dp.message_handler(commands="liked_resume")
async def load_liked_resumes(message: Message):
    user_name = message.from_user.username
    liked_full = []
    one_liked = str()
    inside_block = False
    user_liked = ""
    user_text = message.text
    with open("liked_resumes.txt", "r", encoding="utf-8") as liked_resumes:
        for line_1 in liked_resumes.readlines():
            if f"+!+User:{user_name}" in line_1:
                inside_block = True
                one_liked += line_1+"\n"
            elif inside_block:
                if line_1.startswith("+!+User:"):
                    liked_full.append(one_liked)
                    inside_block = False
                    one_liked = "\n"
                else:
                    one_liked += line_1+"\n"
                    liked_full.append(one_liked)





    for i in liked_full:
        user_liked = i


    await message.answer(user_liked)
if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)



