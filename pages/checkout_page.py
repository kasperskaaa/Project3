"""Page Object for the Swag Labs multi-step checkout flow."""

import re
from typing import List
import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    """Encapsulates Checkout Step One (Info), Step Two (Overview), and Complete pages."""

    PAGE_TITLE = (By.CSS_SELECTOR, "[data-test='title']")

    # Step One: Your Information
    FIRST_NAME_INPUT = (By.CSS_SELECTOR, "[data-test='firstName']")
    LAST_NAME_INPUT = (By.CSS_SELECTOR, "[data-test='lastName']")
    POSTAL_CODE_INPUT = (By.CSS_SELECTOR, "[data-test='postalCode']")
    CONTINUE_BTN = (By.CSS_SELECTOR, "[data-test='continue']")
    CANCEL_BTN = (By.CSS_SELECTOR, "[data-test='cancel']")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    # Step Two: Overview
    ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    ITEM_SUBTOTAL_LABEL = (By.CSS_SELECTOR, "[data-test='subtotal-label']")
    TAX_LABEL = (By.CSS_SELECTOR, "[data-test='tax-label']")
    TOTAL_LABEL = (By.CSS_SELECTOR, "[data-test='total-label']")
    FINISH_BTN = (By.CSS_SELECTOR, "[data-test='finish']")

    # Step Three: Complete
    COMPLETE_HEADER = (By.CSS_SELECTOR, "[data-test='complete-header']")
    BACK_HOME_BTN = (By.CSS_SELECTOR, "[data-test='back-to-products']")

    @staticmethod
    def _extract_amount(label_text: str) -> float:
        match = re.search(r"\$([0-9]+(?:\.[0-9]{1,2})?)", label_text)
        if not match:
            raise ValueError(f"Не вдалося витягнути суму з тексту: '{label_text}'")
        return float(match.group(1))

    @allure.step("Перевірити відкриття кроку 1 оформлення замовлення (Checkout: Your Information)")
    def is_step_one_loaded(self) -> bool:
        return self.wait_for_url_contains("checkout-step-one.html") and (
            self.get_text(self.PAGE_TITLE) == "Checkout: Your Information"
        )

    @allure.step("Заповнити дані отримувача: {first_name} {last_name}, індекс {postal_code}")
    def fill_customer_info(self, first_name: str, last_name: str, postal_code: str) -> None:
        self.logger.info("Заповнення форми чекауту: %s %s (%s)", first_name, last_name, postal_code)
        self.type_text(self.FIRST_NAME_INPUT, first_name)
        self.type_text(self.LAST_NAME_INPUT, last_name)
        self.type_text(self.POSTAL_CODE_INPUT, postal_code)

    @allure.step("Натиснути кнопку 'Continue' на формі оформлення")
    def click_continue(self) -> None:
        self.click(self.CONTINUE_BTN)

    @allure.step("Натиснути кнопку 'Cancel' на формі оформлення")
    def click_cancel(self) -> None:
        self.click(self.CANCEL_BTN)

    @allure.step("Отримати текст помилки валідації форми оформлення")
    def get_error_message(self) -> str:
        return self.get_text(self.ERROR_MESSAGE)

    @allure.step("Перевірити відкриття кроку 2 оформлення замовлення (Checkout: Overview)")
    def is_overview_loaded(self) -> bool:
        return self.wait_for_url_contains("checkout-step-two.html") and (
            self.get_text(self.PAGE_TITLE) == "Checkout: Overview"
        )

    @allure.step("Отримати перелік товарів на сторінці Checkout: Overview")
    def get_summary_item_names(self) -> List[str]:
        elements = self.find_all(self.ITEM_NAMES)
        return [el.text.strip() for el in elements]

    @allure.step("Отримати підсумок вартості товарів (Item total)")
    def get_item_subtotal(self) -> float:
        return self._extract_amount(self.get_text(self.ITEM_SUBTOTAL_LABEL))

    @allure.step("Отримати суму податку (Tax)")
    def get_tax(self) -> float:
        return self._extract_amount(self.get_text(self.TAX_LABEL))

    @allure.step("Отримати фінальну суму замовлення (Total)")
    def get_total(self) -> float:
        return self._extract_amount(self.get_text(self.TOTAL_LABEL))

    @allure.step("Підтвердити замовлення (кнопка 'Finish')")
    def click_finish(self) -> None:
        self.logger.info("Завершення оформлення замовлення")
        self.click(self.FINISH_BTN)

    @allure.step("Перевірити відкриття сторінки підтвердження замовлення (Checkout: Complete!)")
    def is_complete_loaded(self) -> bool:
        return self.wait_for_url_contains("checkout-complete.html") and (
            self.get_text(self.PAGE_TITLE) == "Checkout: Complete!"
        )

    @allure.step("Отримати заголовок підтвердження замовлення")
    def get_complete_header(self) -> str:
        return self.get_text(self.COMPLETE_HEADER)

    @allure.step("Повернутися на головну сторінку каталогу (Back Home)")
    def click_back_home(self) -> None:
        self.click(self.BACK_HOME_BTN)
