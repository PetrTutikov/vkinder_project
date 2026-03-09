import json
import os


def get_tokens():
    if os.path.exists('config.json'):
        with open('config.json', 'r', encoding='utf-8') as f:
            tokens = json.load(f)
            return tokens['group_token'], tokens['user_token']

    print("Первый запуск! Введите токены.")
    g_token = input("Токен группы: ")
    u_token = input("Токен пользователя: ")

    tokens = {"group_token": g_token, "user_token": u_token}

    with open('config.json', 'w', encoding='utf-8') as f:
        json.dump(tokens, f, indent=4)

    return g_token, u_token