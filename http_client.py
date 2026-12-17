"""Модуль для выполнения HTTP-запросов через библиотеку requests."""

import requests

DEFAULT_HEADERS: dict[str, str] = {"User-Agent": "Mozilla/5.0"}


def get(url: str, params: dict | None = None, timeout: int = 10) -> dict | list:
    """Выполняет GET-запрос и возвращает разобранный JSON-ответ.

    Args:
        url: Адрес, на который отправляется запрос.
        params: Параметры строки запроса (query string).
        timeout: Максимальное время ожидания ответа в секундах.

    Returns:
        Ответ сервера, преобразованный из JSON в словарь или список.

    Raises:
        RuntimeError: Если запрос не удался или сервер вернул ошибочный статус.
    """
    try:
        response = requests.get(
            url,
            params=params,
            headers=DEFAULT_HEADERS,
            timeout=timeout,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        raise RuntimeError(
            f"Не удалось выполнить GET-запрос к {url}: {exc}"
        ) from exc


def post(url: str, json_data: dict | None = None, timeout: int = 10) -> dict | list:
    """Выполняет POST-запрос с JSON-телом и возвращает разобранный JSON-ответ.

    Args:
        url: Адрес, на который отправляется запрос.
        json_data: Данные, которые нужно отправить в теле запроса в формате JSON.
        timeout: Максимальное время ожидания ответа в секундах.

    Returns:
        Ответ сервера, преобразованный из JSON в словарь или список.

    Raises:
        RuntimeError: Если запрос не удался или сервер вернул ошибочный статус.
    """
    try:
        response = requests.post(
            url,
            json=json_data,
            headers=DEFAULT_HEADERS,
            timeout=timeout,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        raise RuntimeError(
            f"Не удалось выполнить POST-запрос к {url}: {exc}"
        ) from exc
