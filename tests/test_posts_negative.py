import allure

from api.endpoints import APIEndpoints
from api.response_parser import ResponseParser
from db.queries import SQLQueries
from utils.allure_helpers import (
    attach_api_response,
    attach_db_result,
    attach_validation_result,
    attach_count_check,
    attach_test_data,
)


@allure.title("TC-004: Создание поста через API без авторизации")
@allure.description(
    "Проверяем, что API возвращает 401 и пост не создаётся в БД без авторизации"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("Security")
@allure.tag("negative", "api", "authorization")
def test_tc04_create_post_without_authorization(db_client, unauthorized_client):
    post_data = {
        "title": "Unauthorized Post",
        "content": "Should not be created",
        "status": "publish",
    }

    attach_test_data(post_data, name="Unauthorized Post Data")

    with allure.step("Отправить POST запрос БЕЗ заголовка Authorization"):
        response = unauthorized_client.post(APIEndpoints.POSTS, json_data=post_data)

        attach_api_response(response, expected_status=401)

        assert response.status_code == 401, \
            f"Ожидался статус 401 Unauthorized, получен {response.status_code}"

        error_code = ResponseParser.get_error_code(response)

        attach_validation_result(
            field="error_code",
            expected="rest_cannot_create",
            actual=error_code,
            passed=("rest_cannot_create" in error_code)
        )

        assert "rest_cannot_create" in error_code, \
            f"Ожидался код ошибки 'rest_cannot_create', получено: '{error_code}'"

    with allure.step("Проверить, что пост НЕ создан в БД"):
        result = db_client.execute_query(
            SQLQueries.COUNT_POSTS_BY_TITLE,
            (post_data["title"],)
        )

        attach_count_check(
            entity=f"posts with title '{post_data['title']}'",
            expected_count=0,
            actual_count=result["post_count"]
        )

        assert result["post_count"] == 0, \
            f"Пост НЕ должен был быть создан! Найдено записей: {result['post_count']}"


@allure.title("TC-005: Обновление поста с невалидным статусом")
@allure.description(
    "Проверяем, что API возвращает 4xx и пост не создаётся в БД c невалидным статусом"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("Validation")
@allure.tag("negative", "api", "validation")
def test_tc05_update_post_with_invalid_status(posts_client, db_client, create_test_post):

    with allure.step("Создать пост через API"):
        post_id = create_test_post(
            title="Post TC005",
            content="Content for validation test"
        )

    invalid_status = "invalid_status_xyz"

    attach_test_data({"status": invalid_status}, name="Invalid Update Data")

    with allure.step(f"Отправить PUT запрос с невалидным статусом '{invalid_status}'"):
        status_code = posts_client.update_post(post_id, {"status": invalid_status})

    with allure.step("Проверить HTTP Status: 400 или 422"):
        attach_validation_result(
            field="status_code",
            expected="400 or 422",
            actual=status_code,
            passed=(status_code in [400, 422])
        )

        assert status_code in [400, 422], \
            f"Ожидался статус 400 или 422, получен {status_code}"

    with allure.step("Проверить, что post_status остался 'publish' в БД"):
        result = db_client.execute_query(SQLQueries.GET_POST_STATUS, (post_id,))

        attach_db_result(
            result=result,
            expected_values={"post_status": "publish"},
            name="Post Status After Invalid Update"
        )

        assert result is not None, \
            f"Пост ID={post_id} не найден в БД"

        assert result["post_status"] == "publish", \
            f"Статус должен остаться 'publish', в БД: '{result['post_status']}'"


@allure.title("TC-006: Двойное удаление поста")
@allure.description(
    "Проверяем идемпотентность DELETE - повторное удаление не должно вызывать ошибок"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("Idempotency")
@allure.tag("negative", "api", "idempotency")
def test_tc06_double_delete_post(posts_client, db_client, create_test_post):
    with allure.step("Шаг 1a: Создать пост через API"):
        post_id = create_test_post(
            title="Post for Double Delete TC006",
            content="This post will be deleted twice"
        )

    with allure.step("Шаг 1b: Первое удаление - DELETE запрос"):
        status_code_1 = posts_client.delete_post(post_id, force=False)

        attach_validation_result(
            field="first_delete_status",
            expected=200,
            actual=status_code_1,
            name="First DELETE Response"
        )

        assert status_code_1 == 200, \
            f"Ожидался статус 200 OK, получен {status_code_1}"

    with allure.step("Шаг 1c: Проверка в БД после первого удаления"):
        result = db_client.execute_query(SQLQueries.GET_POST_STATUS, (post_id,))

        attach_db_result(
            result=result,
            expected_values={"post_status": "trash"},
            name="Status After First Delete"
        )

        assert result is not None and result["post_status"] == "trash", \
            f"Ожидался статус 'trash', в БД: '{result['post_status'] if result else None}'"

    with allure.step("Шаг 2a: Второе удаление - DELETE запрос на уже удалённый пост"):
        status_code_2 = posts_client.delete_post(post_id, force=False)

        passed = status_code_2 in [200, 404, 410]

        attach_validation_result(
            field="second_delete_status",
            expected="200, 404, or 410",
            actual=status_code_2,
            passed=passed,
            name="Second DELETE Response"
        )

        assert passed, \
            f"Ожидался статус 200/404/410, получен {status_code_2}"

    with allure.step("Шаг 2b: Проверить ответ второго DELETE"):
        result = db_client.execute_query(SQLQueries.GET_POST_STATUS, (post_id,))

        attach_db_result(
            result=result,
            expected_values={"post_status": "trash"},
            name="Final Status Check"
        )

        assert result is not None, \
            f"Пост ID={post_id} не должен быть удалён физически из БД"

        assert result["post_status"] == "trash", \
            f"Статус должен остаться 'trash', в БД: '{result['post_status']}'"
