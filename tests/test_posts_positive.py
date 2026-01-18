"""
Набор позитивных тестов для работы с постами WordPress.
Покрывает создание, редактирование и удаление (CRUD).
"""
import allure
from config import settings
from utils.helpers import execute_db_query, update_post_title, delete_post


@allure.title("TC-001: Создание поста через API")
@allure.description("Проверяем, что пост создаётся через API и правильно записывается в БД")
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc001_create_post_and_verify_in_db(api_client, db_connection, create_test_post):
    """TC-001: Создание поста через API с проверкой записи в БД."""

    with allure.step("Подготовка тестовых данных"):
        post_data = {
            "title": "SDET Тестовый пост TC001",
            "content": "Это тестовый контент, созданный через API",
            "status": "publish"
        }


    post_id = create_test_post(**post_data)

    with allure.step("Проверка записи в БД"):
        sql = f"""
        SELECT ID, post_title, post_content, post_status, post_author 
        FROM {settings.table_posts}  
        WHERE ID = %s AND post_type = 'post'
        """
        result = execute_db_query(db_connection, sql, (post_id,))

        assert result is not None
        assert result['post_title'] == post_data['title']
        assert post_data['content'] in result['post_content']
        assert result['post_status'] == 'publish'
        assert result['post_author'] > 0

        allure.attach(str(result), name="DB Record", attachment_type=allure.attachment_type.JSON)


@allure.title("TC-002: Редактирование заголовка поста")
@allure.description("Проверяем, что заголовок поста обновляется через API и отражается в БД")
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc002_update_post_and_verify_in_db(api_client, db_connection, create_test_post):
    """TC-002: Редактирование заголовка поста через API."""

    post_id = create_test_post("Original Title", "Original Content")

    new_title = "SDET Обновленный тестовый пост TC002"
    update_post_title(api_client, post_id, new_title)

    with allure.step("Проверка обновления в БД"):
        sql = f"SELECT post_title FROM {settings.table_posts} WHERE ID = %s"
        result = execute_db_query(db_connection, sql, (post_id,))

        assert result['post_title'] == new_title
        allure.attach(str(result), name="DB Record", attachment_type=allure.attachment_type.JSON)

@allure.title("TC-003: Удаление поста через API")
@allure.description("Проверяем, что пост удаляется через API и переходит в статус 'trash' в БД")
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Posts")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc003_delete_post_and_verify_in_db(api_client, db_connection, create_test_post):
    """TC-003: Удаление поста через API."""

    post_id = create_test_post("Пост для удаления", "Будет удален")

    delete_post(api_client, post_id, force=False)

    with allure.step("Проверка статуса в БД"):
        sql = f"SELECT post_status FROM {settings.table_posts} WHERE ID = %s"
        result = execute_db_query(db_connection, sql, (post_id,))

        assert result['post_status'] == 'trash'
        allure.attach(str(result), name="DB Record", attachment_type=allure.attachment_type.JSON)