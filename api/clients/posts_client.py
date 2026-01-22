import allure
from typing import Optional

from api.base_client import BaseAPIClient
from api.endpoints import APIEndpoints
from api.response_parser import ResponseParser


class PostsClient(BaseAPIClient):
    """Клиент для управления постами WordPress"""

    def create_post(
            self,
            title: str,
            content: str,
            status: str = "publish"
    ) -> Optional[int]:
        """
        Создаёт пост через WordPress REST API.
        """
        with allure.step(f"API: Создание поста '{title}'"):
            post_data = {
                "title": title,
                "content": content,
                "status": status
            }

            response = self.post(APIEndpoints.POSTS, json_data=post_data)

            if ResponseParser.is_success(response):
                post_id = ResponseParser.get_id(response)
                allure.attach(
                    f"Post ID: {post_id}\nStatus: {status}",
                    name="Post Created",
                    attachment_type=allure.attachment_type.TEXT
                )
                return post_id
            else:
                error_code = ResponseParser.get_error_code(response)
                error_msg = ResponseParser.get_error_message(response)
                allure.attach(
                    f"Error Code: {error_code}\nMessage: {error_msg}",
                    name="Creation Failed",
                    attachment_type=allure.attachment_type.TEXT
                )
                return None

    def update_post(self, post_id: int, update_data: dict) -> int:
        """
        Обновляет пост.
        """
        with allure.step(f"API: Обновление поста ID={post_id}"):
            endpoint = APIEndpoints.post_by_id(post_id)
            response = self.put(endpoint, json_data=update_data)
            return response.status_code

    def delete_post(self, post_id: int, force: bool = True) -> int:
        """
        Удаляет пост.
        """
        action = "полное удаление" if force else "в корзину"
        with allure.step(f"API: Удаление поста ID={post_id} ({action})"):
            endpoint = APIEndpoints.post_by_id(post_id)
            params = {"force": "true"} if force else {}
            response = self.delete(endpoint, params=params)
            return response.status_code

    def get_post(self, post_id: int) -> dict:
        """
        Получает данные поста.
        """
        endpoint = APIEndpoints.post_by_id(post_id)
        response = self.get(endpoint)
        return ResponseParser.get_full_response(response)
