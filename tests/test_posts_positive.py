import allure

from db.queries import SQLQueries
from utils.allure_helpers import (
    attach_db_result,
    attach_validation_result,
    attach_test_data,
)


@allure.title("TC-001: Создание поста через API")
@allure.description(
    "Проверяем, что пост создаётся через API и правильно записывается в БД"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc001_create_post_and_verify_in_db(posts_client, db_client, create_test_post):

    title = "Тестовый пост SDET TC001"
    content = "Это тестовый контент, созданный с помощью API"
    status = "publish"

    with allure.step("Отправить POST запрос на /wp/v2/posts"):
        post_id = create_test_post(title=title, content=content, status=status)

        assert post_id is not None, \
            "Не удалось создать пост через API"

    with allure.step("Проверить корректность данных поста в БД"):
        result = db_client.execute_query(SQLQueries.GET_POST_BY_ID, (post_id,))

        attach_db_result(
            result=result,
            expected_values={
                "post_title": title,
                "post_status": status
            },
            name="DB Record Verification"
        )

        assert result is not None, \
            f"Пост ID={post_id} не найден в таблице wp_posts"

        attach_validation_result(
            field="post_title",
            expected=title,
            actual=result["post_title"]
        )

        assert result["post_title"] == title, \
            f"Заголовок не совпадает. Ожидалось: '{title}', в БД: '{result['post_title']}'"

        assert content in result["post_content"], \
            f"Контент не найден в БД. Ожидалось: '{content}'"

        attach_validation_result(
            field="post_status",
            expected=status,
            actual=result["post_status"]
        )

        assert result["post_status"] == status, \
            f"Статус не совпадает. Ожидалось: '{status}', в БД: '{result['post_status']}'"

        assert result["post_author"] > 0, \
            f"Автор не установлен. ID автора: {result['post_author']}"


@allure.title("TC-002: Редактирование заголовка поста")
@allure.description(
    "Проверяем, что заголовок поста обновляется через API и отражается в БД"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc02_update_post_title_and_verify_in_db(posts_client, db_client, create_test_post):

    original_title = "Original Title TC002"
    original_content = "Original Content TC002"

    with allure.step("Создать пост через API"):
        post_id = create_test_post(title=original_title, content=original_content)

    new_title = "SDET Обновленный тестовый пост TC002"

    attach_test_data({"title": new_title}, name="Update Data")

    with allure.step(f"Отправить PUT запрос на /wp/v2/posts/{post_id}"):
        status_code = posts_client.update_post(post_id, {"title": new_title})

        attach_validation_result(
            field="status_code",
            expected=200,
            actual=status_code
        )

        assert status_code == 200, \
            f"Ожидался статус 200 OK, получен {status_code}"

    with allure.step("Проверить корректность данных поста в БД"):
        result = db_client.execute_query(SQLQueries.GET_POST_TITLE, (post_id,))

        attach_db_result(
            result=result,
            expected_values={"post_title": new_title},
            name="Updated Post Title"
        )

        assert result is not None, \
            f"Пост ID={post_id} не найден в БД"

        attach_validation_result(
            field="post_title",
            expected=new_title,
            actual=result["post_title"]
        )

        assert result["post_title"] == new_title, \
            f"Заголовок не обновился. Ожидалось: '{new_title}', в БД: '{result['post_title']}'"


@allure.title("TC-003: Удаление поста через API")
@allure.description(
    "Проверяем, что пост удаляется через API и переходит в статус 'trash' в БД"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc03_delete_post_and_verify_trash_status_in_db(posts_client, db_client, create_test_post):

    with allure.step("Создать пост через API"):
        post_id = create_test_post(
            title="Пост для удаления TC003",
            content="Этот пост будет удалён"
        )

    with allure.step(f"Отправить DELETE запрос на /wp/v2/posts/{post_id}"):
        status_code = posts_client.delete_post(post_id, force=False)

        attach_validation_result(
            field="status_code",
            expected=200,
            actual=status_code
        )

        assert status_code == 200, \
            f"Ожидался статус 200 OK, получен {status_code}"

    with allure.step("Проверить корректность данных поста в БД"):
        result = db_client.execute_query(SQLQueries.GET_POST_STATUS, (post_id,))

        attach_db_result(
            result=result,
            expected_values={"post_status": "trash"},
            name="Post Status After Delete"
        )

        assert result is not None, \
            f"Пост ID={post_id} не найден в БД"

        attach_validation_result(
            field="post_status",
            expected="trash",
            actual=result["post_status"]
        )

        assert result["post_status"] == "trash", \
            f"Ожидался статус 'trash', в БД: '{result['post_status']}'"

