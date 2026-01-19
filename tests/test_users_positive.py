import json

import allure

from config import settings
from utils.helpers import execute_db_query


@allure.title("TC-007: Создание пользователя через API")
@allure.description(
    "Проверяем, что пользователь создаётся через API и правильно записывается в БД"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Users")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc007_create_user_and_verify_in_db(
    api_client, db_connection, create_test_user
):

    with allure.step("Подготовка тестовых данных"):
        user_data = {
            "username": "testuser_sdet_001",
            "email": "testuser001@example.com",
            "password": "Test123!Secure",
            "first_name": "Test",
            "last_name": "User",
            "roles": ["subscriber"],
        }

    user_id = create_test_user(**user_data)

    with allure.step("Проверка записи пользователя в БД"):
        sql = f"""
        SELECT ID, user_login, user_email, user_nicename 
        FROM {settings.table_users} 
        WHERE ID = %s
        """
        result = execute_db_query(db_connection, sql, (user_id,))

        assert result is not None, f"Пользователь с ID {user_id} не найден в БД"

        assert (
            result["user_login"] == user_data["username"]
        ), f"Логин не совпадает. Ожидалось: '{user_data['username']}', в БД: '{result['user_login']}'"

        assert (
            result["user_email"] == user_data["email"]
        ), f"Email не совпадает. Ожидалось: '{user_data['email']}', в БД: '{result['user_email']}'"

        allure.attach(
            json.dumps(result, indent=2, ensure_ascii=False),
            name="DB User Record",
            attachment_type=allure.attachment_type.JSON,
        )

    with allure.step("Проверка роли пользователя в БД"):
        sql = f"""
        SELECT meta_value 
        FROM {settings.table_usermeta} 
        WHERE user_id = %s AND meta_key = 'wp_capabilities'
        """
        result = execute_db_query(db_connection, sql, (user_id,))

        assert result is not None, "Роль не найдена в wp_usermeta"

        capabilities = result["meta_value"]
        assert (
            "subscriber" in capabilities
        ), f"Роль 'subscriber' не найдена в capabilities: {capabilities}"

        allure.attach(
            str(capabilities),
            name="User Capabilities",
            attachment_type=allure.attachment_type.TEXT,
        )


@allure.title("TC-008: Редактирование профиля пользователя")
@allure.description(
    "Проверяем, что данные пользователя обновляются через API и отражаются в БД"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Users")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc008_update_user_and_verify_in_db(
    api_client, db_connection, create_test_user
):

    with allure.step("Создание тестового пользователя"):
        user_id = create_test_user(
            username="testuser_tc008",
            email="original@example.com",
            password="Test123!",
            first_name="Original",
            last_name="Name",
        )

    with allure.step("Обновление профиля через API"):
        update_data = {
            "first_name": "UpdatedFirstName",
            "last_name": "UpdatedLastName",
            "email": "newemail001@example.com",
        }

        response = api_client.post(
            f"{settings.api_endpoint}/users/{user_id}", json=update_data
        )

        assert (
            response.status_code == 200
        ), f"Ожидался статус 200 (успешное обновление), получен {response.status_code}"

    with allure.step("Проверка обновления email в БД"):
        sql = f"SELECT user_email FROM {settings.table_users} WHERE ID = %s"
        result = execute_db_query(db_connection, sql, (user_id,))

        assert (
            result["user_email"] == update_data["email"]
        ), f"Email не обновился. Ожидалось: '{update_data['email']}', в БД: '{result['user_email']}'"

        allure.attach(
            json.dumps(result, indent=2, ensure_ascii=False),
            name="DB Updated Email",
            attachment_type=allure.attachment_type.JSON,
        )

    with allure.step("Проверка мета-данных в БД"):
        sql = f"""
        SELECT meta_key, meta_value 
        FROM {settings.table_usermeta} 
        WHERE user_id = %s AND meta_key IN ('first_name', 'last_name')
        """
        results = execute_db_query(db_connection, sql, (user_id,), fetch_one=False)

        meta_dict = {row["meta_key"]: row["meta_value"] for row in results}

        assert (
            meta_dict.get("first_name") == update_data["first_name"]
        ), f"first_name не обновился. Ожидалось: '{update_data['first_name']}', в БД: '{meta_dict.get('first_name')}'"

        assert (
            meta_dict.get("last_name") == update_data["last_name"]
        ), f"last_name не обновился. Ожидалось: '{update_data['last_name']}', в БД: '{meta_dict.get('last_name')}'"

        allure.attach(
            json.dumps(meta_dict, indent=2, ensure_ascii=False),
            name="DB User Meta",
            attachment_type=allure.attachment_type.JSON,
        )


@allure.title("TC-009: Удаление пользователя через API")
@allure.description("Проверяем, что пользователь удаляется через API и исчезает из БД")
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Users")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc009_delete_user_and_verify_in_db(
    api_client, db_connection, create_test_user
):

    with allure.step("Создание тестового пользователя"):
        user_id = create_test_user(
            username="testuser_delete_tc009",
            email="delete@example.com",
            password="Test123!",
        )

    with allure.step("Удаление пользователя через API"):
        response = api_client.delete(
            f"{settings.api_endpoint}/users/{user_id}",
            params={"force": "true", "reassign": "1"},
        )

        assert (
            response.status_code == 200
        ), f"Ожидался статус 200 при удалении, получен {response.status_code}"

        allure.attach(
            str(response.status_code),
            name="Delete Status Code",
            attachment_type=allure.attachment_type.TEXT,
        )

    with allure.step("Проверка удаления из БД"):
        sql = f"SELECT ID FROM {settings.table_users} WHERE ID = %s"
        result = execute_db_query(db_connection, sql, (user_id,))

        assert (
            result is None
        ), f"Пользователь с ID {user_id} должен быть удалён, но он всё ещё в БД!"

        allure.attach(
            "User deleted from database" if result is None else str(result),
            name="DB Verification",
            attachment_type=allure.attachment_type.TEXT,
        )
