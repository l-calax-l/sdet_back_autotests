from typing import Optional

import allure
import pymysql


class DBClient:
    """Клиент для выполнения SQL запросов к WordPress БД"""

    def __init__(self, connection: pymysql.Connection):
        self.connection = connection

    def execute_query(
        self, query: str, params: tuple = None, fetch_one: bool = True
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
