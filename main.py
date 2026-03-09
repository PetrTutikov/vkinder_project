import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType

from auth import get_tokens
from vk_bot import (get_user_info, search_users, get_top_photos,
                    create_main_keyboard, create_start_keyboard)
from json_db import add_to_favorites, get_favorites_text

# Подключение к ВК
group_token, user_token = get_tokens()

# Сессия для бота
vk_group_session = vk_api.VkApi(token=group_token)
longpoll = VkLongPoll(vk_group_session)
vk = vk_group_session.get_api()

# Сессия для поиска (токен пользователя)
vk_user_session = vk_api.VkApi(token=user_token)

# Хранилище для найденных людей и текущей позиции поиска
found_users_cache = {}
user_search_pos = {}


def send_message(user_id, message, keyboard=None, attachment=None):
    params = {
        'user_id': user_id,
        'message': message,
        'random_id': 0
    }
    if keyboard:
        try:
            params['keyboard'] = keyboard.get_json()
        except AttributeError:
            params['keyboard'] = keyboard.get_keyboard()
    if attachment:
        params['attachment'] = attachment
    vk.messages.send(**params)


print("Бот запущен!")

for event in longpoll.listen():
    if event.type == VkEventType.MESSAGE_NEW and event.to_me:
        user_id = event.user_id
        text = event.text.lower()

        try:
            if text == "начать" or text == "начать поиск":
                info = get_user_info(vk_group_session, user_id)

                if info and info.get('city_id') and info.get('age'):
                    send_message(user_id, f"Привет, {info['first_name']}! Ищу ровесников...")

                    # Ищем людей и сохраняем в кэш
                    results = search_users(vk_user_session, info['city_id'], info['age'], info['sex'])
                    found_users_cache[user_id] = results
                    user_search_pos[user_id] = 0

                    send_message(user_id, "Готово! Нажми 'Дальше'", keyboard=create_main_keyboard())
                else:
                    send_message(user_id, "Проверь, что в профиле указаны город и возраст!")

            elif text == 'дальше ➡️':
                if user_id in found_users_cache and found_users_cache[user_id]:
                    pos = user_search_pos.get(user_id, 0)

                    if pos < len(found_users_cache[user_id]):
                        person = found_users_cache[user_id][pos]
                        user_search_pos[user_id] = pos + 1

                        # Получаем фото и отправляем анкету
                        photos = get_top_photos(vk_user_session, person['id'])
                        msg = f"{person['first_name']} {person['last_name']}\n{person['profile_link']}"
                        send_message(user_id, msg, attachment=",".join(photos), keyboard=create_main_keyboard())
                    else:
                        send_message(user_id, "Люди закончились.", keyboard=create_start_keyboard())
                else:
                    send_message(user_id, "Сначала нажми 'Начать поиск'", keyboard=create_start_keyboard())

            elif text == '❤️ в избранное':
                pos = user_search_pos.get(user_id, 0) - 1
                if user_id in found_users_cache and 0 <= pos < len(found_users_cache[user_id]):
                    p = found_users_cache[user_id][pos]
                    add_to_favorites(p['id'], p['first_name'], p['last_name'], p['profile_link'])
                    send_message(user_id, "Добавлено!", keyboard=create_main_keyboard())
                else:
                    send_message(user_id, "Сначала найди кого-нибудь.", keyboard=create_main_keyboard())

            elif text == 'показать избранное 📜':
                send_message(user_id, get_favorites_text(), keyboard=create_main_keyboard())

            else:
                send_message(user_id, "Используй кнопки 👇", keyboard=create_start_keyboard())

        except Exception as e:
            print(f"Ошибка: {e}")
            send_message(user_id, "Произошла ошибка, попробуй позже.")