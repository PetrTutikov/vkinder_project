from datetime import datetime
from vk_api.keyboard import VkKeyboard, VkKeyboardColor


def get_user_info(vk_session, user_id):
    """Получаем данные о пользователе, который пишет боту"""
    try:
        res = vk_session.method('users.get', {
            'user_ids': user_id,
            'fields': 'bdate, sex, city'
        })
        user = res[0]
        city_id = user.get('city', {}).get('id')
        age = None
        birth_date = user.get('bdate', '')
        if len(birth_date.split('.')) == 3:
            birth_year = int(birth_date.split('.')[2])
            age = datetime.now().year - birth_year
        return {
            'id': user['id'],
            'first_name': user.get('first_name'),
            'last_name': user.get('last_name'),
            'sex': user.get('sex'),
            'city_id': city_id,
            'age': age
        }
    except Exception as e:
        print(f"Ошибка получения инфо: {e}")
        return None


def search_users(vk_user_session, city_id, age, sex):
    """Поиск людей в диапазоне +-3 года."""
    search_sex = 1 if sex == 2 else 2
    age_from = age - 3
    age_to = age + 3
    try:
        res = vk_user_session.method('users.search', {
            'count': 100,
            'city': city_id,
            'sex': search_sex,
            'age_from': age_from,
            'age_to': age_to,
            'has_photo': 1,
            'fields': 'is_closed'
        })
        users = []
        for item in res.get('items', []):
            if not item.get('is_closed'):
                users.append({
                    'id': item['id'],
                    'first_name': item['first_name'],
                    'last_name': item['last_name'],
                    'profile_link': f"https://vk.com/id{item['id']}"
                })
        return users
    except Exception as e:
        print(f"Ошибка поиска: {e}")
        return []


def get_top_photos(vk_user_session, user_id):
    """Топ-3 фото. Возвращает список или пустой список, если фото < 3."""
    try:
        res = vk_user_session.method('photos.get', {
            'owner_id': user_id,
            'album_id': 'profile',
            'extended': 1
        })
        items = res.get('items', [])
        if len(items) >= 3:
            # Сортируем по лайкам
            sorted_p = sorted(items, key=lambda x: x['likes']['count'], reverse=True)
            return [f"photo{p['owner_id']}_{p['id']}" for p in sorted_p[:3]]
    except Exception as e:
        print(f"Ошибка фото: {e}")
    return []


def create_main_keyboard():
    """Инлайн-клавиатура"""
    kb = VkKeyboard(inline=True)
    kb.add_button('Дальше ➡️', color=VkKeyboardColor.PRIMARY)
    kb.add_button('❤️ В избранное', color=VkKeyboardColor.POSITIVE)
    kb.add_line()
    kb.add_button('Показать избранное 📜', color=VkKeyboardColor.SECONDARY)
    return kb


def create_start_keyboard():
    """Стартовая клавиатура (обычная, под полем ввода)."""
    kb = VkKeyboard(one_time=True)
    kb.add_button('Начать поиск', color=VkKeyboardColor.POSITIVE)
    return kb
