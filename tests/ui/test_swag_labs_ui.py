"""UI autotests for Swag Labs built with POM, Allure steps, and parameterization."""

import allure
import pytest

from pages.cart_page import CartPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.logger import get_logger

logger = get_logger("test_swag_labs_ui")


@allure.feature("UI: Swag Labs E-Commerce")
@allure.story("Авторизація користувача")
@allure.title("Успішний вхід стандартного користувача (Happy Path)")
@pytest.mark.ui
@pytest.mark.smoke
def test_login_valid_user_opens_inventory(driver):
    login_page = LoginPage(driver).open()
    login_page.login("standard_user", "secret_sauce")

    inventory_page = InventoryPage(driver)
    assert inventory_page.is_loaded(), "Після успішного входу має відкритися сторінка каталогу Products."


@allure.feature("UI: Swag Labs E-Commerce")
@allure.story("Авторизація користувача — негативні сценарії")
@allure.title("Перевірка повідомлень про помилку для невалідних даних входу: {case_name}")
@pytest.mark.ui
@pytest.mark.negative
@pytest.mark.parametrize(
    "case_name,username,password,expected_error",
    [
        ("заблокований користувач", "locked_out_user", "secret_sauce", "Sorry, this user has been locked out"),
        ("невірний пароль", "standard_user", "wrong_pass_123", "Username and password do not match"),
        ("порожній логін", "", "secret_sauce", "Username is required"),
        ("порожній пароль", "standard_user", "", "Password is required"),
    ],
)
def test_login_invalid_credentials_shows_error(driver, case_name, username, password, expected_error):
    logger.info("Запуск негативного сценарію авторизації: %s", case_name)
    login_page = LoginPage(driver).open()
    login_page.login(username, password)

    actual_error = login_page.get_error_message()
    assert expected_error in actual_error, (
        f"Для кейсу '{case_name}' очікувалось '{expected_error}', отримано '{actual_error}'."
    )


@allure.feature("UI: Swag Labs E-Commerce")
@allure.story("Каталог та кошик")
@allure.title("Додавання товару до кошика та перевірка його наявності на сторінці Your Cart")
@pytest.mark.ui
@pytest.mark.smoke
def test_add_item_to_cart_displays_in_cart_page(driver):
    LoginPage(driver).open().login("standard_user", "secret_sauce")

    inventory_page = InventoryPage(driver)
    assert inventory_page.is_loaded(), "Каталог товарів не завантажився."

    inventory_page.add_item_to_cart("sauce-labs-backpack")
    assert inventory_page.get_cart_badge_count() == 1, "Лічильник кошика має дорівнювати 1."

    inventory_page.open_cart()
    cart_page = CartPage(driver)
    assert cart_page.is_loaded(), "Сторінка кошика не відкрилася."
    assert "Sauce Labs Backpack" in cart_page.get_cart_item_names(), (
        "Товар 'Sauce Labs Backpack' має бути присутнім у кошику."
    )


@allure.feature("UI: Swag Labs E-Commerce")
@allure.story("Сортування каталогу")
@allure.title("Сортування товарів за ціною від найнижчої до найвищої (lohi)")
@pytest.mark.ui
def test_sort_products_price_low_to_high(driver):
    LoginPage(driver).open().login("standard_user", "secret_sauce")

    inventory_page = InventoryPage(driver)
    inventory_page.sort_products("lohi")
    prices = inventory_page.get_item_prices()

    assert len(prices) > 0, "Список цін не повинен бути порожнім."
    assert prices == sorted(prices), f"Ціни мають бути відсортовані за зростанням, отримано: {prices}"
