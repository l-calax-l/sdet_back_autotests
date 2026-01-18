import json
import pytest
import requests
import allure
import pymysql
from requests.auth import HTTPBasicAuth
from config import settings
import logging

logger = logging.getLogger(__name__)


def pytest_configure(config):
    """Настройка логирования перед запуском тестов"""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.FileHandler("tests.log", encoding="utf-8")],
    )


@pytest.fixture(scope="session")
def api_client():
    """HTTP клиент с авторизацией для WordPress API"""
    session = requests.Session()
    session.auth = HTTPBasicAuth(settings.wp_api_user, settings.wp_api_pass)
    session.headers.update({"Content-Type": "application/json"})
    return session


@pytest.fixture(scope="session")
def unauthorized_client():
    """
    HTTP клиент БЕЗ авторизации для негативных тестов.
    """
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json"})
    return session


@pytest.fixture(scope="function")
def db_connection():
    """Подключение к базе данных MySQL"""
    connection = pymysql.connect(
        **settings.db_connection_params, cursorclass=pymysql.cursors.DictCursor
    )
    yield connection
    connection.close()


@pytest.fixture(scope="function")
def create_test_post(api_client):
    """
    Создаёт посты и автоматически их удаляет после теста.
    С интеграцией Allure и логированием.
    """
    post_ids = []

    def _create_post(title="Test Post", content="Test Content", status="publish"):
        """Создаёт пост через API"""
        with allure.step(f"Создание поста через API: '{title}'"):
            try:

                response = api_client.post(
                    f"{settings.api_endpoint}/posts",
                    json={"title": title, "content": content, "status": status},
                )

                if response.status_code == 201:
                    post_id = response.json()["id"]
                    post_ids.append(post_id)
                    test_data = {
                        "post_id": post_id,
                        "title": title,
                        "content": content,
                        "status": status,
                    }
                    logger.info(f"Пост создан: {post_id}")
                    allure.attach(
                        json.dumps(test_data, indent=2, ensure_ascii=False),
                        name="Created Post Data",
                        attachment_type=allure.attachment_type.JSON,
                    )
                    return post_id
                else:
                    logger.error(
                        f"X_Ошибка при создании поста. Статус: {response.status_code}"
                    )
                    return None

            except Exception as e:
                logger.exception(f"X_Исключение при создании поста: {e}")
                return None

    yield _create_post

    with allure.step(f"Удаление {len(post_ids)} тестовых постов"):

        for post_id in post_ids:
            try:
                response = api_client.delete(
                    f"{settings.api_endpoint}/posts/{post_id}", params={"force": "true"}
                )

                if response.status_code == 200:
                    logger.info(f"__Пост {post_id} успешно удален")
                else:
                    logger.warning(
                        f"⚠ Пост {post_id} не удален. Статус: {response.status_code}"
                    )

            except Exception as e:
                logger.warning(f"⚠ Ошибка при удалении поста {post_id}: {e}")

        logger.info(f"__Очистка завершена")
