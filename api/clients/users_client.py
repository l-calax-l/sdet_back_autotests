from typing import Optional

import allure
import requests

from api.base_client import BaseAPIClient
from api.endpoints import APIEndpoints
from api.response_parser import ResponseParser


class UsersClient(BaseAPIClient):
    """Клиент для управления пользователями WordPress"""

    def create_user(
        self,
        username: str,
        email: str,
        password: str,
        first_name: str = "",
        last_name: str = "",
        roles: Optional[list[str]] = None,
        return_response: bool = False,
    ) -> Optional[int] | requests.Response:
        """
        Создаёт пользователя через WordPress REST API.
        """
        if roles is None:
            roles = ["subscriber"]

        user_data = {
            "username": username,
            "email": email,
            "password": password,
            "first_name": first_name,
            "last_name": last_name,
            "roles": roles,
        }

        response = self.post(APIEndpoints.USERS, json_data=user_data)

        if return_response:
            return response

        if ResponseParser.is_success(response):
            user_id = ResponseParser.get_id(response)
            allure.attach(
                f"User ID: {user_id}\nRoles: {roles}",
                name="User Created",
                attachment_type=allure.attachment_type.TEXT,
            )
            return user_id
        else:
            error_code = ResponseParser.get_error_code(response)
            error_msg = ResponseParser.get_error_message(response)
            allure.attach(
                f"Error Code: {error_code}\nMessage: {error_msg}",
                name="Creation Failed",
                attachment_type=allure.attachment_type.TEXT,
            )
            return None

    def update_user(self, user_id: int, update_data: dict) -> int:
        """
        Обновляет данные пользователя.
        """
        with allure.step(f"API: Обновление пользователя ID={user_id}"):
            endpoint = APIEndpoints.user_by_id(user_id)
            response = self.post(endpoint, json_data=update_data)
            return response.status_code

    def delete_user(self, user_id: int, reassign: int = 1, force: bool = False) -> int:
        """
        Удаляет пользователя.
        """
        with allure.step(f"API: Удаление пользователя ID={user_id}"):
            endpoint = APIEndpoints.user_by_id(user_id)
            params = {"force": "true" if force else "false", "reassign": str(reassign)}
            response = self.delete(endpoint, params=params)
            return response.status_code

    def get_user(self, user_id: int) -> dict:
        """Получает данные пользователя"""
        endpoint = APIEndpoints.user_by_id(user_id)
        response = self.get(endpoint)
        return ResponseParser.get_full_response(response)
