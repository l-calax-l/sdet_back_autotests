import json

import allure
from config import settings

def update_post(api_client, post_id: int, update_data: dict) -> int:
    """
    Обновляет заголовок поста через API.
    """
    with allure.step(f"Обновление заголовка поста"):

        #update_data = {"title": new_title}
        response = api_client.put(
            f"{settings.api_endpoint}/posts/{post_id}",
            json=update_data
        )

        # assert response.status_code == 200, \
        #     f"Ошибка при обновлении. Статус: {response.status_code}"

        allure.attach(
            json.dumps(update_data, indent=2, ensure_ascii=False),
            name="Updated Fields",
            attachment_type=allure.attachment_type.JSON
        )

        return response.status_code


def delete_post(api_client, post_id: int, force: bool = True) -> int:
    """
    Удаляет пост через API.
    """
    with allure.step(f"Удаление поста через API (force={force})"):

        params = {"force": "true"} if force else {}
        response = api_client.delete(
            f"{settings.api_endpoint}/posts/{post_id}",
            params=params
        )
        response_data = response.json()

        if response_data.get('id') or response_data.get('status'):
            minimal_data = {
                "post_id": response_data.get("id"),
                "status": response_data.get("status"),
                "deleted": response_data.get("deleted", True)
            }

            allure.attach(
                json.dumps(minimal_data, indent=2, ensure_ascii=False),
                name="Delete Response",
                attachment_type=allure.attachment_type.JSON
            )
        else:
            allure.attach(
                f"HTTP {response.status_code}: Resource already deleted",
                name="Delete Response",
                attachment_type=allure.attachment_type.TEXT
            )

        return response.status_code


def verify_post_status_in_db(db_connection, post_id: int, expected_status: str):
    """
    Проверяет статус поста в БД.
    """
    with allure.step(f"Проверка статуса поста в БД (ожидается: '{expected_status}')"):
        sql = f"SELECT post_status FROM {settings.table_posts} WHERE ID = %s"
        result = execute_db_query(db_connection, sql, (post_id,))

        if result is None:
            raise AssertionError(f"Пост с ID {post_id} не найден в БД!")

        assert result['post_status'] == expected_status, \
            f"Статус не совпадает! Ожидалось: '{expected_status}', в БД: '{result['post_status']}'"

        allure.attach(
            json.dumps(result, indent=2, ensure_ascii=False),
            name=f"Post Status: {result['post_status']}",
            attachment_type=allure.attachment_type.JSON
        )

        return result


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
