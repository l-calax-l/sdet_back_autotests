import allure
import pymysql
from typing import Optional


class DBClient:
    """Клиент для выполнения SQL запросов к WordPress БД"""

    def __init__(self, connection: pymysql.Connection):
        self.connection = connection

    def execute_query(
            self,
            query: str,
            params: tuple = None,
            fetch_one: bool = True
    ) -> Optional[dict | list[dict]]:
        """
        Выполняет SQL запрос с параметрами.
        Args:
            query: SQL запрос
            params: Параметры для подстановки
            fetch_one: True - вернуть одну запись, False - все записи
        """
        with self.connection.cursor() as cursor:
            cursor.execute(query, params)

            if fetch_one:
                return cursor.fetchone()
            else:
                return cursor.fetchall()

    def get_post_by_id(self, post_id: int) -> Optional[dict]:
        """Получает пост по ID"""
        from db.queries import SQLQueries

        with allure.step(f"DB: Получение поста ID={post_id}"):
            result = self.execute_query(SQLQueries.GET_POST_BY_ID, (post_id,))

            if result:
                allure.attach(
                    f"Title: {result['post_title']}\nStatus: {result['post_status']}",
                    name="DB Post Record",
                    attachment_type=allure.attachment_type.TEXT
                )
            return result

    def get_user_by_id(self, user_id: int) -> Optional[dict]:
        """Получает пользователя по ID"""
        from db.queries import SQLQueries

        with allure.step(f"DB: Получение пользователя ID={user_id}"):
            result = self.execute_query(SQLQueries.GET_USER_BY_ID, (user_id,))

            if result:
                allure.attach(
                    f"Login: {result['user_login']}\nEmail: {result['user_email']}",
                    name="DB User Record",
                    attachment_type=allure.attachment_type.TEXT
                )
            return result
