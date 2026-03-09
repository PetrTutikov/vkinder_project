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

        # Считаем возраст
        age = None
        bdate = user.get('bdate', '')
        if len(bdate.split('.')) == 3:
            birth_year = int(bdate.split('.')[2])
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
    """Поиск людей по городу, возрасту и полу"""
    search_sex = 1 if sex == 2 else 2  # ищем противоположный пол

    try:
        res = vk_user_session.method('users.search', {
            'count': 50,
            'city': city_id,
            'sex': search_sex,
            'age_from': age,
            'age_to': age,
            'has_photo': 1
        })

        users = []
        for item in res.get('items', []):
            if not item.get('is_closed'):  # только открытые профили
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
    """Получаем 3 популярных фото по лайкам"""
    try:
        res = vk_user_session.method('photos.get', {
            'owner_id': user_id,
            'album_id': 'profile',
            'extended': 1
        })
        if res.get('items'):
            # Сортируем по лайкам
            sorted_p = sorted(res['items'], key=lambda x: x['likes']['count'], reverse=True)
            return [f"photo{p['owner_id']}_{p['id']}" for p in sorted_p[:3]]
    except Exception as e:
        print(f"Ошибка фото: {e}")
    return []


def create_main_keyboard():
    kb = VkKeyboard(one_time=False)
    kb.add_button('Дальше ➡️', color=VkKeyboardColor.PRIMARY)
    kb.add_button('❤️ В избранное', color=VkKeyboardColor.POSITIVE)
    kb.add_line()
    kb.add_button('Показать избранное 📜', color=VkKeyboardColor.SECONDARY)
    return kb


def create_start_keyboard():
    kb = VkKeyboard(one_time=True)
    kb.add_button('Начать поиск', color=VkKeyboardColor.POSITIVE)
    return kb