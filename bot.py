# bot.py
import telebot
import logging
import html
from flask import Flask, request, abort
from telebot import types
from config import BOT_TOKEN, LOG_LEVEL, WEBHOOK_URL, WEBHOOK_URL_PATH, WEBHOOK_HOST, WEBHOOK_PORT
from db import init_db, save_message, save_consent_decision, get_stats, get_user_messages_count, get_messages, get_unique_usernames
from gigachat_api import get_gigachat_response

# Настройка логирования
logging.basicConfig(level=LOG_LEVEL, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Инициализация бота
bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)


# Словарь для хранения согласия пользователей
user_consent = {}

# Инициализация базы данных
init_db()

def create_consent_keyboard():
    """Создает inline-клавиатуру для запроса согласия."""
    keyboard = types.InlineKeyboardMarkup()
    agree_button = types.InlineKeyboardButton("✅ Согласен", callback_data="consent_yes")
    disagree_button = types.InlineKeyboardButton("❌ Не согласен", callback_data="consent_no")
    keyboard.add(agree_button, disagree_button)
    return keyboard

@bot.message_handler(commands=['start'])
def send_welcome(message):
    """Обработчик команды /start. Запрашивает согласие на обработку данных."""
    username = message.from_user.username or message.from_user.id
    if username not in user_consent:
        keyboard = create_consent_keyboard()
        bot.send_message(message.chat.id, 
                         "Добро пожаловать! Для продолжения работы с ботом, пожалуйста, дайте свое согласие на сохранение истории сообщений.",
                         reply_markup=keyboard)
    else:
        bot.send_message(message.chat.id, "Вы уже сделали свой выбор. Используйте /consent, чтобы его изменить.")

@bot.callback_query_handler(func=lambda call: call.data.startswith('consent_'))
def handle_consent_callback(call):
    """Обработчик нажатий на кнопки согласия."""
    username = call.from_user.username or call.from_user.id
    decision = 'yes' if call.data == 'consent_yes' else 'no'
    user_consent[username] = decision
    
    save_consent_decision(username, decision)
    
    bot.answer_callback_query(call.id, f"Ваш выбор '{'Согласен' if decision == 'yes' else 'Не согласен'}' был сохранен.")
    
    if decision == 'yes':
        bot.send_message(call.message.chat.id, "Спасибо! Теперь вы можете задавать вопросы. Все диалоги будут сохранены.")
    else:
        bot.send_message(call.message.chat.id, "Вы отказались от сохранения диалогов. Вы можете использовать бота, но сообщения не будут сохраняться.")

@bot.message_handler(commands=['help'])
def send_help(message):
    """Обработчик команды /help."""
    help_text = (
        "🤖 <b>Список доступных команд:</b>\n"
        "/start - Начать работу с ботом и дать согласие на обработку данных.\n"
        "/help - Показать это справочное сообщение.\n"
        "/stats - Показать статистику использования бота.\n"
        "/consent - Изменить ваше решение о согласии на обработку данных.\n\n"
        "Просто напишите мне любой вопрос, и я постараюсь на него ответить с помощью GigaChat."
    )
    bot.send_message(message.chat.id, help_text, parse_mode="HTML")

@bot.message_handler(commands=['stats'])
def send_stats(message):
    """Обработчик команды /stats."""
    stats = get_stats()
    username = message.from_user.username or message.from_user.id
    user_messages = get_user_messages_count(username)
    
    stats_text = (
        f"📊 <b>Статистика бота:</b>\n"
        f"💾 Всего сохранено диалогов: {stats['total_messages']}\n"
        f"👤 Ваших сохраненных диалогов: {user_messages}\n\n"
        f"🤝 <b>Статистика согласия:</b>\n"
        f"Всего решений: {stats['total_decisions']}\n"
        f"✅ Согласий: {stats['yes_count']}\n"
        f"❌ Отказов: {stats['no_count']}\n"
        f"📈 Процент согласия: {stats['consent_percentage']}%\n"
        f"👥 Уникальных пользователей: {stats['unique_users']}"
    )
    bot.send_message(message.chat.id, stats_text, parse_mode="HTML")

@bot.message_handler(commands=['consent'])
def change_consent(message):
    """Обработчик команды /consent. Позволяет изменить решение о согласии."""
    keyboard = create_consent_keyboard()
    bot.send_message(message.chat.id, "Вы можете изменить свое решение о сохранении диалогов.", reply_markup=keyboard)

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    """Обработчик всех текстовых сообщений."""
    username = message.from_user.username or message.from_user.id
    
    if username not in user_consent:
        bot.send_message(message.chat.id, "Пожалуйста, начните с команды /start, чтобы дать согласие на обработку данных.")
        return

    # Получаем ответ от GigaChat
    bot.send_chat_action(message.chat.id, 'typing')
    response_text = get_gigachat_response(message.text)
    
    if user_consent[username] == 'yes':
        # Сохраняем сообщение в БД
        save_message(username, message.text, response_text)
        bot.send_message(message.chat.id, f"🤖 <b>Ответ от GigaChat:</b>\n{html.escape(response_text)}\n\n✅ Диалог сохранен.", parse_mode="HTML")
    else:
        bot.send_message(message.chat.id, f"🤖 <b>Ответ от GigaChat:</b>\n{html.escape(response_text)}\n\n❌ Диалог не сохранен (согласие не дано).", parse_mode="HTML")


@app.route(WEBHOOK_URL_PATH, methods=['POST'])
def webhook():
    if request.headers.get('content-type') == 'application/json':
        json_string = request.get_data().decode('utf-8')
        update = telebot.types.Update.de_json(json_string)
        bot.process_new_updates([update])
        return ''
    else:
        abort(403)

@app.route('/', methods=['GET'])
def index():
    stats = get_stats()
    
    stats_html = f"""
    <html>
        <head>
            <title>Статистика GigaChat Бота</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                h1 {{ color: #333; }}
                div {{ background-color: #f9f9f9; border: 1px solid #ddd; padding: 15px; border-radius: 5px; margin-bottom: 20px;}}
                p {{ font-size: 16px; }}
                a {{ color: #007bff; text-decoration: none; }}
                a:hover {{ text-decoration: underline; }}
            </style>
        </head>
        <body>
            <h1>📊 Статистика GigaChat Бота</h1>
            <div>
                <p><b>💾 Всего сохранено диалогов:</b> {stats['total_messages']}</p>
                <hr>
                <h2>🤝 Статистика согласия:</h2>
                <p><b>Всего решений:</b> {stats['total_decisions']}</p>
                <p><b>✅ Согласий:</b> {stats['yes_count']}</p>
                <p><b>❌ Отказов:</b> {stats['no_count']}</p>
                <p><b>📈 Процент согласия:</b> {stats['consent_percentage']}%</p>
                <p><b>👥 Уникальных пользователей:</b> {stats['unique_users']}</p>
            </div>
            <a href="/messages">Просмотреть все сообщения</a>
        </body>
    </html>
    """
    return stats_html, 200

@app.route('/messages', methods=['GET'])
def show_messages():
    sort_by = request.args.get('sort', 'time_desc')
    user_filter = request.args.get('user', None)

    messages = get_messages(sort_by, user_filter)
    users = get_unique_usernames()

    html_content = """
    <html>
        <head>
            <title>Сообщения</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                table { width: 100%; border-collapse: collapse; }
                th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                th { background-color: #f2f2f2; }
                tr:nth-child(even) { background-color: #f9f9f9; }
                .controls { margin-bottom: 20px; }
                a { color: #007bff; text-decoration: none; }
                a:hover { text-decoration: underline; }
            </style>
        </head>
        <body>
            <h1>📜 Сохраненные диалоги</h1>
            <div class="controls">
                <a href="/messages?sort=time_desc">Сортировать по времени (новые)</a> | 
                <a href="/messages?sort=time_asc">Сортировать по времени (старые)</a> | 
                <a href="/messages?sort=user_asc">Сортировать по пользователю (А-Я)</a> |
                <a href="/messages?sort=user_desc">Сортировать по пользователю (Я-А)</a>
                <br><br>
                <form method="get">
                    <label for="user">Фильтр по пользователю:</label>
                    <select name="user" id="user" onchange="this.form.submit()">
                        <option value="">Все пользователи</option>
    """
    for user in users:
        selected = 'selected' if user == user_filter else ''
        html_content += f'<option value="{user}" {selected}>{user}</option>'
    
    html_content += """
                    </select>
                </form>
            </div>
            <table>
                <tr>
                    <th>Пользователь</th>
                    <th>Время</th>
                    <th>Запрос</th>
                    <th>Ответ</th>
                </tr>
    """
    for msg in messages:
        html_content += f"""
                <tr>
                    <td>{msg['username']}</td>
                    <td>{msg['incoming_request_time']}</td>
                    <td>{html.escape(msg['request_text'])}</td>
                    <td>{html.escape(msg['response_text'])}</td>
                </tr>
        """
    
    html_content += """
            </table>
            <br>
            <a href="/">Назад к статистике</a>
        </body>
    </html>
    """
    return html_content, 200


if __name__ == '__main__':
    if WEBHOOK_URL:
        bot.remove_webhook()
        bot.set_webhook(url=WEBHOOK_URL + WEBHOOK_URL_PATH)
        logger.info(f"Webhook set to {WEBHOOK_URL + WEBHOOK_URL_PATH}")
        app.run(host=WEBHOOK_HOST, port=WEBHOOK_PORT)
    else:
        logger.info("Starting bot in polling mode")
        bot.polling(none_stop=True)
