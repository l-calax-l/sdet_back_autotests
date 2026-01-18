import pytest
import requests
import pymysql
from requests.auth import HTTPBasicAuth
from config import settings


@pytest.fixture(scope="session")
def api_client():
    """HTTP клиент с авторизацией для WordPress API"""
    session = requests.Session()
    session.auth = HTTPBasicAuth(settings.wp_api_user, settings.wp_api_pass)
    session.headers.update({"Content-Type": "application/json"})
    return session


@pytest.fixture(scope="function")
def db_connection():
    """Подключение к базе данных MySQL"""
    connection = pymysql.connect(
        **settings.db_connection_params,
        cursorclass=pymysql.cursors.DictCursor
    )
    yield connection
    connection.close()


@pytest.fixture(scope="function")
def create_test_post(api_client):
    """Создаёт посты и автоматически их удаляет после теста"""
    post_ids = []

    def _create_post(title="Test Post", content="Test Content", status="publish"):
        response = api_client.post(
            f"{settings.api_endpoint}/posts",
            json={"title": title, "content": content, "status": status}
        )
        if response.status_code == 201:
            post_ids.append(response.json()['id'])
            return response.json()['id']
        return None

    yield _create_post

    # Cleanup все созданные посты
    for post_id in post_ids:
        try:
            api_client.delete(f"{settings.api_endpoint}/posts/{post_id}", params={"force": "true"})
        except:
            pass
