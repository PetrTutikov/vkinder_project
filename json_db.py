import json
import os
import datetime

FILE = 'favorites.json'


def load_favorites():
    """Загрузка данных из файла"""
    if not os.path.exists(FILE) or os.path.getsize(FILE) == 0:
        return []
    try:
        with open(FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return []


def save_favorites(data):
    """Сохранение в файл"""
    with open(FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def add_to_favorites(user_id, f_name, l_name, link):
    """Добавляем нового человека в список"""
    favs = load_favorites()

    for user in favs:
        if user['user_id'] == user_id:
            return False

    new_entry = {
        "user_id": user_id,
        "first_name": f_name,
        "last_name": l_name,
        "profile_link": link,
        "added_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    favs.append(new_entry)
    save_favorites(favs)
    return True


def get_favorites_text():
    """Текст для вывода в чат"""
    favs = load_favorites()
    if not favs:
        return "Список пуст."

    res = "Ваши избранные:\n"
    for i, u in enumerate(favs, 1):
        res += f"{i}. {u['first_name']} {u['last_name']} ({u['profile_link']})\n"
    return res