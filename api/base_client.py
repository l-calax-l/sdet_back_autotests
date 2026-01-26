import json
import logging
import allure
import requests

from typing import Any, Optional

logger = logging.getLogger(__name__)


class BaseAPIClient:
    """Базовый класс для работы с API"""

    def __init__(self, session: requests.Session, base_url: str):
        self.session = session
        self.base_url = base_url

    def _form_url(self, endpoint: str) -> str:
        base = self.base_url
        return base + endpoint

    @staticmethod
    def _attach_to_allure(
        name: str, content: Any, attachment_type=allure.attachment_type.JSON
    ):
        if isinstance(content, (dict, list)):
            content = json.dumps(content, indent=2, ensure_ascii=False)
        allure.attach(str(content), name=name, attachment_type=attachment_type)

    def _send_request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """Единый метод для отправки и логирования запроссов"""
        url = self._form_url(endpoint)

        logger.info(f"{method} {url}")
        if kwargs.get("json"):
            logger.debug(f"Payload: {kwargs['json']}")

        response = self.session.request(method=method, url=url, **kwargs)

        logger.info(f"Status: {response.status_code}")

        if kwargs.get("json"):
            self._attach_to_allure("Request Body", kwargs["json"])

        return response

    def get(self, endpoint: str, **kwargs) -> requests.Response:
        return self._send_request("GET", endpoint, **kwargs)

    def post(
        self, endpoint: str, json: Optional[dict] = None, **kwargs
    ) -> requests.Response:
        return self._send_request("POST", endpoint, json=json, **kwargs)

    def put(
        self, endpoint: str, json: Optional[dict] = None, **kwargs
    ) -> requests.Response:
        return self._send_request("PUT", endpoint, json=json, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        return self._send_request("DELETE", endpoint, **kwargs)
