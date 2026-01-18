import json

import allure
from config import settings

def update_post_title(api_client, post_id: int, new_title: str) -> int:
    """
    Обновляет заголовок поста через API.
    """
    with allure.step(f"Обновление заголовка поста"):

        update_data = {"title": new_title}
        response = api_client.put(
            f"{settings.api_endpoint}/posts/{post_id}",
            json=update_data
        )

        assert response.status_code == 200, \
            f"Ошибка при обновлении. Статус: {response.status_code}"

        minimal_data = {
            "post_id": response.json().get("id"),
            "title": response.json().get("title"),
        }

        allure.attach(
            json.dumps(minimal_data, indent=2, ensure_ascii=False),
            name="Update Response",
            attachment_type=allure.attachment_type.JSON
        )

        return response.status_code


def delete_post(api_client, post_id: int, force: bool = True) -> int:
    """
    Удаляет пост через API.
    """
    with allure.step(f"Удаление поста через API"):

        params = {"force": "true"} if force else {}
        response = api_client.delete(
            f"{settings.api_endpoint}/posts/{post_id}",
            params=params
        )

        assert response.status_code == 200, \
            f"Ошибка при удалении. Статус: {response.status_code}"

        minimal_data = {
            "post_id": response.json().get("id"),
            "status": response.json().get("status"),
            "deleted": response.json().get("deleted", True)
        }

        allure.attach(
            json.dumps(minimal_data, indent=2, ensure_ascii=False),
            name="Delete Response",
            attachment_type=allure.attachment_type.JSON
        )

        return response.status_code


def execute_db_query(db_connection, query: str, params: tuple = None, fetch_one: bool = True):
    """
    Универсальная функция для выполнения SQL запросов.

    Args:
        db_connection: Подключение к БД
        query: SQL запрос
        params: Параметры для запроса (tuple)
        fetch_one: True - fetchone(), False - fetchall()
    """
    with db_connection.cursor() as cursor:
        cursor.execute(query, params)

        if fetch_one:
            return cursor.fetchone()
        else:
            return cursor.fetchall()
