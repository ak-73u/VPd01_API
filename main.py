"""Главный модуль с консольным меню для работы с HTTP-запросами и странами."""

import json

from colorama import Fore, Style, init

from country_info import show_country_info
from http_client import get

init(autoreset=True)

DOG_API_URL = "https://dog.ceo/api/breeds/image/random"


def show_menu() -> None:
    """Выводит пункты главного меню."""
    print()
    print(f"{Fore.CYAN}{Style.BRIGHT}{'=' * 45}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{Style.BRIGHT}              ГЛАВНОЕ МЕНЮ{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'=' * 45}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}1{Style.RESET_ALL} — Выполнить GET-запрос по URL")
    print(f"{Fore.YELLOW}2{Style.RESET_ALL} — Узнать информацию о стране")
    print(f"{Fore.YELLOW}3{Style.RESET_ALL} — Получить фото случайной собаки")
    print(f"{Fore.YELLOW}0{Style.RESET_ALL} — Выход из программы")


def handle_get_request() -> None:
    """Запрашивает URL, выполняет GET-запрос и выводит ответ в формате JSON."""
    url = input("Введите URL: ").strip()
    if not url:
        print(f"{Fore.RED}Ошибка: URL не может быть пустым.")
        return

    try:
        response = get(url)
    except RuntimeError as exc:
        print(f"{Fore.RED}{exc}")
        return

    print(f"{Fore.GREEN}Ответ сервера:")
    print(json.dumps(response, indent=2, ensure_ascii=False))


def handle_country_info() -> None:
    """Запрашивает название страны на английском и показывает информацию о ней."""
    country = input("Введите название страны на английском: ").strip()
    if not country:
        print(f"{Fore.RED}Ошибка: название страны не может быть пустым.")
        return

    show_country_info(country)


def handle_random_dog() -> None:
    """Получает данные о случайной собаке и выводит ссылку на фото и статус."""
    try:
        response = get(DOG_API_URL)
    except RuntimeError as exc:
        print(f"{Fore.RED}{exc}")
        return

    if not isinstance(response, dict):
        print(f"{Fore.RED}Ошибка: получен неожиданный формат ответа.")
        return

    message = response.get("message") or "Нет данных"
    status = response.get("status") or "Нет данных"

    print(f"{Fore.GREEN}Статус: {Style.RESET_ALL}{status}")
    print(f"{Fore.GREEN}Ссылка на фото: {Style.RESET_ALL}{Fore.BLUE}{message}")


def main() -> None:
    """Запускает бесконечный цикл главного меню."""
    while True:
        show_menu()

        try:
            choice = input("Выберите пункт меню: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{Fore.YELLOW}Выход из программы.")
            break

        if choice == "1":
            handle_get_request()
        elif choice == "2":
            handle_country_info()
        elif choice == "3":
            handle_random_dog()
        elif choice == "0":
            print(f"{Fore.YELLOW}Выход из программы. До свидания!")
            break
        else:
            print(f"{Fore.RED}Неверный пункт меню. Попробуйте снова.")


if __name__ == "__main__":
    main()
