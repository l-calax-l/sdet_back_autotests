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
from faker import Faker

fake = Faker()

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
    """Создает сессию с базовой авторизацией(для всех тестов)"""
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
def posts_client(api_session):
    """
    Возвращает PostsClient с авторизацией(во всех позитивных тестах прогона).
    """
    return PostsClient(api_session, settings.api_endpoint)


@pytest.fixture(scope="session")
def users_client(api_session):
    """
    Возвращает UsersClient с авторизацией(во всех позитивных тестах прогона).
    """
    return UsersClient(api_session, settings.api_endpoint)


@pytest.fixture(scope="session")
def unauthorized_session():
    """
    Создает чистую сессию без HTTPBasicAuth заголовков.
    """
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json"})
    return session


@pytest.fixture(scope="session")
def unauthorized_posts_client(unauthorized_session):
    """
    Возвращает PostsClient БЕЗ авторизации(во всех негативных тестах прогона).
    """
    return PostsClient(unauthorized_session, settings.api_endpoint)


@pytest.fixture(scope="session")
def unauthorized_users_client(unauthorized_session):
    """
    Возвращает UsersClient БЕЗ авторизации(во всех негативных тестах прогона).
    """
    return UsersClient(unauthorized_session, settings.api_endpoint)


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
    Клиент для работы с БД.
    """
    return DBClient(db_connection)


@pytest.fixture(scope="function")
def new_post_cleanup(posts_client):
    """
    Очистка постов, созданных вручную внутри теста.
    """
    created_ids = []
    yield created_ids

    if created_ids:
        with allure.step(f"Cleanup: Удаление {len(created_ids)} постов"):
            for post_id in created_ids:
                posts_client.delete_post(post_id, force=True)


@pytest.fixture(scope="function")
def create_test_post(posts_client):
    """
    Создает пост перед тестом и удаляет после.
    """
    title = f"Тестовый пост"

    response = posts_client.create_post(
        title=title, content="Content", status="publish"
    )

    post_id = response.json().get("id")
    logger.info(f"Фикстура: создан пост: {post_id}")

    yield post_id

    posts_client.delete_post(post_id, force=True)


@pytest.fixture(scope="function")
def new_user_cleanup(users_client):
    """Очистка пользователей, созданных вручную внутри теста."""
    created_user_ids = []
    yield created_user_ids

    for user_id in created_user_ids:
        users_client.delete_user(user_id, force=True)


@pytest.fixture(scope="function")
def create_test_user(users_client, db_connection):
    """
    Создание тестовых пользователей с автоматической очисткой.
    """
    response = users_client.create_user(
        username=fake.user_name(),
        password="password",
        email=fake.email(),
        roles=["subscriber"],
    )

    user_id = response.json()["id"]
    yield user_id

    users_client.delete_user(user_id, force=True)
