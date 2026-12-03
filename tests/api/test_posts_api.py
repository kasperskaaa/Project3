"""REST API autotests for JSONPlaceholder /posts resource (CRUD + negative cases)."""

import allure
import pytest

from utils.data_generator import generate_post_payload
from utils.logger import get_logger

logger = get_logger("test_posts_api")
REQUEST_TIMEOUT = 10


@allure.feature("API: Posts Resource")
@allure.story("Отримання існуючого поста (GET)")
@allure.title("GET /posts/{post_id} повертає 200 OK та валідну JSON-структуру")
@pytest.mark.api
@pytest.mark.smoke
@pytest.mark.parametrize("post_id", [1, 5, 10])
def test_get_post_by_id_returns_valid_schema(api_session, api_base_url, post_id):
    url = f"{api_base_url}/posts/{post_id}"
    with allure.step(f"Виконати GET-запит до {url}"):
        logger.info("GET %s", url)
        response = api_session.get(url, timeout=REQUEST_TIMEOUT)

    with allure.step("Перевірити статус-код 200 та контракт JSON"):
        assert response.status_code == 200, f"Очікувався статус 200, отримано {response.status_code}"
        assert "application/json" in response.headers.get("Content-Type", "")
        body = response.json()
        assert body["id"] == post_id
        assert isinstance(body["userId"], int)
        assert isinstance(body["title"], str) and len(body["title"]) > 0
        assert isinstance(body["body"], str) and len(body["body"]) > 0


@allure.feature("API: Posts Resource")
@allure.story("Створення нового поста (POST)")
@allure.title("POST /posts створює ресурс зі статусом 201 Created")
@pytest.mark.api
@pytest.mark.smoke
def test_create_post_returns_201_created(api_session, api_base_url):
    url = f"{api_base_url}/posts"
    payload = generate_post_payload(user_id=7)

    with allure.step("Надіслати POST-запит із згенерованим payload"):
        logger.info("POST %s payload=%s", url, payload)
        response = api_session.post(url, json=payload, timeout=REQUEST_TIMEOUT)

    with allure.step("Перевірити статус 201 та збережені поля у відповіді"):
        assert response.status_code == 201, f"Очікувався статус 201, отримано {response.status_code}"
        data = response.json()
        assert data["title"] == payload["title"]
        assert data["body"] == payload["body"]
        assert data["userId"] == payload["userId"]
        assert "id" in data


@allure.feature("API: Posts Resource")
@allure.story("Видалення поста (DELETE)")
@allure.title("DELETE /posts/1 повертає 200 OK")
@pytest.mark.api
def test_delete_post_returns_200(api_session, api_base_url):
    url = f"{api_base_url}/posts/1"
    with allure.step(f"Виконати DELETE-запит до {url}"):
        logger.info("DELETE %s", url)
        response = api_session.delete(url, timeout=REQUEST_TIMEOUT)

    with allure.step("Перевірити статус-код 200"):
        assert response.status_code == 200, f"Очікувався статус 200, отримано {response.status_code}"


@allure.feature("API: Posts Resource")
@allure.story("Негативні та граничні сценарії")
@allure.title("GET /posts/{invalid_id} повертає 404 Not Found для неіснуючого ресурсу")
@pytest.mark.api
@pytest.mark.negative
@pytest.mark.parametrize("invalid_id", [0, 99999, "nonexistent-id"])
def test_get_nonexistent_post_returns_404(api_session, api_base_url, invalid_id):
    url = f"{api_base_url}/posts/{invalid_id}"
    with allure.step(f"Виконати GET-запит для неіснуючого ID={invalid_id}"):
        logger.info("GET %s (negative case)", url)
        response = api_session.get(url, timeout=REQUEST_TIMEOUT)

    with allure.step("Перевірити статус-код 404 Not Found"):
        assert response.status_code == 404, (
            f"Для ID={invalid_id} очікувався статус 404, отримано {response.status_code}"
        )
