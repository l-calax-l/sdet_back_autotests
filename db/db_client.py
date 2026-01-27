import logging
from typing import Any, Optional, Union

import allure
import pymysql

logger = logging.getLogger(__name__)


class DBClient:
    """Клиент для выполнения SQL запросов к WordPress БД"""

    def __init__(self, connection: pymysql.Connection):
        self.connection = connection

    @staticmethod
    def _attach_to_allure(name: str, content: Any):
        """
        Универсальный метод для прикрепления данных к Allure.
        Если это словарь/список — форматирует как JSON, иначе как текст.
        """

        formatted_content = str(content)
        attachment_type = allure.attachment_type.TEXT

        allure.attach(formatted_content, name=name, attachment_type=attachment_type)

    def _execute(self, query: str, params: tuple = None) -> Any:
        """
        Внутренний метод: выполняет cursor.execute и аттачит данные.
        """

        query_info = f"Query:\n{query}"
        if params:
            query_info += f"\n\nParams:\n{params}"

        self._attach_to_allure("SQL Request", query_info)

        cursor = self.connection.cursor()
        cursor.execute(query, params)
        return cursor

    def execute_query(
        self, query: str, params: tuple = None, fetch_one: bool = True
    ) -> Optional[Union[dict, list[dict]]]:
        """Выполняет SELECT запрос"""

        with allure.step(f"SELECT запрос к БД"):
            cursor = self._execute(query, params)

            if fetch_one:
                result = cursor.fetchone()
            else:
                result = cursor.fetchall()

            return result

    def execute_insert(self, query: str, params: tuple = None) -> int:
        """Выполняет INSERT запрос"""

        with allure.step("INSERT запрос к БД"):
            cursor = self._execute(query, params)
            self.connection.commit()

            created_id = cursor.lastrowid
            logger.info(f"Inserted ID: {created_id}")
            self._attach_to_allure("Inserted ID", created_id)

            return created_id
