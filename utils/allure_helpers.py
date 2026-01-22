import allure
from typing import Optional, Any


def attach_api_response(
        response,
        expected_status: Optional[int] = None,
        name: str = "API Response"
) -> None:
    """
    Прикрепляет детали API ответа к Allure отчёту.

    Args:
        response: requests.Response объект
        expected_status: Ожидаемый HTTP статус код
        name: Название вложения
    """
    from api.response_parser import ResponseParser

    error_code = ResponseParser.get_error_code(response)
    error_msg = ResponseParser.get_error_message(response)

    details = f"Status Code: {response.status_code}"

    if expected_status:
        status_match = "MATCH" if response.status_code == expected_status else "MISMATCH"
        details += f"\nExpected: {expected_status} ({status_match})"

    if error_code:
        details += f"\n\nError Code: {error_code}"
        details += f"\nError Message: {error_msg}"

    try:
        response_body = response.text[:200]
        if len(response.text) > 200:
            response_body += "..."
        details += f"\n\nResponse Body:\n{response_body}"
    except:
        pass

    allure.attach(
        details,
        name=name,
        attachment_type=allure.attachment_type.TEXT
    )


def attach_db_result(
        result: Optional[dict | list],
        expected_values: Optional[dict] = None,
        name: str = "DB Query Result"
) -> None:
    """Прикрепляет результат БД запроса к Allure отчёту."""
    if not result:
        allure.attach(
            "No data found in database",
            name=name,
            attachment_type=allure.attachment_type.TEXT
        )
        return

    details = ""

    if isinstance(result, dict):
        details += "Database Record:\n"
        for key, value in result.items():
            if expected_values and key in expected_values:
                match = "MATCH" if value == expected_values[key] else "MISMATCH"
                details += f"  {key}: {value} ({match})\n"
            else:
                details += f"  {key}: {value}\n"

    elif isinstance(result, list):
        details += f"Database Records (count: {len(result)}):\n"
        for idx, record in enumerate(result[:5], 1):
            details += f"\nRecord {idx}:\n"
            for key, value in record.items():
                details += f"  {key}: {value}\n"
        if len(result) > 5:
            details += f"\n... and {len(result) - 5} more records"

    if expected_values:
        details += "\n\nExpected Values:\n"
        for key, value in expected_values.items():
            details += f"  {key}: {value}\n"

    allure.attach(
        details,
        name=name,
        attachment_type=allure.attachment_type.TEXT
    )


def attach_validation_result(
        field: str,
        expected: Any,
        actual: Any,
        passed: Optional[bool] = None,
        name: Optional[str] = None
) -> None:
    """Прикрепляет результат валидации поля к Allure отчёту."""
    if passed is None:
        passed = (expected == actual)

    status = "PASSED" if passed else "FAILED"

    details = (
        f"Expected: {expected}\n"
        f"Actual: {actual}\n"
        f"\nValidation: {status}"
    )

    if name is None:
        name = f"Validation: {field}"

    allure.attach(
        details,
        name=name,
        attachment_type=allure.attachment_type.TEXT
    )


def attach_count_check(
        entity: str,
        expected_count: int,
        actual_count: int,
        name: Optional[str] = None
) -> None:
    """Прикрепляет результат проверки количества записей."""
    passed = (expected_count == actual_count)
    status = "PASSED" if passed else "FAILED"

    details = (
        f"Entity: {entity}\n"
        f"Expected Count: {expected_count}\n"
        f"Actual Count: {actual_count}\n"
        f"\nValidation: {status}"
    )

    if name is None:
        name = f"Count Check: {entity}"

    allure.attach(
        details,
        name=name,
        attachment_type=allure.attachment_type.TEXT
    )


def attach_test_data(
        data: dict,
        name: str = "Test Data"
) -> None:
    """Прикрепляет тестовые данные к Allure отчёту."""
    import json

    details = json.dumps(data, indent=2, ensure_ascii=False)

    allure.attach(
        details,
        name=name,
        attachment_type=allure.attachment_type.JSON
    )
