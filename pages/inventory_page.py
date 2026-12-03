"""Page Object for the Swag Labs inventory catalog page."""

from typing import List
import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage


class InventoryPage(BasePage):
    """Encapsulates catalog browsing, sorting, and cart actions."""

    PAGE_TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    SORT_DROPDOWN = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
    ITEM_PRICES = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")

    @staticmethod
    def _add_to_cart_locator(item_slug: str):
        return (By.CSS_SELECTOR, f"[data-test='add-to-cart-{item_slug}']")

    @allure.step("Перевірити, що відкрита сторінка каталогу товарів")
    def is_loaded(self) -> bool:
        return self.wait_for_url_contains("inventory.html") and self.get_text(self.PAGE_TITLE) == "Products"

    @allure.step("Додати товар '{item_slug}' до кошика")
    def add_item_to_cart(self, item_slug: str) -> None:
        self.logger.info("Додавання товару до кошика: %s", item_slug)
        self.click(self._add_to_cart_locator(item_slug))

    @allure.step("Отримати кількість товарів на індикаторі кошика")
    def get_cart_badge_count(self) -> int:
        if not self.is_visible(self.CART_BADGE, timeout=2):
            return 0
        return int(self.get_text(self.CART_BADGE))

    @allure.step("Відсортувати каталог за критерієм '{sort_value}'")
    def sort_products(self, sort_value: str) -> None:
        self.logger.info("Сортування каталогу: %s", sort_value)
        dropdown = self.find(self.SORT_DROPDOWN)
        Select(dropdown).select_by_value(sort_value)

    @allure.step("Отримати список цін усіх товарів у каталозі")
    def get_item_prices(self) -> List[float]:
        elements = self.find_all(self.ITEM_PRICES)
        return [float(el.text.replace("$", "").strip()) for el in elements]

    @allure.step("Перейти до кошика")
    def open_cart(self) -> None:
        self.click(self.CART_LINK)
