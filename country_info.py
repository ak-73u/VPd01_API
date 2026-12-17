"""Модуль для получения и цветного вывода информации о стране."""

import sys
from urllib.parse import quote

from colorama import Fore, Style, init

from http_client import get

init(autoreset=True)

API_URL = "https://www.apicountries.com/name"
NOT_AVAILABLE = "Нет данных"


def _as_dict(value: object) -> dict:
    """Возвращает значение как словарь или пустой словарь, если это не словарь."""
    return value if isinstance(value, dict) else {}


def _safe_text(value: object) -> str:
    """Готовит текст к выводу, заменяя символы, недоступные кодировке консоли."""
    text = str(value)
    encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    try:
        return text.encode(encoding, errors="replace").decode(encoding)
    except (LookupError, UnicodeError):
        return text


def _format_number(value: object) -> str:
    """Форматирует число с разделением разрядов пробелами."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        return f"{value:,}".replace(",", " ")
    return NOT_AVAILABLE


def _as_text(value: object) -> str:
    """Возвращает непустую строку или значение «Нет данных»."""
    if isinstance(value, str) and value.strip():
        return value.strip()
    return NOT_AVAILABLE


def _first_text(value: object) -> str:
    """Возвращает первый непустой текст из строки, списка или словаря."""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list):
        for item in value:
            text = _first_text(item)
            if text:
                return text
        return ""
    if isinstance(value, dict):
        for item in value.values():
            text = _first_text(item)
            if text:
                return text
    return ""


def _format_text_list(value: object) -> str:
    """Форматирует строку или список строк через запятую."""
    if isinstance(value, str):
        return value.strip() or NOT_AVAILABLE
    if isinstance(value, list):
        items = [str(item).strip() for item in value if str(item).strip()]
        return ", ".join(dict.fromkeys(items)) or NOT_AVAILABLE
    return NOT_AVAILABLE


def _extract_name(value: object) -> str:
    """Извлекает название страны из строки или словаря."""
    if isinstance(value, str):
        return value.strip() or NOT_AVAILABLE
    name = _as_dict(value)
    for key in ("common", "official", "name"):
        candidate = name.get(key)
        if isinstance(candidate, str) and candidate.strip():
            return candidate.strip()
    return NOT_AVAILABLE


def _extract_official_name(value: object) -> str:
    """Извлекает официальное название страны, если оно передано словарём."""
    official = _as_dict(value).get("official")
    if isinstance(official, str) and official.strip():
        return official.strip()
    return ""


def _format_capital(value: object) -> str:
    """Форматирует столицу, переданную строкой или списком."""
    if isinstance(value, str):
        return value.strip() or NOT_AVAILABLE
    if isinstance(value, list):
        capitals = [str(item).strip() for item in value if str(item).strip()]
        return ", ".join(capitals) or NOT_AVAILABLE
    return NOT_AVAILABLE


def _format_languages(value: object) -> str:
    """Форматирует языки, переданные списком словарей или словарём."""
    languages: list[str] = []
    if isinstance(value, list):
        for item in value:
            if isinstance(item, dict):
                name = item.get("name")
                if isinstance(name, str) and name.strip():
                    languages.append(name.strip())
            elif isinstance(item, str) and item.strip():
                languages.append(item.strip())
    elif isinstance(value, dict):
        for item in value.values():
            if isinstance(item, str) and item.strip():
                languages.append(item.strip())
            else:
                name = _as_dict(item).get("name")
                if isinstance(name, str) and name.strip():
                    languages.append(name.strip())
    return ", ".join(dict.fromkeys(languages)) or NOT_AVAILABLE


def _format_currencies(value: object) -> str:
    """Форматирует валюты, переданные списком словарей или словарём."""
    currencies: list[str] = []
    if isinstance(value, list):
        for item in value:
            if isinstance(item, str) and item.strip():
                currencies.append(item.strip())
                continue
            info = _as_dict(item)
            name = info.get("name")
            name_text = name.strip() if isinstance(name, str) and name.strip() else NOT_AVAILABLE
            details = [str(detail) for detail in (info.get("code"), info.get("symbol")) if detail]
            currencies.append(
                f"{name_text} ({', '.join(details)})" if details else name_text
            )
    elif isinstance(value, dict):
        for code, item in value.items():
            info = _as_dict(item)
            name = info.get("name")
            name_text = name.strip() if isinstance(name, str) and name.strip() else NOT_AVAILABLE
            symbol = info.get("symbol") or "—"
            currencies.append(f"{name_text} ({code}, {symbol})")
    return ", ".join(dict.fromkeys(currencies)) or NOT_AVAILABLE


def _extract_flag_url(data: dict) -> str:
    """Возвращает ссылку на флаг из поля flags или символ из поля flag."""
    flags = _as_dict(data.get("flags"))
    for key in ("png", "svg"):
        candidate = flags.get(key)
        if isinstance(candidate, str) and candidate.strip():
            return candidate.strip()
    flag = data.get("flag")
    if isinstance(flag, str) and flag.strip():
        return flag.strip()
    return NOT_AVAILABLE


def _extract_error(value: object) -> str:
    """Извлекает текст ошибки из словаря с полем errors или message."""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list):
        messages = [_extract_error(item) for item in value]
        return "; ".join(message for message in messages if message)
    if isinstance(value, dict):
        for key in ("errors", "message", "error"):
            if key in value:
                message = _extract_error(value[key])
                if message:
                    return message
    return ""


def _print_field(label: str, value: object) -> None:
    """Выводит строку с названием поля и его значением."""
    print(
        f"{Fore.YELLOW}{label}: {Style.RESET_ALL}"
        f"{Fore.WHITE}{_safe_text(value)}{Style.RESET_ALL}"
    )


def show_country_info(country: str) -> None:
    """Запрашивает данные о стране и выводит их в консоль в цветном виде.

    Args:
        country: Название страны для поиска (например, "Russia").
    """
    url = f"{API_URL}/{quote(country)}"

    try:
        result = get(url)
    except RuntimeError as exc:
        print(f"{Fore.RED}{exc}")
        return

    if isinstance(result, dict):
        error_text = _extract_error(result)
        if error_text:
            print(f"{Fore.RED}{_safe_text(error_text)}")
        else:
            print(f"{Fore.RED}Не удалось найти информацию о стране «{country}».")
        return

    if not isinstance(result, list) or not result:
        print(f"{Fore.RED}Не удалось найти информацию о стране «{country}».")
        return

    if not isinstance(result[0], dict):
        print(f"{Fore.RED}Получены некорректные данные о стране «{country}».")
        return

    data = result[0]

    name_value = data.get("name")
    name = _extract_name(name_value)
    official_name = _extract_official_name(name_value)

    native_name = _first_text(data.get("nativeName")) or NOT_AVAILABLE
    alt_spellings = _format_text_list(data.get("altSpellings"))

    capital = _format_capital(data.get("capital"))

    region = _as_text(data.get("region"))
    subregion = _as_text(data.get("subregion"))

    population = _format_number(data.get("population"))

    area_value = _format_number(data.get("area"))
    area = f"{area_value} кв. км" if area_value != NOT_AVAILABLE else NOT_AVAILABLE

    languages = _format_languages(data.get("languages"))
    currencies = _format_currencies(data.get("currencies"))

    flag_url = _extract_flag_url(data)

    print()
    print(f"{Fore.CYAN}{Style.BRIGHT}Информация о стране{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'=' * 40}{Style.RESET_ALL}")
    _print_field("Название", name)
    if official_name:
        _print_field("Официальное название", official_name)
    _print_field("Местное название", native_name)
    _print_field("Альтернативные названия", alt_spellings)
    _print_field("Столица", capital)
    _print_field("Регион", region)
    _print_field("Субрегион", subregion)
    _print_field("Население", population)
    _print_field("Площадь", area)
    _print_field("Языки", languages)
    _print_field("Валюта", currencies)
    print(
        f"{Fore.YELLOW}Ссылка на флаг: {Style.RESET_ALL}"
        f"{Fore.BLUE}{_safe_text(flag_url)}{Style.RESET_ALL}"
    )
