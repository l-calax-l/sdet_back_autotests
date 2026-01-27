from typing import Optional

import requests


class ResponseParser:
    """Парсер JSON-ответов от WordPress API"""

    @staticmethod
    def get_id(response: requests.Response) -> Optional[int]:
        """
        Извлекает ID из ответа создания/обновления.
        """
        try:
            return response.json().get("id")
        except (ValueError, requests.exceptions.JSONDecodeError):
            return None

    @staticmethod
    def get_error_code(response: requests.Response) -> str:
        """
        Извлекает код ошибки из ответа.
        """
        try:
            return response.json().get("code", "").lower()
        except (ValueError, requests.exceptions.JSONDecodeError):
            return ""

    @staticmethod
    def get_error_message(response: requests.Response) -> str:
        """Извлекает текст ошибки"""
        try:
            return response.json().get("message", "")
        except (ValueError, requests.exceptions.JSONDecodeError):
            return ""

    @staticmethod
    def get_status(response: requests.Response) -> Optional[str]:
        """Извлекает статус (publish, draft, trash)"""
        try:
            return response.json().get("status")
        except (ValueError, requests.exceptions.JSONDecodeError):
            return None

    @staticmethod
    def is_success(response: requests.Response) -> bool:
        """Проверка на успешный статус (2xx)"""
        return 200 <= response.status_code < 300

    @staticmethod
    def get_full_response(response: requests.Response) -> dict:
        """Возвращает полный JSON ответ"""
        try:
            return response.json()
        except (ValueError, requests.exceptions.JSONDecodeError):
            return {}
