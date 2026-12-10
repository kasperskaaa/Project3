"""Page Object for the Swag Labs product detail page."""

import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class ProductDetailPage(BasePage):
    """Encapsulates actions and verifications on an individual product page."""

    PRODUCT_NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    PRODUCT_DESC = (By.CSS_SELECTOR, "[data-test='inventory-item-desc']")
    PRODUCT_PRICE = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    ADD_TO_CART_BTN = (By.CSS_SELECTOR, "[data-test='add-to-cart']")
    REMOVE_BTN = (By.CSS_SELECTOR, "[data-test='remove']")
    BACK_TO_PRODUCTS_BTN = (By.CSS_SELECTOR, "[data-test='back-to-products']")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")

    @allure.step("Перевірити, що відкрита детальна картка товару")
    def is_loaded(self) -> bool:
        return self.wait_for_url_contains("inventory-item.html") and self.is_visible(self.PRODUCT_NAME, timeout=5)

    @allure.step("Отримати назву товару на детальній картці")
    def get_product_name(self) -> str:
        return self.get_text(self.PRODUCT_NAME)

    @allure.step("Отримати опис товару на детальній картці")
    def get_product_description(self) -> str:
        return self.get_text(self.PRODUCT_DESC)

    @allure.step("Отримати ціну товару на детальній картці")
    def get_product_price(self) -> float:
        raw_price = self.get_text(self.PRODUCT_PRICE)
        return float(raw_price.replace("$", "").strip())

    @allure.step("Додати товар до кошика з детальної картки")
    def add_to_cart(self) -> None:
        self.logger.info("Додавання товару до кошика зі сторінки картки")
        self.click(self.ADD_TO_CART_BTN)

    @allure.step("Перевірити, що кнопка змінилася на 'Remove'")
    def is_remove_button_visible(self) -> bool:
        return self.is_visible(self.REMOVE_BTN, timeout=3)

    @allure.step("Отримати лічильник кошика зі сторінки картки товару")
    def get_cart_badge_count(self) -> int:
        if not self.is_visible(self.CART_BADGE, timeout=2):
            return 0
        return int(self.get_text(self.CART_BADGE))

    @allure.step("Повернутися до каталогу товарів (Back to products)")
    def back_to_products(self) -> None:
        self.click(self.BACK_TO_PRODUCTS_BTN)

    @allure.step("Перейти до кошика зі сторінки картки товару")
    def open_cart(self) -> None:
        self.click(self.CART_LINK)
