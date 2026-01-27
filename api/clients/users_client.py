import allure
import requests
from typing import Optional
from api.base_client import BaseAPIClient
from api.endpoints import APIEndpoints


class UsersClient(BaseAPIClient):
    """Клиент для управления пользователями WordPress"""

    @allure.step("Создание пользователя (POST /users)")
    def create_user(
        self,
        username: str,
        email: str,
        password: str,
        roles: Optional[list[str]] = None,
        **kwargs
    ) -> requests.Response:
        if roles is None:
            roles = ["subscriber"]

        payload = {
            "username": username,
            "email": email,
            "password": password,
            "roles": roles,
        }
        payload.update(kwargs)

        return self.post(APIEndpoints.USERS, json=payload)

    @allure.step("Обновление пользователя (PUT /users/{user_id})")
    def update_user(self, user_id: int, update_data: dict) -> requests.Response:
        endpoint = APIEndpoints.user_by_id(user_id)
        return self.put(endpoint, json=update_data)

    @allure.step("Получение информации о пользователе (GET /users/{user_id})")
    def get_user(self, user_id: int) -> requests.Response:
        endpoint = APIEndpoints.user_by_id(user_id)
        return self.get(endpoint)

    @allure.step("Удаление пользователя (DELETE /users/{user_id})")
    def delete_user(
        self, user_id: int, reassign: int = 1, force: bool = True
    ) -> requests.Response:
        endpoint = APIEndpoints.user_by_id(user_id)
        params = {"force": "true" if force else "false", "reassign": str(reassign)}
        return self.delete(endpoint, params=params)
