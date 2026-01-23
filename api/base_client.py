import json
import logging
from typing import Any, Optional

import allure
import requests

logger = logging.getLogger(__name__)


class BaseAPIClient:
    """Базовый класс для работы с API"""

    def __init__(self, session: requests.Session, base_url: str):
        self.session = session
        self.base_url = base_url

    @staticmethod
    def _log_request(method: str, url: str, **kwargs):
        logger.info(f"{method.upper()} {url}")
        if kwargs.get("json"):
            logger.debug(f"Request Body: {kwargs['json']}")

    @staticmethod
    def _log_response(response: requests.Response) -> None:
        logger.info(f"Response Status: {response.status_code}")
        try:
            logger.debug(f"Response Body: {response.json()}")
        except (ValueError, requests.exceptions.JSONDecodeError):
            logger.debug(f"Response Text: {response.text[:200]}")

    @staticmethod
    def _attach_to_allure(
        name: str, content: Any, attachment_type=allure.attachment_type.JSON
    ):
        if isinstance(content, (dict, list)):
            content = json.dumps(content, indent=2, ensure_ascii=False)
        allure.attach(str(content), name=name, attachment_type=attachment_type)

    def get(self, endpoint: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        self._log_request("GET", url, **kwargs)
        response = self.session.get(url, **kwargs)
        self._log_response(response)
        return response

    def post(
        self, endpoint: str, json_data: Optional[dict] = None, **kwargs
    ) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        self._log_request("POST", url, json=json_data, **kwargs)
        response = self.session.post(url, json=json_data, **kwargs)
        self._log_response(response)
        if json_data:
            self._attach_to_allure("Request Body", json_data)
        return response

    def put(
        self, endpoint: str, json_data: Optional[dict] = None, **kwargs
    ) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        self._log_request("PUT", url, json=json_data, **kwargs)
        response = self.session.put(url, json=json_data, **kwargs)
        self._log_response(response)
        if json_data:
            self._attach_to_allure("Update Data", json_data)
        return response

    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        self._log_request("DELETE", url, **kwargs)
        response = self.session.delete(url, **kwargs)
        self._log_response(response)
        return response
