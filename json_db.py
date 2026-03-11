import json
import os
import datetime

# Константа имени файла
FILE = 'favorites.json'


def load_favorites():
    """Загружает список избранных из JSON-файла."""
    if not os.path.exists(FILE) or os.path.getsize(FILE) == 0:
        return []
    try:
        with open(FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, Exception) as e:
        print(f"Ошибка при чтении файла избранного: {e}")
        return []


def save_favorites(data):
    """Сохраняет список данных в JSON-файл."""
    with open(FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def add_to_favorites(user_id, f_name, l_name, link):
    """Добавляет пользователя в избранное, если его там еще нет."""
    favorites = load_favorites()

    # Проверка на дубликаты
    for user in favorites:
        if user['user_id'] == user_id:
            return False

    # Формируем запись с датой добавления
    new_entry = {
        "user_id": user_id,
        "first_name": f_name,
        "last_name": l_name,
        "profile_link": link,
        "added_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    favorites.append(new_entry)
    save_favorites(favorites)
    return True


def get_favorites_text():
    """Формирует текстовый список всех избранных для отправки пользователю."""
    favorites = load_favorites()
    if not favorites:
        return "Ваш список избранного пока пуст."

    res = "Ваш список избранных:\n"
    for i, user in enumerate(favorites, 1):
        line = f"{i}. {user['first_name']} {user['last_name']} " \
            f"({user['profile_link']})\n"
        res += line
    return res
