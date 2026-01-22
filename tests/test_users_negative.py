import allure
import pytest

from api.endpoints import APIEndpoints
from api.response_parser import ResponseParser
from db.queries import SQLQueries
from utils.allure_helpers import (attach_api_response, attach_count_check,
                                  attach_db_result, attach_validation_result)


@allure.title("TC-010: Создание пользователя БЕЗ прав")
@allure.description(
    "Проверяем, что subscriber (без прав) не может создавать пользователей"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Users")
@allure.story("Authorization")
@allure.tag("negative", "security", "authorization")
def test_tc10_create_user_without_privileges(db_client, unauthorized_client):

    user_data = {
        "username": "hacker_user_001",
        "email": "hacker@example.com",
        "password": "Hack123!",
        "roles": ["administrator"],
    }

    with allure.step("Отправить POST запрос на /wp/v2/users БЕЗ прав администратора"):
        response = unauthorized_client.post(APIEndpoints.USERS, json_data=user_data)
        attach_api_response(response, expected_status=401)

        assert (
            response.status_code == 401
        ), f"Ожидался статус 401, получен {response.status_code}"

    with allure.step(
        "Проверить код ошибки 'не разрешено создавать новых пользователей'"
    ):
        error_code = ResponseParser.get_error_code(response)

        attach_validation_result(
            field="error_code",
            expected="rest_cannot_create_user",
            actual=error_code,
            passed=("cannot_create" in error_code.lower()),
        )

        assert (
            "rest_cannot_create_user" in error_code.lower()
        ), f"Сообщение должно содержать 'rest_cannot_create_user', получено: '{error_code}'"

    with allure.step("Проверить, что пользователь НЕ создан в БД"):
        result = db_client.execute_query(
            SQLQueries.GET_USER_BY_EMAIL, (user_data["email"],)
        )

        attach_db_result(result=result, name="User Check in DB")

        assert (
            result is None
        ), f"Пользователь '{user_data['username']}' НЕ должен был быть создан в БД"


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
def test_tc11_create_user_with_duplicate_email(
    users_client, db_client, create_test_user
):

    duplicate_email = "duplicate@example.com"
    first_username = "duplicatetest_001"

    with allure.step("Создать первого пользователя"):
        first_user_id = create_test_user(
            username=first_username, email=duplicate_email, password="Test123!Secure"
        )
        assert first_user_id is not None, "Не удалось создать первого пользователя"

    second_username = "duplicatetest_002"
    with allure.step("Попытаться создать второго пользователя с дублирующимся email"):
        response = users_client.create_user(
            username=second_username,
            email=duplicate_email,
            password="Test123!Secure",
            return_response=True,
        )

    with allure.step("Проверить HTTP Status: 400/409/422"):
        attach_api_response(response, expected_status=409)

        assert response.status_code in [
            400,
            409,
            422,
        ], f"Ожидался статус 400/409/422, получен {response.status_code}"

    with allure.step("Проверить, что в БД только 1 пользователь с этим email"):
        result = db_client.execute_query(
            SQLQueries.COUNT_USERS_BY_EMAIL, (duplicate_email,)
        )

        attach_count_check(
            entity=f"users with email '{duplicate_email}'",
            expected_count=1,
            actual_count=result["user_count"],
        )

        assert (
            result["user_count"] == 1
        ), f"Ожидался только 1 пользователь с email '{duplicate_email}', найдено: {result['user_count']}"
