import telebot
from telebot import types
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
import os

TOKEN = '8875663395:AAH6J-j5RLmhFU4jGGwCfKAnC3WDAnLv3aY'
bot = telebot.TeleBot(TOKEN)

quiz_data = [
    {
        "question": "Какой фильм получил Оскар в 2020 году?", 
        "answer": "паразиты",
        "photo": "images/1.jpg",
        "card": "«Паразиты» — южнокорейский фильм 2019 года. Режиссер: Пон Джун-хо. Первый неанглоязычный фильм, получивший Оскар за лучший фильм.",
        "rating": 8.5
    },
    {
        "question": "Кто режиссер фильма 'Начало'?", 
        "answer": "кристофер нолан",
        "photo": "images/2.jpg",
        "card": "«Начало» (Inception) — научно-фантастический боевик 2010 года. Режиссер: Кристофер Нолан. Фильм известен сложной структурой снов.",
        "rating": 8.8
    },
    {
        "question": "Как зовут главного героя 'Матрицы'?", 
        "answer": "нео",
        "photo": "images/3.jpg",
        "card": "«Матрица» — культовый фильм 1999 года. Главного героя зовут Нео (Томас Андерсон), которого играет Киану Ривз.",
        "rating": 8.7
    }
]

user_states = {}
scores_file = 'scores.json'

@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, "Привет! Давай проверим твои знания о фильмах. Напиши /quiz чтобы начать!")
    user_states[message.chat.id] = {"current_question": 0, "score": 0}

@bot.message_handler(commands=['quiz'])
def start_quiz(message):
    user_states[message.chat.id] = {"current_question": 0, "score": 0}
    ask_question(message.chat.id)

def ask_question(chat_id):
    state = user_states.get(chat_id)
    if state and state["current_question"] < len(quiz_data):
        q_data = quiz_data[state["current_question"]]
        question = q_data["question"]
        photo_path = q_data["photo"]
        
        try:
            # Пытаемся отправить с картинкой
            with open(photo_path, 'rb') as photo:
                bot.send_photo(chat_id, photo, caption=f"Вопрос {state['current_question'] + 1}/{len(quiz_data)}:\n{question}")
        except FileNotFoundError:
            # Если картинки нет, отправляем только текст
            bot.send_message(chat_id, f"Вопрос {state['current_question'] + 1}/{len(quiz_data)}:\n{question}")
    else:
        finish_quiz(chat_id)

@bot.message_handler(func=lambda message: True)
def check_answer(message):
    chat_id = message.chat.id
    state = user_states.get(chat_id)
    
    if state and "current_question" in state:
        user_answer = message.text.strip().lower()
        correct_answer = quiz_data[state["current_question"]]["answer"]
        
        if user_answer == correct_answer:
            bot.send_message(chat_id, "Верно! 🎉")
            state["score"] += 1
            # Отправляем карточку с фактом
            bot.send_message(chat_id, f"📖 Интересный факт:\n{quiz_data[state['current_question']]['card']}")
        else:
            bot.send_message(chat_id, f"Неверно 😢. Правильный ответ: {correct_answer}")
        
        state["current_question"] += 1
        ask_question(chat_id)

def finish_quiz(chat_id):
    state = user_states.get(chat_id)
    if state:
        score = state['score']
        total = len(quiz_data)
        
        bot.send_message(chat_id, f"Квиз окончен! Твой результат: {score} из {total}.")
        
        all_scores = []
        if os.path.exists(scores_file):
            with open(scores_file, 'r', encoding='utf-8') as f:
                try:
                    all_scores = json.load(f)
                except json.JSONDecodeError:
                    all_scores = []
        
        all_scores.append({"user": f"User_{chat_id}", "score": score})
        
        with open(scores_file, 'w', encoding='utf-8') as f:
            json.dump(all_scores, f, ensure_ascii=False, indent=4)
            
        try:
            names = [f"Ф{i+1}" for i in range(total)]
            ratings = [q.get("rating", 5.0) for q in quiz_data]
            
            plt.figure(figsize=(8, 5))
            plt.bar(names, ratings, color='skyblue')
            plt.title('Рейтинг фильмов из викторины')
            plt.ylabel('Оценка (из 10)')
            plt.ylim(0, 10)
            plt.savefig('rating_chart.png')
            plt.close()
            
            with open('rating_chart.png', 'rb') as photo:
                bot.send_photo(chat_id, photo, caption="📊 График рейтинга фильмов")
        except Exception as e:
            print(f"Ошибка при создании графика рейтинга: {e}")

        try:
            top_scores = sorted(all_scores, key=lambda x: x['score'], reverse=True)[:5]
            names = [s['user'] for s in top_scores]
            points = [s['score'] for s in top_scores]
            
            plt.figure(figsize=(8, 5))
            plt.bar(names, points, color='gold')
            plt.title('Топ-5 игроков')
            plt.ylabel('Баллы')
            plt.savefig('winners_chart.png')
            plt.close()
            
            with open('winners_chart.png', 'rb') as photo:
                bot.send_photo(chat_id, photo, caption="🏆 График победителей (Топ-5)")
        except Exception as e:
            print(f"Ошибка при создании графика победителей: {e}")
        
        # Удаляем состояние пользователя
        if chat_id in user_states:
            del user_states[chat_id]

print("Бот запущен...")
bot.polling(none_stop=True)