# gigachat_api.py
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole
from config import AUTHORIZATION_KEY

# Инициализация клиента GigaChat
# Используйте verify_ssl_certs=False, если у вас нет российских сертификатов
giga = GigaChat(credentials=AUTHORIZATION_KEY, verify_ssl_certs=False)

def get_gigachat_response(prompt):
    """
    Отправляет запрос в GigaChat и возвращает ответ.
    """
    try:
        # Подготовка payload для GigaChat
        payload = Chat(
            messages=[
                Messages(
                    role=MessagesRole.USER,
                    content=prompt
                )
            ],
            temperature=0.7,
            max_tokens=1024,
        )

        # Отправка запроса
        response = giga.chat(payload)
        
        # Возвращаем текст ответа
        return response.choices[0].message.content
    except Exception as e:
        # В случае ошибки возвращаем сообщение об ошибке
        return f"Ошибка при обращении к GigaChat: {e}"
