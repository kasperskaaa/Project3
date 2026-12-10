"""Page Object for the Swag Labs login page."""

import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    """Encapsulates locators and actions for Swag Labs authentication."""

    URL = "https://www.saucedemo.com/"

    USERNAME_INPUT = (By.CSS_SELECTOR, "[data-test='username']")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "[data-test='password']")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "[data-test='login-button']")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    ERROR_CLOSE_BUTTON = (By.CSS_SELECTOR, "[data-test='error-button']")

    @allure.step("Відкрити сторінку авторизації Swag Labs")
    def open(self) -> "LoginPage":
        self.open_url(self.URL)
        return self

    @allure.step("Авторизуватися як користувач '{username}'")
    def login(self, username: str, password: str) -> None:
        self.logger.info("Спроба авторизації користувача: %s", username)
        self.type_text(self.USERNAME_INPUT, username)
        self.type_text(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)

    @allure.step("Отримати текст повідомлення про помилку авторизації")
    def get_error_message(self) -> str:
        return self.get_text(self.ERROR_MESSAGE)

    @allure.step("Закрити повідомлення про помилку авторизації")
    def close_error_message(self) -> None:
        self.click(self.ERROR_CLOSE_BUTTON)

    @allure.step("Перевірити, чи відображається повідомлення про помилку")
    def is_error_visible(self) -> bool:
        return self.is_visible(self.ERROR_MESSAGE, timeout=2)

    @allure.step("Перевірити, що відображається форма авторизації")
    def is_login_page_displayed(self) -> bool:
        return self.is_visible(self.LOGIN_BUTTON, timeout=5)
