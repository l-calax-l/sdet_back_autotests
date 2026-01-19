import json

import allure

from config import settings
from utils.helpers import (
    delete_post,
    execute_db_query,
    update_post,
    verify_post_status_in_db,
)


@allure.title("TC-001: Создание поста через API")
@allure.description(
    "Проверяем, что пост создаётся через API и правильно записывается в БД"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc001_create_post_and_verify_in_db(
    api_client, db_connection, create_test_post
):

    with allure.step("Подготовка тестовых данных"):
        post_data = {
            "title": "SDET Тестовый пост TC001",
            "content": "Это тестовый контент, созданный через API",
            "status": "publish",
        }

    post_id = create_test_post(**post_data)

    with allure.step("Проверка записи в БД"):
        sql = f"""
        SELECT ID, post_title, post_content, post_status, post_author 
        FROM {settings.table_posts}  
        WHERE ID = %s AND post_type = 'post'
        """
        result = execute_db_query(db_connection, sql, (post_id,))

        assert result is not None, f"Пост с ID {post_id} не найден в БД"
        assert (
            result["post_title"] == post_data["title"]
        ), f"Заголовок не совпадает. Ожидалось: '{post_data['title']}', в БД: '{result['post_title']}'"
        assert post_data["content"] in result["post_content"], "Контент не найден в БД"
        assert (
            result["post_status"] == "publish"
        ), f"Статус должен быть 'publish', в БД: '{result['post_status']}'"
        assert (
            result["post_author"] > 0
        ), f"Автор не установлен, ID: {result['post_author']}"

        allure.attach(
            json.dumps(result, indent=2, ensure_ascii=False),
            name="DB Record",
            attachment_type=allure.attachment_type.JSON,
        )


@allure.title("TC-002: Редактирование заголовка поста")
@allure.description(
    "Проверяем, что заголовок поста обновляется через API и отражается в БД"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc002_update_post_and_verify_in_db(
    api_client, db_connection, create_test_post
):

    post_id = create_test_post("Original Title", "Original Content")

    new_title = "SDET Обновленный тестовый пост TC002"
    update_data = {"title": new_title}
    status_code = update_post(api_client, post_id, update_data)

    assert (
        status_code == 200
    ), f"Ожидался статус 200 (успешное обновление), получен {status_code}"

    with allure.step("Проверка обновления в БД"):
        sql = f"SELECT post_title FROM {settings.table_posts} WHERE ID = %s"
        result = execute_db_query(db_connection, sql, (post_id,))

        assert (
            result["post_title"] == new_title
        ), f"Заголовок не обновился. Ожидалось: '{new_title}', в БД: '{result['post_title']}'"

        allure.attach(
            json.dumps(result, indent=2, ensure_ascii=False),
            name="DB Updated Title",
            attachment_type=allure.attachment_type.JSON,
        )


@allure.title("TC-003: Удаление поста через API")
@allure.description(
    "Проверяем, что пост удаляется через API и переходит в статус 'trash' в БД"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc003_delete_post_and_verify_in_db(
    api_client, db_connection, create_test_post
):

    post_id = create_test_post("Пост для удаления", "Будет удален")

    status_code = delete_post(api_client, post_id, force=False)
    assert (
        status_code == 200
    ), f"Ожидался статус 200 (успешное удаление), получен {status_code}"

    result = verify_post_status_in_db(db_connection, post_id, "trash")
    assert (
        result["post_status"] == "trash"
    ), f"Статус не совпадает! Ожидалось: 'trash', в БД: '{result['post_status']}'"
