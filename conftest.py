import logging

import allure
import pymysql
import pytest
import requests
from requests.auth import HTTPBasicAuth

from api.base_client import BaseAPIClient
from api.clients.posts_client import PostsClient
from api.clients.users_client import UsersClient
from config import settings
from db.db_client import DBClient

logger = logging.getLogger(__name__)


def pytest_configure(config):
    """Настройка логирования перед запуском тестов"""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.FileHandler("tests.log", encoding="utf-8")],
    )


@pytest.fixture(scope="session")
def api_session():
    """
    HTTP сессия с авторизацией для WordPress API.
    Используется внутри api_client.
    """
    session = requests.Session()
    session.auth = HTTPBasicAuth(settings.wp_api_user, settings.wp_api_pass)
    session.headers.update({"Content-Type": "application/json"})
    return session


@pytest.fixture(scope="session")
def api_client(api_session):
    """
    Базовый API клиент с авторизацией.
    Редко используется напрямую - лучше posts_client/users_client.
    """
    return BaseAPIClient(api_session, settings.api_endpoint)


@pytest.fixture(scope="session")
def unauthorized_session():
    """
    HTTP сессия БЕЗ авторизации для негативных тестов.
    """
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json"})
    return session


@pytest.fixture(scope="session")
def unauthorized_client(unauthorized_session):
    """
    API клиент БЕЗ авторизации для тестирования безопасности.
    """
    return BaseAPIClient(unauthorized_session, settings.api_endpoint)


@pytest.fixture(scope="session")
def posts_client(api_session):
    """
    Клиент для работы с WordPress Posts.
    Основная фикстура для тестов постов.
    """
    return PostsClient(api_session, settings.api_endpoint)


@pytest.fixture(scope="session")
def users_client(api_session):
    """
    Клиент для работы с WordPress Users.
    Основная фикстура для тестов пользователей.
    """
    return UsersClient(api_session, settings.api_endpoint)


@pytest.fixture(scope="function")
def db_connection():
    """
    Подключение к MySQL базе данных WordPress.
    Автоматически закрывается после теста.
    """
    connection = pymysql.connect(
        **settings.db_connection_params, cursorclass=pymysql.cursors.DictCursor
    )
    yield connection
    connection.close()


@pytest.fixture(scope="function")
def db_client(db_connection):
    """
    Клиент для работы с БД WordPress.
    Предоставляет удобные методы для SQL запросов.
    """
    return DBClient(db_connection)


@pytest.fixture(scope="function")
def create_test_post(posts_client):
    """
    Создание тестовых постов с автоматической очисткой.
    """
    created_post_ids = []

    def _create_post(title="Test Post", content="Test Content", status="publish"):
        """
        Создаёт пост через API и сохраняет ID для последующей очистки.
        """
        with allure.step(f"Создание тестового поста: '{title}'"):
            new_post_id = posts_client.create_post(title, content, status)

            if new_post_id:
                created_post_ids.append(new_post_id)
                logger.info(f"✅ Тестовый пост создан: ID={new_post_id}")
            else:
                logger.error(f"❌ Не удалось создать пост '{title}'")

            return new_post_id

    yield _create_post

    if created_post_ids:
        with allure.step(f"Очистка: удаление {len(created_post_ids)} тестовых постов"):
            for post_id in created_post_ids:
                try:
                    status_code = posts_client.delete_post(post_id, force=True)
                    if status_code == 200:
                        logger.info(f"✅ Пост {post_id} удалён")
                    else:
                        logger.warning(
                            f"⚠️ Пост {post_id} не удалён (статус {status_code})"
                        )
                except Exception as e:
                    logger.warning(f"⚠️ Ошибка при удалении поста {post_id}: {e}")


@pytest.fixture(scope="function")
def create_test_user(users_client, db_connection):
    """
    Создание тестовых пользователей с автоматической очисткой.
    """
    created_user_ids = []

    def _create_user(
        username="testuser_tc",
        email="original@example.com",
        password="Test123!",
        first_name="Original",
        last_name="Name",
        roles=None,
    ):
        """
        Создаёт пользователя через API.

        Returns:
            ID созданного пользователя
        """
        if roles is None:
            roles = ["subscriber"]

        with allure.step(f"Создание тестового пользователя: '{username}'"):
            new_user_id = users_client.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                roles=roles,
            )

            if new_user_id:
                created_user_ids.append(new_user_id)
                logger.info(f"✅ Тестовый пользователь создан: ID={new_user_id}")
            else:
                logger.error(f"❌ Не удалось создать пользователя '{username}'")

            return new_user_id

    yield _create_user

    if created_user_ids:
        with allure.step(
            f"Очистка: удаление {len(created_user_ids)} тестовых пользователей"
        ):
            for user_id in created_user_ids:
                try:
                    status_code = users_client.delete_user(
                        user_id, reassign=1, force=True
                    )
                    if status_code == 200:
                        logger.info(f"✅ Пользователь {user_id} удалён")
                    else:
                        logger.warning(
                            f"⚠️ Пользователь {user_id} не удалён (статус {status_code})"
                        )
                except Exception as e:
                    logger.warning(f"⚠️ Ошибка при удалении пользователя {user_id}: {e}")
