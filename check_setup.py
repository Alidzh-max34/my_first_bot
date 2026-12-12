import sys
from pathlib import Path

from dotenv import dotenv_values


BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"


def main() -> int:
    print("\nПРОВЕРКА ПРОЕКТА")
    print("=" * 45)
    print(f"Папка проекта: {BASE_DIR}")
    print(f"Файл .env найден: {'ДА' if ENV_FILE.is_file() else 'НЕТ'}")

    if not ENV_FILE.is_file():
        print("\nОШИБКА: рядом с bot.py нет файла .env")
        return 1

    values = dotenv_values(ENV_FILE, encoding="utf-8")
    token = (values.get("TOKEN") or "").strip()

    print(f"Ключ TOKEN найден: {'ДА' if 'TOKEN' in values else 'НЕТ'}")
    print(f"Токен заполнен: {'ДА' if token and token != 'PASTE_TOKEN_HERE' else 'НЕТ'}")

    if "TOKEN" not in values:
        visible_keys = ", ".join(repr(key) for key in values) or "ключей нет"
        print(f"Найденные названия переменных: {visible_keys}")
        print("Проверьте, что слово TOKEN набрано английскими буквами.")
        return 1

    if not token or token == "PASTE_TOKEN_HERE":
        print("Откройте .env и вставьте токен после TOKEN=")
        return 1

    correct_start = ":" in token and token.split(":", 1)[0].isdigit()
    print(f"Начало токена имеет верный формат: {'ДА' if correct_start else 'НЕТ'}")
    print(f"Длина токена: {len(token)} символов")

    if correct_start:
        print("\nГОТОВО: файл .env читается правильно.")
        print("Теперь можно запускать START_BOT.bat")
        return 0
    else:
        print("\nОШИБКА: токен скопирован не полностью или содержит лишние символы.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
