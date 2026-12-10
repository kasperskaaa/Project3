"""Page Object for the Swag Labs shopping cart page."""

from typing import List
import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    """Encapsulates shopping cart verification and item removal."""

    PAGE_TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    CART_ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    CART_ITEM_PRICES = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    CONTINUE_SHOPPING_BTN = (By.CSS_SELECTOR, "[data-test='continue-shopping']")
    CHECKOUT_BTN = (By.CSS_SELECTOR, "[data-test='checkout']")

    @staticmethod
    def _remove_button_locator(item_slug: str):
        return (By.CSS_SELECTOR, f"[data-test='remove-{item_slug}']")

    @allure.step("Перевірити, що відкрита сторінка кошика")
    def is_loaded(self) -> bool:
        return self.wait_for_url_contains("cart.html") and self.get_text(self.PAGE_TITLE) == "Your Cart"

    @allure.step("Отримати перелік назв товарів у кошику")
    def get_cart_item_names(self) -> List[str]:
        if not self.is_visible(self.CART_ITEM_NAMES, timeout=2):
            return []
        elements = self.find_all(self.CART_ITEM_NAMES)
        return [el.text.strip() for el in elements]

    @allure.step("Отримати перелік цін товарів у кошику")
    def get_cart_item_prices(self) -> List[float]:
        if not self.is_visible(self.CART_ITEM_PRICES, timeout=2):
            return []
        elements = self.find_all(self.CART_ITEM_PRICES)
        return [float(el.text.replace("$", "").strip()) for el in elements]

    @allure.step("Видалити товар '{item_slug}' із кошика")
    def remove_item(self, item_slug: str) -> None:
        self.logger.info("Видалення товару з кошика: %s", item_slug)
        self.click(self._remove_button_locator(item_slug))

    @allure.step("Отримати кількість товарів на індикаторі кошика")
    def get_cart_badge_count(self) -> int:
        if not self.is_visible(self.CART_BADGE, timeout=2):
            return 0
        return int(self.get_text(self.CART_BADGE))

    @allure.step("Повернутися до каталогу товарів (Continue Shopping)")
    def continue_shopping(self) -> None:
        self.click(self.CONTINUE_SHOPPING_BTN)

    @allure.step("Перейти до оформлення замовлення (Checkout)")
    def proceed_to_checkout(self) -> None:
        self.click(self.CHECKOUT_BTN)
