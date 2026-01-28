import re

import allure
from faker import Faker

from utils.allure_helpers import (attach_api_response, attach_count_check,
                                  attach_validation_result)

fake = Faker()


@allure.title("TC-01: Получение опубликованного поста по ID")
@allure.description("Проверка получения данных поста, созданного напрямую в БД")
@allure.feature("Get Data")
@allure.story("Positive Scenarios")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("positive", "api", "database")
def test_tc01_get_post_by_id(posts_client, create_post_sql):

    post_id, title, content = create_post_sql(status="publish")

    with allure.step(f"Запросить пост {post_id} через API"):
        response = posts_client.get_post(post_id)
        attach_api_response(response, expected_status=200)

    with allure.step("Проверить соответствие данных API и БД"):
        assert (
            response.status_code == 200
        ), f"Ожидался статус 200, получен {response.status_code}"

        data = response.json()
        rendered_content = data["content"]["rendered"]
        clean_api_content = re.sub(r"<[^>]+>", "", rendered_content)

        attach_validation_result("ID", post_id, data["id"])
        attach_validation_result("Title", title, data["title"]["rendered"])
        attach_validation_result("Status", "publish", data["status"])

        assert data["id"] == post_id, "ID поста не совпадает"
        assert data["title"]["rendered"] == title, "Заголовок не совпадает"
        assert data["status"] == "publish", "Статус не совпадает"
        assert (
            content.strip() in clean_api_content.strip()
        ), "Контент не совпадает"


@allure.title("TC-02: Поиск постов по ключевому слову")
@allure.description(
    "Проверка поиска постов по частичному совпадению в заголовке/контенте"
)
@allure.feature("Get Data")
@allure.story("Positive Scenarios")
@allure.severity(allure.severity_level.NORMAL)
@allure.tag("positive", "api")
def test_tc02_search_posts(posts_client, create_post_sql):
    unique_keyword = f"Key_{fake.word()}_{fake.random_int()}"

    with allure.step(f"SQL запросы для создания постов"):
        create_post_sql(title=f"Post with {unique_keyword}", status="publish")
        create_post_sql(
            content=f"Content with {unique_keyword} inside", status="publish"
        )
        create_post_sql(title="Irrelevant Post", status="publish")

    with allure.step(f"Поиск постов по ключевому слову '{unique_keyword}'"):
        response = posts_client.get_all_posts(params={"search": unique_keyword})
        attach_api_response(response, expected_status=200)

    with allure.step("Проверить результаты поиска"):
        assert (
            response.status_code == 200
        ), f"Ожидался статус 200, получен {response.status_code}"

        data = response.json()

        assert len(data) >= 2, f"Ожидалось минимум 2 поста, найдено {len(data)}"


@allure.title("TC-03: Фильтрация постов по статусу (publish, draft)")
@allure.feature("Get Data")
@allure.story("Positive Scenarios")
@allure.severity(allure.severity_level.NORMAL)
@allure.tag("positive", "api")
def test_tc03_filter_posts_by_status(posts_client, create_post_sql):
    marker = fake.word()

    with allure.step(f"SQL запросы для создания постов"):
        create_post_sql(title=f"Pub_{marker}", status="publish")
        create_post_sql(title=f"Draft_{marker}", status="draft")
        create_post_sql(title=f"Priv_{marker}", status="private")

    with allure.step("Запросить посты со статусами publish и draft"):
        response = posts_client.get_all_posts(
            params={"status": "publish, draft", "search": marker}
        )
        attach_api_response(response, expected_status=200)

    with allure.step("Проверить статусы полученных постов"):
        data = response.json()
        statuses = [p["status"] for p in data]

        assert "publish" in statuses, "Пост со статусом 'publish' не найден"
        assert "draft" in statuses, "Пост со статусом 'draft' не найден"
        assert "private" not in statuses, "Приватный пост не должен был вернуться"


@allure.title("TC-04: Пагинация постов")
@allure.description("Проверка получения списка постов с пагинацией")
@allure.feature("Get Data")
@allure.story("Positive Scenarios")
@allure.severity(allure.severity_level.NORMAL)
@allure.tag("positive", "api")
def test_tc04_pagination(posts_client, create_post_sql):
    unique_marker = f"PageTest_{fake.random_int()}"
    with allure.step(f"SQL запросы для создания постов"):
        for i in range(15):
            create_post_sql(title=f"{i} Post {unique_marker} ", status="publish")

    with allure.step("Запросить 2-ю страницу (по 5 штук)"):
        params = {"per_page": 5, "page": 2, "search": unique_marker}
        response = posts_client.get_all_posts(params=params)
        attach_api_response(response, expected_status=200)

    with allure.step("Проверить заголовки пагинации и количество"):
        data = response.json()

        attach_count_check(
            entity="Posts on Page 2", expected_count=5, actual_count=len(data)
        )

        total_posts = int(response.headers.get("X-WP-Total", 0))
        total_pages = int(response.headers.get("X-WP-TotalPages", 0))

        assert len(data) == 5
        assert total_posts >= 15
        assert total_pages >= 3


@allure.title("TC-05: Получение пользователя по ID")
@allure.description("Проверка получения данных о пользователе по ID")
@allure.feature("Get Data")
@allure.story("Positive Scenarios")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("positive", "api", "database")
def test_tc05_get_user_by_id(users_client, create_user_sql):
    user_id, username, email = create_user_sql()

    with allure.step(f"Запросить юзера {user_id} через API"):
        response = users_client.get_user(user_id)
        attach_api_response(response, expected_status=200)

    with allure.step("Проверить данные пользователя"):
        assert (
            response.status_code == 200
        ), f"Ожидался статус 200, получен {response.status_code}"
        data = response.json()

        attach_validation_result("User ID", user_id, data["id"])
        attach_validation_result("Slug/Username", username, data["slug"])

        assert data["id"] == user_id
        assert data["slug"] == username
