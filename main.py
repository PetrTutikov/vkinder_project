import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType

from auth import get_tokens
from vk_bot import (
    get_user_info, search_users, get_top_photos,
    create_main_keyboard, create_start_keyboard
)
from json_db import add_to_favorites, get_favorites_text

# Подключение к ВК
group_token, user_token = get_tokens()

# Сессия для бота
vk_group_session = vk_api.VkApi(token=group_token)
long_poll = VkLongPoll(vk_group_session)
vk = vk_group_session.get_api()
vk_user_session = vk_api.VkApi(token=user_token)

# Кэш
found_users_cache = {}
user_search_pos = {}


def send_message(recipient_id, message, keyboard=None, attachment=None):
    params = {
        'user_id': recipient_id,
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


def show_next_person(u_id):
    if u_id not in found_users_cache or not found_users_cache[u_id]:
        send_message(u_id, "Жми кнопку ниже 👇", keyboard=create_start_keyboard())
        return

    while True:
        current_pos = user_search_pos.get(u_id, 0)
        if current_pos >= len(found_users_cache[u_id]):
            send_message(u_id, "Анкеты кончились.", keyboard=create_start_keyboard())
            break

        person = found_users_cache[u_id][current_pos]
        user_search_pos[u_id] = current_pos + 1
        photos = get_top_photos(vk_user_session, person['id'])

        if photos:
            msg = f"{person['first_name']} {person['last_name']}\n" \
                f"{person['profile_link']}"
            send_message(
                u_id, msg, attachment=",".join(photos),
                keyboard=create_main_keyboard()
            )
            break


print("Бот запущен!")

for event in long_poll.listen():
    if event.type == VkEventType.MESSAGE_NEW and event.to_me:
        user_id = event.user_id
        text = event.text.lower()

        try:
            if "начать" in text:
                info = get_user_info(vk_group_session, user_id)

                if info and info.get('city_id') and info.get('age'):
                    msg_start = f"Привет, {info['first_name']}! Ищу анкеты..."
                    send_message(user_id, msg_start)
                    results = search_users(
                        vk_user_session, info['city_id'],
                        info['age'], info['sex']
                    )
                    found_users_cache[user_id] = results
                    user_search_pos[user_id] = 0

                    if results:
                        show_next_person(user_id)
                    else:
                        send_message(user_id, "Никого не нашел.")
                else:
                    send_message(
                        user_id, "Укажи в профиле город и возраст!",
                        keyboard=create_start_keyboard()
                    )

            elif "дальше" in text:
                show_next_person(user_id)

            elif "избранное" in text and "показать" not in text:
                fav_pos = user_search_pos.get(user_id, 0) - 1
                if user_id in found_users_cache and \
                        0 <= fav_pos < len(found_users_cache[user_id]):
                    p = found_users_cache[user_id][fav_pos]
                    add_to_favorites(
                        p['id'], p['first_name'], p['last_name'],
                        p['profile_link']
                    )
                    send_message(user_id, f"Сохранил {p['first_name']}! Ищем дальше?")
                    show_next_person(user_id)  # Сразу даем новую анкету
                else:
                    send_message(user_id, "Сначала начни поиск.")

            elif "показать" in text:
                send_message(user_id, get_favorites_text())

            else:
                send_message(
                    user_id, "Чтобы начать, нажми кнопку ниже 👇",
                    keyboard=create_start_keyboard()
                )

        except Exception as e:
            print(f"Ошибка: {e}")
            send_message(user_id, "Произошел сбой, попробуй позже.")
