import json
import os

# Имя файла с настройками
CONFIG_FILE = 'config.json'


def get_tokens():
    """Загружает токены из файла или просит ввести их вручную."""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                tokens = json.load(f)
                return tokens['group_token'], tokens['user_token']
        except (json.JSONDecodeError, KeyError):
            # Убрали 'as e', чтобы PyCharm не ругался на лишнюю переменную
            print("Файл настроек поврежден. Введите токены заново.")

    print("Нужно ввести токены для работы программы.")
    g_token = input("Токен группы: ")
    u_token = input("Токен пользователя: ")

    tokens = {
        "group_token": g_token,
        "user_token": u_token
    }

    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(tokens, f, indent=4)

    return g_token, u_token
