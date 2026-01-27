import allure
from faker import Faker

from db.queries import SQLQueries
from utils.allure_helpers import attach_db_result, attach_validation_result

fake = Faker()


@allure.title("TC-007: Создание пользователя через API")
@allure.description(
    "Проверяем, что пользователь создаётся через API и правильно записывается в БД"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("Users")
@allure.story("CRUD Operations")
@allure.tag("positive", "api", "database")
def test_tc07_create_user(users_client, db_client, new_user_cleanup):

    username = fake.user_name()
    email = fake.email()
    user_data = {
        "username": username,
        "email": email,
        "password": "Test123!Secure",
        "first_name": "Test",
        "last_name": "User",
        "roles": ["subscriber"],
    }

    with allure.step("Отправить POST запрос на создание пользователя /wp/v2/users"):
        response = users_client.create_user(**user_data)

        assert (
            response.status_code == 201
        ), f"Ожидалось 201, получен {response.status_code}"

    user_id = response.json()["id"]
    new_user_cleanup.append(user_id)

    with allure.step(f"Проверка записи пользователя {user_id} в БД"):
        db_user = db_client.execute_query(SQLQueries.GET_USER_BY_ID, (user_id,))
        attach_db_result(
            db_user,
            expected_values={
                "username": user_data["username"],
                "email": user_data["email"],
            },
        )

        assert (
            db_user["ID"] == user_id
        ), f"Пользователь ID={user_id} не найден в таблице wp_users"

        assert (
            db_user["user_login"] == user_data["username"]
        ), f"Логин не совпадает. Ожидалось: '{user_data["username"]}', в БД: '{db_user['user_login']}'"
        assert (
            db_user["user_email"] == user_data["email"]
        ), f"Email не совпадает. Ожидалось: '{user_data["email"]}', в БД: '{db_user['user_email']}'"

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
def test_tc08_update_user_profile(users_client, db_client, create_test_user):

    user_id = create_test_user
    update_data = {
        "first_name": "UpdatedFirstName",
        "last_name": "UpdatedLastName",
        "email": fake.email(),
    }

    with allure.step(
        f"Отправить POST запрос на изменение данных /wp/v2/users/{user_id}"
    ):
        response = users_client.update_user(user_id, update_data)
        assert (
            response.status_code == 200
        ), f"Ожидался статус 200, получен {response.status_code}"

    with allure.step("Проверка обновления email в БД"):
        db_user = db_client.execute_query(SQLQueries.GET_USER_BY_ID, (user_id,))

        attach_db_result(
            result=db_user,
            expected_values={"user_email": update_data["email"]},
            name="Updated User Email",
        )

        assert (
            db_user is not None
        ), f"Пользователь с email '{update_data['email']}' не найден в БД"
        assert (
            db_user["user_email"] == update_data["email"]
        ), f"Email не обновился. Ожидалось: '{update_data['email']}', в БД: '{db_user['user_email']}'"

    with allure.step("Проверить first_name и last_name в wp_usermeta"):
        db_user_meta = db_client.execute_query(
            SQLQueries.GET_USER_META,
            (user_id, ("first_name", "last_name")),
            fetch_one=False,
        )

        assert (
            db_user_meta is not None and len(db_user_meta) > 0
        ), f"Не найдены мета-данные для пользователя ID={user_id}"

        meta_dict = {item["meta_key"]: item["meta_value"] for item in db_user_meta}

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
def test_tc09_delete_user(users_client, db_client, create_test_user):

    user_id = create_test_user

    with allure.step(f"Отправить DELETE запрос на /wp/v2/users/{user_id}"):
        response = users_client.delete_user(user_id, reassign=1, force=True)
        assert (
            response.status_code == 200
        ), f"Ожидался статус 200 OK, получен {response.status_code}"

    with allure.step("Проверить удаление данных пользователя в БД"):
        db_user = db_client.execute_query(SQLQueries.GET_USER_BY_ID, (user_id,))

        attach_db_result(result=db_user, name="User Record After Delete")

        assert (
            db_user is None
        ), f"Пользователь ID={user_id} не должен существовать в БД после удаления"
