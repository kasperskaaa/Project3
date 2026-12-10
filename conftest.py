"""Pytest fixtures for Selenium WebDriver, REST API session, and Allure failure attachments."""

import os
import allure
import pytest
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from utils.logger import get_logger

logger = get_logger("conftest")


def _resolve_chromedriver_service() -> Service:
    """Resolve ChromeDriver path safely across Windows, Docker, and GitHub Actions."""
    chromedriver_path = os.getenv("CHROMEDRIVER_PATH")
    if chromedriver_path and os.path.isfile(chromedriver_path):
        return Service(chromedriver_path)

    chrome_webdriver_dir = os.getenv("CHROMEWEBDRIVER")
    if chrome_webdriver_dir:
        candidate = os.path.join(chrome_webdriver_dir, "chromedriver")
        if os.path.isfile(candidate):
            return Service(candidate)

    try:
        installed = ChromeDriverManager().install()
        if installed and os.path.basename(installed).startswith("chromedriver"):
            return Service(installed)
        if installed:
            sibling = os.path.join(os.path.dirname(installed), "chromedriver")
            if os.path.isfile(sibling):
                return Service(sibling)
    except Exception as exc:
        logger.warning("webdriver-manager fallback до Selenium Manager: %s", exc)

    return Service()


def create_chrome_driver() -> webdriver.Chrome:
    """Create a configured Chrome WebDriver honoring the HEADLESS environment variable."""
    options = Options()
    headless = os.getenv("HEADLESS", "0") == "1"
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")

    options.add_argument("--disable-notifications")
    options.add_argument("--disable-extensions")
    prefs = {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    }
    options.add_experimental_option("prefs", prefs)

    chrome_bin = os.getenv("CHROME_BIN")
    if chrome_bin and os.path.exists(chrome_bin):
        options.binary_location = chrome_bin

    service = _resolve_chromedriver_service()
    driver = webdriver.Chrome(service=service, options=options)
    if not headless:
        driver.maximize_window()
    return driver


@pytest.fixture(scope="function")
def driver():
    """Provide an isolated Chrome WebDriver per UI test with guaranteed teardown."""
    logger.info("Ініціалізація Chrome WebDriver (HEADLESS=%s)", os.getenv("HEADLESS", "0"))
    web_driver = create_chrome_driver()
    yield web_driver
    logger.info("Завершення сесії Chrome WebDriver")
    web_driver.quit()


@pytest.fixture(scope="session")
def api_base_url() -> str:
    """Return base URL for REST API tests."""
    return os.getenv("API_BASE_URL", "https://jsonplaceholder.typicode.com").rstrip("/")


@pytest.fixture(scope="session")
def api_session():
    """Provide a reusable requests.Session with standard headers."""
    session = requests.Session()
    session.headers.update({"Accept": "application/json", "Content-Type": "application/json; charset=UTF-8"})
    token = os.getenv("API_TOKEN")
    if token:
        session.headers.update({"Authorization": f"Bearer {token}"})
    yield session
    session.close()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach screenshot and page URL to Allure report on UI test failure."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        web_driver = item.funcargs.get("driver")
        if web_driver is not None:
            try:
                allure.attach(
                    web_driver.get_screenshot_as_png(),
                    name="Скріншот при падінні тесту",
                    attachment_type=allure.attachment_type.PNG,
                )
                allure.attach(
                    web_driver.current_url,
                    name="URL сторінки при падінні",
                    attachment_type=allure.attachment_type.TEXT,
                )
            except Exception as exc:
                logger.warning("Не вдалося зберегти скріншот для Allure: %s", exc)
