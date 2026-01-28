import allure

from api.response_parser import ResponseParser
from utils.allure_helpers import attach_api_response


@allure.title("TC-06: Запрос несуществующего поста")
@allure.description("Проверка реакции API на запрос поста с несуществующим ID")
@allure.feature("Get Data")
@allure.story("Negative Scenarios")
@allure.severity(allure.severity_level.NORMAL)
@allure.tag("negative", "api")
def test_tc06_get_non_existent_post(posts_client):
    non_existent_id = 99999999

    with allure.step(f"Запросить несуществующий пост {non_existent_id}"):
        response = posts_client.get_post(non_existent_id)
        attach_api_response(response, expected_status=404)

    with allure.step("Проверить код ошибки"):
        assert (
            response.status_code == 404
        ), f"Ожидался 404, получен {response.status_code}"

        error_code = ResponseParser.get_error_code(response)

        allure.attach(str(error_code), name="Received Error Code")
        assert (
            error_code == "rest_post_invalid_id"
        ), f"Ожидался код rest_post_invalid_id, получен {error_code}"


@allure.title("TC-07: Доступ к приватному посту без авторизации")
@allure.description(
    "Проверка безопасности: приватный пост не должен быть доступен неавторизованному пользователю"
)
@allure.feature("Get Data")
@allure.story("Negative Scenarios")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("negative", "security")
def test_tc07_get_private_post_no_auth(unauthorized_posts_client, create_post_sql):
    with allure.step("Подготовка: Создать приватный пост (через SQL)"):
        post_id, _, _ = create_post_sql(status="private")

    with allure.step("Попытка получить приватный пост без токена"):
        response = unauthorized_posts_client.get_post(post_id)

        attach_api_response(response, expected_status=[401, 403])

    with allure.step("Проверить, что доступ запрещен"):
        assert response.status_code in [
            401,
            403,
        ], f"Ожидался код 401 или 403, получен {response.status_code}"

        error_code = ResponseParser.get_error_code(response)
        valid_error_code = ["rest_forbidden", "rest_cannot_view"]
        assert error_code in valid_error_code, f"Неожиданный код ошибки: {error_code}"


@allure.title("TC-08: Запрос удаленного поста (trash)")
@allure.description(
    "Проверка, что удаленный пост (в корзине) недоступен через обычный GET запрос не авторизированному клиенту"
)
@allure.feature("Get Data")
@allure.story("Negative Scenarios")
@allure.severity(allure.severity_level.NORMAL)
@allure.tag("negative", "api")
def test_tc08_get_trashed_post(unauthorized_posts_client, create_post_sql):
    with allure.step("Подготовка: Создать пост со статусом 'trash'"):
        post_id, _, _ = create_post_sql(status="trash")

    with allure.step("Запросить удаленный пост"):
        response = unauthorized_posts_client.get_post(post_id)
        valid_status = [401, 404, 410, 403]
        attach_api_response(response, expected_status=valid_status)

    with allure.step("Проверить код ошибки"):
        error_code = ResponseParser.get_error_code(response)
        valid_error_code = ["rest_forbidden", "rest_post_invalid_id"]

        assert (
            response.status_code in valid_status
        ), f"Ожидался статус ошибки ({valid_status}), получен {response.status_code}"
        assert (
            error_code in valid_error_code
        ), f"Ожидался один из {valid_error_code}, получен {valid_error_code}"


@allure.title("TC-09: Запрос с невалидным ID")
@allure.description("Проверка реакции API на передачу строки вместо числового ID")
@allure.feature("Get Data")
@allure.story("Negative Scenarios")
@allure.severity(allure.severity_level.MINOR)
@allure.tag("negative", "api")
def test_tc09_invalid_id_format(posts_client):
    invalid_id = "abc123_invalid"

    with allure.step(f"Запросить пост с ID='{invalid_id}'"):
        response = posts_client.get_post(invalid_id)  # type: ignore
        attach_api_response(response, expected_status=404)

    with allure.step("Проверить статус ответа"):
        error_code = ResponseParser.get_error_code(response)

        assert (
            response.status_code == 404
        ), f"Ожидался 404, получен {response.status_code}"
        assert (
            error_code == "rest_no_route"
        ), f"Ожидался rest_no_route, получен {response.status_code}"
