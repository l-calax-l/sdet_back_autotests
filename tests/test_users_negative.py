import json

import allure
import pytest
import requests
from requests.auth import HTTPBasicAuth

from config import settings
from utils.helpers import execute_db_query


@allure.title("TC-010: Создание пользователя БЕЗ прав")
@allure.description("Проверяем, что subscriber не может создавать пользователей")
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Users")
@allure.story("Authorization")
@allure.tag("negative", "security", "authorization")
def test_tc010_create_user_without_permissions(
    api_client, db_connection, create_test_user
):

    with allure.step("Создание пользователя с ролью subscriber"):
        subscriber_username = "subscriber_user_tc010"
        subscriber_password = "Test123!Secure"

        subscriber_id = create_test_user(
            username=subscriber_username,
            email="subscriber@example.com",
            password=subscriber_password,
            roles=["subscriber"],
        )

    with allure.step("Создание клиента с авторизацией под subscriber"):
        subscriber_client = requests.Session()
        subscriber_client.auth = HTTPBasicAuth(subscriber_username, subscriber_password)
        subscriber_client.headers.update({"Content-Type": "application/json"})

    with allure.step("Попытка создать админа от имени subscriber"):
        hacker_data = {
            "username": "hacker_user_001",
            "email": "hacker@example.com",
            "password": "Hack123!",
            "roles": ["administrator"],
        }

        response = subscriber_client.post(
            f"{settings.api_endpoint}/users", json=hacker_data
        )

        assert (
            response.status_code == 403
        ), f"Ожидался статус 403 Forbidden, получен {response.status_code}"

        error_data = response.json()
        error_code = error_data.get("code", "").lower()

        assert (
            "rest_cannot_create_user" in error_code
        ), f"Ожидалось сообщение 'not allowed', получено: {error_data}"

        allure.attach(
            json.dumps(error_data, indent=2, ensure_ascii=False),
            name="API Authorization Error",
            attachment_type=allure.attachment_type.JSON,
        )

    with allure.step("Проверка, что пользователь НЕ создан в БД"):
        sql = f"SELECT user_login FROM {settings.table_users} WHERE user_login = %s"
        result = execute_db_query(db_connection, sql, (hacker_data["username"],))

        assert (
            result is None
        ), f"Пользователь '{hacker_data['username']}' НЕ должен был быть создан!"

        allure.attach(
            "User not created - Security check passed",
            name="DB Verification",
            attachment_type=allure.attachment_type.TEXT,
        )


@allure.title("TC-011: Создание пользователя с дублирующимся email")
@allure.description(
    "Проверяем, что API не позволяет создать пользователя с существующим email"
)
@allure.severity(allure.severity_level.NORMAL)
@allure.feature("Users")
@allure.story("Validation")
@allure.tag("negative", "validation", "constraint")
@pytest.mark.xfail(
    reason="Баг: API возвращает 500 вместо 4xx при создании пользователя с существующим email"
)
def test_tc011_create_user_duplicate_email(api_client, db_connection, create_test_user):

    duplicate_email = "duplicate@example.com"

    with allure.step("Создание первого пользователя"):
        user1_id = create_test_user(
            username="duplicatetest_001",
            email=duplicate_email,
            password="Test123!Secure",
        )

    with allure.step("Попытка создать второго пользователя с тем же email"):
        user2_data = {
            "username": "duplicatetest_002",
            "email": duplicate_email,
            "password": "Test123!Secure",
        }

        response = api_client.post(f"{settings.api_endpoint}/users", json=user2_data)

        assert response.status_code in [
            400,
            409,
            422,
        ], f"Ожидался статус 4xx, получен {response.status_code}"

        error_data = response.json()
        error_code = error_data.get("code", "").lower()

        assert (
            "existing_user_email" in error_code
        ), f"Ожидалось сообщение 'existing_user_email', получено: {error_data}"

        allure.attach(
            json.dumps(error_data, indent=2, ensure_ascii=False),
            name="API Validation Error",
            attachment_type=allure.attachment_type.JSON,
        )

    with allure.step("Проверка уникальности email в БД"):
        sql = f"""
        SELECT COUNT(*) as user_count 
        FROM {settings.table_users} 
        WHERE user_email = %s
        """
        result = execute_db_query(db_connection, sql, (duplicate_email,))

        assert (
            result["user_count"] == 1
        ), f"Должен быть только 1 пользователь с email '{duplicate_email}', найдено: {result['user_count']}"

        allure.attach(
            f"Users with email '{duplicate_email}': {result['user_count']}",
            name="DB Email Uniqueness Check",
            attachment_type=allure.attachment_type.TEXT,
        )
