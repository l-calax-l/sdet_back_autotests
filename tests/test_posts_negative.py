import json

import allure

from config import settings
from utils.helpers import (
    delete_post,
    execute_db_query,
    update_post,
    verify_post_status_in_db,
)


@allure.title("TC-004: Создание поста через API без авторизации")
@allure.description(
    "Проверяем, что API возвращает 401 и пост не создаётся в БД без авторизации"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("Security")
@allure.tag("negative", "api", "authorization")
def test_tc004_create_unauthorized_post(db_connection, unauthorized_client):

    with allure.step("Подготовка тестовых данных"):
        post_data = {
            "title": "SDET Тестовый пост не авторизированного пользователя TC004",
            "content": "Это тестовый контент, созданный через API",
            "status": "publish",
        }
        allure.attach(
            json.dumps(post_data, indent=2, ensure_ascii=False),
            name="Post Data",
            attachment_type=allure.attachment_type.JSON,
        )
    with allure.step("Попытка создать пост БЕЗ авторизации"):
        response = unauthorized_client.post(
            f"{settings.api_endpoint}/posts", json=post_data
        )

        assert (
            response.status_code == 401
        ), f"Ожидался 401 Unauthorized, получен {response.status_code}"

        error_data = response.json()
        error_code = error_data.get("code", "").lower()
        assert (
            "rest_cannot_create" in error_code
        ), f"Ожидалось сообщение об ошибке авторизации, получено: {error_data}"

        allure.attach(
            json.dumps(error_data, indent=2, ensure_ascii=False),
            name="API Error Response",
            attachment_type=allure.attachment_type.JSON,
        )

    with allure.step("Проверка, что пост НЕ создан в БД"):
        sql = f"""
                SELECT COUNT(*) as post_count 
                FROM {settings.table_posts} 
                WHERE post_title = %s
                """
        result = execute_db_query(db_connection, sql, (post_data["title"],))

        assert (
            result["post_count"] == 0
        ), f"Пост '{post_data['title']}' НЕ должен был быть создан! Найдено записей: {result['post_count']}"

        allure.attach(
            f"Постов с заголовком '{post_data['title']}': {result['post_count']}",
            name="DB Verification - No Records",
            attachment_type=allure.attachment_type.TEXT,
        )


@allure.title("TC-005: Обновление поста с невалидным статусом")
@allure.description(
    "Проверяем, что API возвращает 4xx и пост не создаётся в БД c невалидным статусом"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("Validation")
@allure.tag("negative", "api", "validation")
def test_tc005_update_post_invalid_status(db_connection, create_test_post, api_client):

    post_id = create_test_post()
    with allure.step("Попытка обновить статус на невалидное значение"):
        invalid_status = "invalid_status_xyz_12345"
        update_data = {"status": invalid_status}
        status_code = update_post(api_client, post_id, update_data)

        assert status_code in [
            400,
            422,
        ], f"Ожидался статус 400/422 (ошибка валидации), получен {status_code}"

    result = verify_post_status_in_db(db_connection, post_id, "publish")
    assert (
        result["post_status"] == "publish"
    ), f"Статус не совпадает! Ожидалось: 'publish', в БД: '{result['post_status']}'"


@allure.title("TC-006: Двойное удаление поста")
@allure.description(
    "Проверяем идемпотентность DELETE - повторное удаление не должно вызывать ошибок"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("Idempotency")
@allure.tag("negative", "api", "idempotency")
def test_tc006_double_delete_post(db_connection, create_test_post, api_client):
    post_id = create_test_post()
    with allure.step("Первое удаление поста"):
        status_code = delete_post(api_client, post_id, force=False)

        assert status_code == 200, f"Ошибка при удалении. Статус: {status_code}"

    result = verify_post_status_in_db(db_connection, post_id, "trash")

    assert (
        result["post_status"] == "trash"
    ), f"Статус не совпадает! Ожидалось: 'trash', в БД: '{result['post_status']}'"

    with allure.step("Второе удаление (попытка удалить уже удалённый пост)"):
        status_code = delete_post(api_client, post_id, force=False)

        assert status_code in [
            200,
            404,
            410,
        ], f"Ожидался статус 200/404/410 при повторном удалении, получен {status_code}"

    result = verify_post_status_in_db(db_connection, post_id, "trash")

    assert (
        result["post_status"] == "trash"
    ), f"Статус не совпадает! Ожидалось: 'trash', в БД: '{result['post_status']}'"
