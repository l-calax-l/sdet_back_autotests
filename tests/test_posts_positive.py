"""
Набор позитивных тестов для работы с постами WordPress.
Покрывает создание, редактирование и удаление (CRUD).
"""
from config import settings


def test_tc001_create_post_and_verify_in_db(api_client, db_connection, create_test_post):
    """
    TC-001: Создание поста через API с проверкой записи в БД.
    Используем фикстуру create_test_post для автоматического удаления поста после теста.
    """
    post_data = {
        "title": "SDET Тестовый пост TC001",
        "content": "Это тестовый контент, созданный через API",
        "status": "publish"
    }

    post_id = create_test_post(
        title=post_data["title"],
        content=post_data["content"],
        status=post_data["status"]
    )

    assert post_id is not None, "Ошибка: пост не был создан через API"
    print(f"\nПост успешно создан, ID: {post_id}")

    # Проверяем в БД
    with db_connection.cursor() as cursor:
        sql = f"""
        SELECT ID, post_title, post_content, post_status, post_author 
        FROM {settings.table_posts}  
        WHERE ID = %s AND post_type = 'post'
        """
        cursor.execute(sql, (post_id,))
        result = cursor.fetchone()


    assert result is not None, f"Пост с ID {post_id} не найден в таблице {settings.table_posts}!"
    assert result['post_title'] == post_data['title'], \
        f"Заголовок не совпадает! Отправили: '{post_data['title']}', в БД: '{result['post_title']}'"
    assert post_data['content'] in result['post_content'], \
        "Контент не найден в post_content"
    assert result['post_status'] == 'publish', \
        f"Статус должен быть 'publish', а не '{result['post_status']}'"
    assert result['post_author'] > 0, \
        "Автор не установлен"

    print(f"Проверка в БД прошла успешно для поста ID {post_id}")


def test_tc002_update_post_and_verify_in_db(api_client, db_connection, create_test_post):
    """
    TC-002: Редактирование заголовка поста через API.
    Используем фикстуру create_test_post для быстрой подготовки данных.
    """
    post_id = create_test_post("Original Title", "Original Content")
    print(f"\nТестовый пост создан для обновления, ID: {post_id}")

    new_title = "SDET Обновленный тестовый пост TC002"
    update_data = {"title": new_title}
    response = api_client.put(
        f"{settings.api_endpoint}/posts/{post_id}",
        json=update_data
    )

    assert response.status_code == 200, \
        f"Ожидался статус 200, но получен {response.status_code}"

    with db_connection.cursor() as cursor:
        cursor.execute(
            f"SELECT post_title FROM {settings.table_posts} WHERE ID = %s",
            (post_id,)
        )
        result = cursor.fetchone()


    assert result['post_title'] == new_title, \
        f"Заголовок не обновился! Отправили: '{new_title}', в БД: '{result['post_title']}'"

    print(f"Пост {post_id} успешно обновлен в БД")


def test_tc003_delete_post_and_verify_in_db(api_client, db_connection, create_test_post):
    """TC-003: Удаление поста через API."""

    post_id = create_test_post("Пост для удаления", "Будет удален")
    print(f"\nПост создан, ID: {post_id}")

    response = api_client.delete(
        f"{settings.api_endpoint}/posts/{post_id}"
    )

    assert response.status_code == 200

    # Проверяем в БД
    with db_connection.cursor() as cursor:
        cursor.execute(
            f"SELECT post_status FROM {settings.table_posts} WHERE ID = %s",
            (post_id,)
        )
        after = cursor.fetchone()

    if after is not None:
        assert after['post_status'] == 'trash'
        print(f"Пост {post_id} перемещен в trash")
    else:
        print(f"Пост {post_id} удален из БД")

