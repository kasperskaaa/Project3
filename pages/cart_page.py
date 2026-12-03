"""Page Object for the Swag Labs shopping cart page."""

from typing import List
import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    """Encapsulates shopping cart verification and item removal."""

    PAGE_TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    CART_ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")

    @allure.step("Перевірити, що відкрита сторінка кошика")
    def is_loaded(self) -> bool:
        return self.wait_for_url_contains("cart.html") and self.get_text(self.PAGE_TITLE) == "Your Cart"

    @allure.step("Отримати перелік назв товарів у кошику")
    def get_cart_item_names(self) -> List[str]:
        elements = self.find_all(self.CART_ITEM_NAMES)
        return [el.text.strip() for el in elements]
