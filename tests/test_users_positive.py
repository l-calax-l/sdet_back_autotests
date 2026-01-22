import allure

from db.queries import SQLQueries
from utils.allure_helpers import attach_db_result, attach_validation_result


@allure.title("TC-007: Создание пользователя через API")
@allure.description(
    "Проверяем, что пользователь создаётся через API и правильно записывается в БД"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Users")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc07_create_user_and_verify_in_db(users_client, db_client, create_test_user):

    username = "testuser_sdet_001"
    email = "testuser001@example.com"
    password = "Test123!Secure"
    first_name = "Test"
    last_name = "User"
    roles = ["subscriber"]

    with allure.step("Отправить POST запрос на /wp/v2/users"):
        user_id = create_test_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            roles=roles,
        )

        assert user_id is not None, "Не удалось создать пользователя через API"

    with allure.step("Проверка записи пользователя в БД"):
        result = db_client.execute_query(SQLQueries.GET_USER_BY_ID, (user_id,))

        assert (
            result is not None
        ), f"Пользователь ID={user_id} не найден в таблице wp_users"

        attach_db_result(
            result=result,
            expected_values={"user_login": username, "user_email": email},
            name="DB User Record",
        )

        attach_validation_result(
            field="user_login", expected=username, actual=result["user_login"]
        )

        attach_validation_result(
            field="user_email", expected=email, actual=result["user_email"]
        )

        assert (
            result["user_login"] == username
        ), f"Логин не совпадает. Ожидалось: '{username}', в БД: '{result['user_login']}'"

        assert (
            result["user_email"] == email
        ), f"Email не совпадает. Ожидалось: '{email}', в БД: '{result['user_email']}'"

    with allure.step("Проверка роли пользователя в БД"):
        meta_result = db_client.execute_query(
            SQLQueries.GET_USER_CAPABILITIES, (user_id,)
        )

        assert (
            meta_result is not None
        ), f"Не найдены capabilities для пользователя ID={user_id}"

        capabilities = meta_result["meta_value"]

        attach_validation_result(
            field="user_role",
            expected="subscriber",
            actual=capabilities,
            passed=("subscriber" in capabilities),
            name="User Role Verification",
        )

        assert (
            "subscriber" in capabilities
        ), f"Роль 'subscriber' не найдена в capabilities: {capabilities}"


@allure.title("TC-008: Редактирование профиля пользователя")
@allure.description(
    "Проверяем, что данные пользователя обновляются через API и отражаются в БД"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Users")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc08_update_user_profile_and_verify_in_db(
    users_client, db_client, create_test_user
):

    username = "testuser_tc08"
    original_email = "original_tc08@example.com"

    with allure.step("Создать пользователя через API"):
        user_id = create_test_user(
            username=username,
            email=original_email,
            password="Test123!",
            first_name="OriginalFirst",
            last_name="OriginalLast",
        )

    update_data = {
        "first_name": "UpdatedFirstName",
        "last_name": "UpdatedLastName",
        "email": "newemail001@example.com",
    }

    with allure.step(f"Отправить POST запрос на /wp/v2/users/{user_id}"):
        status_code = users_client.update_user(user_id, update_data)

        attach_validation_result(field="status_code", expected=200, actual=status_code)

        assert status_code == 200, f"Ожидался статус 200 OK, получен {status_code}"

    with allure.step("Проверка обновления email в БД"):
        result = db_client.execute_query(
            SQLQueries.GET_USER_BY_EMAIL, (update_data["email"],)
        )

        attach_db_result(
            result=result,
            expected_values={"user_email": update_data["email"]},
            name="Updated User Email",
        )

        assert (
            result is not None
        ), f"Пользователь с email '{update_data['email']}' не найден в БД"

        attach_validation_result(
            field="user_email",
            expected=update_data["email"],
            actual=result["user_email"],
        )

        assert (
            result["user_email"] == update_data["email"]
        ), f"Email не обновился. Ожидалось: '{update_data['email']}', в БД: '{result['user_email']}'"

    with allure.step("Проверить first_name и last_name в wp_usermeta"):
        meta_result = db_client.execute_query(
            SQLQueries.GET_USER_META,
            (user_id, ("first_name", "last_name")),
            fetch_one=False,
        )

        assert (
            meta_result is not None and len(meta_result) > 0
        ), f"Не найдены мета-данные для пользователя ID={user_id}"

        meta_dict = {item["meta_key"]: item["meta_value"] for item in meta_result}

        attach_db_result(
            result=meta_dict,
            expected_values={
                "first_name": update_data["first_name"],
                "last_name": update_data["last_name"],
            },
            name="User Meta Data",
        )

        assert (
            meta_dict.get("first_name") == update_data["first_name"]
        ), f"first_name не обновился. Ожидалось: '{update_data['first_name']}', в БД: '{meta_dict.get('first_name')}'"

        assert (
            meta_dict.get("last_name") == update_data["last_name"]
        ), f"last_name не обновился. Ожидалось: '{update_data['last_name']}', в БД: '{meta_dict.get('last_name')}'"


@allure.title("TC-009: Удаление пользователя через API")
@allure.description("Проверяем, что пользователь удаляется через API и исчезает из БД")
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Users")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc09_delete_user_and_verify_in_db(users_client, db_client, create_test_user):

    username = "testuser_tc09_delete"
    email = "delete_tc09@example.com"

    with allure.step("Создать пользователя через API"):
        user_id = create_test_user(
            username=username,
            email=email,
            password="Test123!",
            first_name="ToDelete",
            last_name="User",
        )

    with allure.step(f"Отправить DELETE запрос на /wp/v2/users/{user_id}"):
        status_code = users_client.delete_user(user_id, reassign=1, force=True)

    with allure.step("Проверить HTTP Status: 200 OK"):
        attach_validation_result(field="status_code", expected=200, actual=status_code)

        assert status_code == 200, f"Ожидался статус 200 OK, получен {status_code}"

    with allure.step("Выполнить SQL запрос для проверки удаления"):
        result = db_client.execute_query(SQLQueries.GET_USER_BY_ID, (user_id,))

        attach_db_result(result=result, name="User Record After Delete")

        assert (
            result is None
        ), f"Пользователь ID={user_id} не должен существовать в БД после удаления"
