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

    @allure.step("Відкрити сторінку авторизації Swag Labs")
    def open(self) -> "LoginPage":
        self.open_url(self.URL)
        return self

    @allure.step("Авторизуватися як користувач '{username}'")
    def login(self, username: str, password: str) -> None:
        self.logger.info("Спроба авторизації користувача: %s", username)
        if username:
            self.type_text(self.USERNAME_INPUT, username)
        if password:
            self.type_text(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)

    @allure.step("Отримати текст повідомлення про помилку авторизації")
    def get_error_message(self) -> str:
        return self.get_text(self.ERROR_MESSAGE)
