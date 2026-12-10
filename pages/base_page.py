"""Base Page Object with explicit WebDriverWait wrappers and Allure steps."""

from typing import List, Tuple
import allure
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.logger import get_logger

Locator = Tuple[str, str]


class BasePage:
    """Base class for all Page Objects; enforces explicit waits without time.sleep()."""

    DEFAULT_TIMEOUT = 10

    def __init__(self, driver: WebDriver, timeout: int = DEFAULT_TIMEOUT):
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)
        self.logger = get_logger(self.__class__.__name__)

    @allure.step("Відкрити URL: {url}")
    def open_url(self, url: str) -> None:
        self.logger.info("Відкриття сторінки: %s", url)
        self.driver.get(url)

    def find(self, locator: Locator) -> WebElement:
        self.logger.debug("Очікування видимості елемента: %s", locator)
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator: Locator) -> List[WebElement]:
        self.logger.debug("Очікування наявності елементів: %s", locator)
        return self.wait.until(EC.presence_of_all_elements_located(locator))

    def click(self, locator: Locator) -> None:
        self.logger.debug("Клік по елементу: %s", locator)
        element = self.wait.until(EC.element_to_be_clickable(locator))
        element.click()

    def type_text(self, locator: Locator, text: str) -> None:
        self.logger.debug("Введення тексту у поле: %s", locator)
        element = self.find(locator)
        element.click()
        element.send_keys(Keys.CONTROL + "a")
        element.send_keys(Keys.BACKSPACE)
        element.clear()
        if text:
            element.send_keys(text)

    def wait_until_invisible(self, locator: Locator) -> bool:
        return bool(self.wait.until(EC.invisibility_of_element_located(locator)))

    def get_text(self, locator: Locator) -> str:
        return self.find(locator).text.strip()

    def is_visible(self, locator: Locator, timeout: int = 3) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(EC.visibility_of_element_located(locator))
            return True
        except Exception:
            return False

    def wait_for_url_contains(self, fragment: str) -> bool:
        return bool(self.wait.until(EC.url_contains(fragment)))
