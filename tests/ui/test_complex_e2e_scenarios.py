"""5 complex E2E scenarios (>10 actions each) for Swag Labs using strict POM and Allure."""

import allure
import pytest

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from pages.product_detail_page import ProductDetailPage
from utils.data_generator import generate_checkout_customer
from utils.logger import get_logger

logger = get_logger("test_complex_e2e_scenarios")


@allure.feature("E2E: Комплексні користувацькі сценарії (>10 дій)")
@allure.story("Сценарій 1: Повний цикл оформлення замовлення кількох товарів")
@allure.title("E2E-01 (13 дій): Сортування, додавання 3 товарів, перевірка математики чекауту та завершення замовлення")
@pytest.mark.ui
@pytest.mark.e2e
@pytest.mark.smoke
def test_e2e_01_multi_item_checkout_full_cycle(driver):
    """Complex E2E Scenario 1: 13 distinct actions from login to order completion and cart reset."""
    customer = generate_checkout_customer()
    logger.info("Старт E2E-01 з клієнтом: %s", customer)

    with allure.step("Дія 1: Відкрити сторінку авторизації Swag Labs"):
        login_page = LoginPage(driver).open()

    with allure.step("Дія 2: Авторизуватися під standard_user"):
        login_page.login("standard_user", "secret_sauce")

    with allure.step("Дія 3: Перевірити завантаження каталогу та наявність 6 товарів"):
        inventory_page = InventoryPage(driver)
        assert inventory_page.is_loaded(), "Каталог товарів не завантажився."
        assert len(inventory_page.get_item_names()) == 6, "У каталозі має бути 6 товарів."

    with allure.step("Дія 4: Відсортувати каталог за ціною (lohi) та перевірити порядок"):
        inventory_page.sort_products("lohi")
        sorted_prices = inventory_page.get_item_prices()
        assert sorted_prices == sorted(sorted_prices), f"Невірне сортування цін: {sorted_prices}"

    with allure.step("Дія 5: Додати до кошика перший товар (Sauce Labs Onesie)"):
        inventory_page.add_item_to_cart("sauce-labs-onesie")
        assert inventory_page.get_cart_badge_count() == 1

    with allure.step("Дія 6: Додати до кошика другий товар (Sauce Labs Bike Light)"):
        inventory_page.add_item_to_cart("sauce-labs-bike-light")
        assert inventory_page.get_cart_badge_count() == 2

    with allure.step("Дія 7: Додати до кошика третій товар (Sauce Labs Backpack) та перевірити лічильник (3)"):
        inventory_page.add_item_to_cart("sauce-labs-backpack")
        assert inventory_page.get_cart_badge_count() == 3

    with allure.step("Дія 8: Перейти до кошика та перевірити склад і суму цін усіх 3 товарів"):
        inventory_page.open_cart()
        cart_page = CartPage(driver)
        assert cart_page.is_loaded(), "Сторінка кошика не відкрилася."
        cart_items = cart_page.get_cart_item_names()
        assert set(cart_items) == {
            "Sauce Labs Onesie",
            "Sauce Labs Bike Light",
            "Sauce Labs Backpack",
        }, f"Неочікуваний склад кошика: {cart_items}"
        expected_subtotal = round(sum(cart_page.get_cart_item_prices()), 2)

    with allure.step("Дія 9: Перейти до оформлення замовлення (Checkout: Your Information)"):
        cart_page.proceed_to_checkout()
        checkout_page = CheckoutPage(driver)
        assert checkout_page.is_step_one_loaded(), "Крок 1 оформлення замовлення не відкрився."

    with allure.step("Дія 10: Заповнити форму доставки згенерованими даними та натиснути Continue"):
        checkout_page.fill_customer_info(
            customer["first_name"],
            customer["last_name"],
            customer["postal_code"],
        )
        checkout_page.click_continue()

    with allure.step("Дія 11: На Checkout: Overview перевірити Item total, Tax та формулу Total = Item total + Tax"):
        assert checkout_page.is_overview_loaded(), "Сторінка Checkout: Overview не відкрилася."
        assert len(checkout_page.get_summary_item_names()) == 3
        actual_subtotal = checkout_page.get_item_subtotal()
        tax = checkout_page.get_tax()
        total = checkout_page.get_total()
        assert actual_subtotal == expected_subtotal, (
            f"Очікувався subtotal {expected_subtotal}, отримано {actual_subtotal}"
        )
        assert tax > 0, "Податок Tax має бути більшим за 0."
        assert round(actual_subtotal + tax, 2) == total, f"Невірна сума Total: {actual_subtotal} + {tax} != {total}"

    with allure.step("Дія 12: Натиснути Finish та перевірити повідомлення про успішне оформлення"):
        checkout_page.click_finish()
        assert checkout_page.is_complete_loaded(), "Сторінка підтвердження замовлення не відкрилася."
        assert checkout_page.get_complete_header() == "Thank you for your order!"

    with allure.step("Дія 13: Натиснути Back Home та перевірити повернення в каталог і обнулення кошика"):
        checkout_page.click_back_home()
        assert inventory_page.is_loaded(), "Не відбулося повернення до каталогу."
        assert inventory_page.get_cart_badge_count() == 0, "Після завершення замовлення кошик має бути порожнім."


@allure.feature("E2E: Комплексні користувацькі сценарії (>10 дій)")
@allure.story("Сценарій 2: Навігація карткою товару, редагування кошика та скасування чекауту")
@allure.title("E2E-02 (12 дій): Детальна картка товару, модифікація кошика, Continue Shopping і Cancel чекауту")
@pytest.mark.ui
@pytest.mark.e2e
def test_e2e_02_product_detail_cart_editing_and_cancel_recovery(driver):
    """Complex E2E Scenario 2: 12 distinct actions covering product details, cart edits, and checkout cancel."""
    logger.info("Старт E2E-02")

    with allure.step("Дія 1: Відкрити сторінку авторизації Swag Labs"):
        login_page = LoginPage(driver).open()

    with allure.step("Дія 2: Авторизуватися під standard_user"):
        login_page.login("standard_user", "secret_sauce")
        inventory_page = InventoryPage(driver)
        assert inventory_page.is_loaded()

    with allure.step("Дія 3: Відсортувати каталог за назвою Z->A та перевірити зворотний порядок"):
        inventory_page.sort_products("za")
        names = inventory_page.get_item_names()
        assert names == sorted(names, reverse=True), f"Очікувалось сортування Z->A, отримано: {names}"

    with allure.step("Дія 4: Відкрити детальну картку товару 'Sauce Labs Fleece Jacket'"):
        inventory_page.open_product_by_name("Sauce Labs Fleece Jacket")
        detail_page = ProductDetailPage(driver)
        assert detail_page.is_loaded(), "Детальна картка товару не завантажилася."

    with allure.step("Дія 5: Перевірити назву, опис та ціну ($49.99) на картці товару"):
        assert detail_page.get_product_name() == "Sauce Labs Fleece Jacket"
        assert len(detail_page.get_product_description()) > 10
        assert detail_page.get_product_price() == 49.99

    with allure.step("Дія 6: Додати товар до кошика з картки товару та перевірити лічильник (1)"):
        detail_page.add_to_cart()
        assert detail_page.is_remove_button_visible()
        assert detail_page.get_cart_badge_count() == 1

    with allure.step("Дія 7: Повернутися до каталогу кнопкою Back to products"):
        detail_page.back_to_products()
        assert inventory_page.is_loaded()

    with allure.step("Дія 8: Додати другий товар (Sauce Labs Bolt T-Shirt) із каталогу"):
        inventory_page.add_item_to_cart("sauce-labs-bolt-t-shirt")
        assert inventory_page.get_cart_badge_count() == 2

    with allure.step("Дія 9: Відкрити кошик та видалити перший товар (Sauce Labs Fleece Jacket)"):
        inventory_page.open_cart()
        cart_page = CartPage(driver)
        assert cart_page.is_loaded()
        cart_page.remove_item("sauce-labs-fleece-jacket")
        assert cart_page.get_cart_badge_count() == 1
        assert cart_page.get_cart_item_names() == ["Sauce Labs Bolt T-Shirt"]

    with allure.step("Дія 10: Натиснути Continue Shopping та повернутися до каталогу"):
        cart_page.continue_shopping()
        assert inventory_page.is_loaded()

    with allure.step("Дія 11: Додати Sauce Labs Backpack, відкрити кошик і перевірити оновлений склад (2 товари)"):
        inventory_page.add_item_to_cart("sauce-labs-backpack")
        assert inventory_page.get_cart_badge_count() == 2
        inventory_page.open_cart()
        assert cart_page.is_loaded()
        assert set(cart_page.get_cart_item_names()) == {"Sauce Labs Bolt T-Shirt", "Sauce Labs Backpack"}

    with allure.step("Дія 12: Перейти на Checkout Step One, натиснути Cancel і перевірити збереження кошика"):
        cart_page.proceed_to_checkout()
        checkout_page = CheckoutPage(driver)
        assert checkout_page.is_step_one_loaded()
        checkout_page.click_cancel()
        assert cart_page.is_loaded()
        assert len(cart_page.get_cart_item_names()) == 2


@allure.feature("E2E: Комплексні користувацькі сценарії (>10 дій)")
@allure.story("Сценарій 3: Комплексна валідація форм авторизації та чекауту з відновленням")
@allure.title("E2E-03 (12 дій): Негативна валідація логіну та всіх полів чекауту з подальшим успішним оформленням")
@pytest.mark.ui
@pytest.mark.e2e
@pytest.mark.negative
def test_e2e_03_form_validation_and_error_recovery_flow(driver):
    """Complex E2E Scenario 3: 12 distinct actions testing login & checkout validation and recovery."""
    customer = generate_checkout_customer()
    logger.info("Старт E2E-03")

    with allure.step("Дія 1: Відкрити сторінку авторизації Swag Labs"):
        login_page = LoginPage(driver).open()

    with allure.step("Дія 2: Спробувати увійти з порожніми полями — перевірити помилку Username is required"):
        login_page.login("", "")
        assert "Username is required" in login_page.get_error_message()

    with allure.step("Дія 3: Закрити повідомлення про помилку (кнопка X) та перевірити його зникнення"):
        login_page.close_error_message()
        assert not login_page.is_error_visible(), "Повідомлення про помилку мало зникнути після закриття."

    with allure.step("Дія 4: Спробувати увійти під locked_out_user — перевірити блокування облікового запису"):
        login_page.login("locked_out_user", "secret_sauce")
        assert "Sorry, this user has been locked out" in login_page.get_error_message()

    with allure.step("Дія 5: Відновити сценарій — авторизуватися під валідним standard_user"):
        login_page.login("standard_user", "secret_sauce")
        inventory_page = InventoryPage(driver)
        assert inventory_page.is_loaded()

    with allure.step("Дія 6: Додати товар Sauce Labs Backpack до кошика"):
        inventory_page.add_item_to_cart("sauce-labs-backpack")
        assert inventory_page.get_cart_badge_count() == 1

    with allure.step("Дія 7: Відкрити кошик та перейти до форми Checkout"):
        inventory_page.open_cart()
        cart_page = CartPage(driver)
        assert cart_page.is_loaded()
        cart_page.proceed_to_checkout()
        checkout_page = CheckoutPage(driver)
        assert checkout_page.is_step_one_loaded()

    with allure.step("Дія 8: Натиснути Continue з порожньою формою — перевірити Error: First Name is required"):
        checkout_page.click_continue()
        assert "Error: First Name is required" in checkout_page.get_error_message()

    with allure.step("Дія 9: Заповнити лише First Name та натиснути Continue — перевірити Last Name is required"):
        checkout_page.fill_customer_info(customer["first_name"], "", "")
        checkout_page.click_continue()
        assert "Error: Last Name is required" in checkout_page.get_error_message()

    with allure.step("Дія 10: Додати Last Name без індексу — перевірити Error: Postal Code is required"):
        checkout_page.fill_customer_info(customer["first_name"], customer["last_name"], "")
        checkout_page.click_continue()
        assert "Error: Postal Code is required" in checkout_page.get_error_message()

    with allure.step("Дія 11: Заповнити всі поля коректно та перейти на Checkout: Overview"):
        checkout_page.fill_customer_info(
            customer["first_name"],
            customer["last_name"],
            customer["postal_code"],
        )
        checkout_page.click_continue()
        assert checkout_page.is_overview_loaded()

    with allure.step("Дія 12: Завершити замовлення (Finish) та перевірити підтвердження"):
        checkout_page.click_finish()
        assert checkout_page.is_complete_loaded()
        assert checkout_page.get_complete_header() == "Thank you for your order!"


@allure.feature("E2E: Комплексні користувацькі сценарії (>10 дій)")
@allure.story("Сценарій 4: Управління сесією, скидання стану та контроль доступу")
@allure.title("E2E-04 (12 дій): Додавання товарів, Reset App State, Logout та блокування прямого доступу до URL")
@pytest.mark.ui
@pytest.mark.e2e
def test_e2e_04_session_reset_logout_and_access_control(driver):
    """Complex E2E Scenario 4: 12 distinct actions verifying state reset, logout, and unauthorized access block."""
    logger.info("Старт E2E-04")

    with allure.step("Дія 1: Відкрити сторінку авторизації Swag Labs"):
        login_page = LoginPage(driver).open()

    with allure.step("Дія 2: Авторизуватися під standard_user"):
        login_page.login("standard_user", "secret_sauce")
        inventory_page = InventoryPage(driver)
        assert inventory_page.is_loaded()

    with allure.step("Дія 3: Додати перший товар (Sauce Labs Backpack) до кошика"):
        inventory_page.add_item_to_cart("sauce-labs-backpack")

    with allure.step("Дія 4: Додати другий товар (Sauce Labs Bike Light) та перевірити лічильник (2)"):
        inventory_page.add_item_to_cart("sauce-labs-bike-light")
        assert inventory_page.get_cart_badge_count() == 2

    with allure.step("Дія 5: Відкрити бокове меню навігації (Burger Menu)"):
        inventory_page.open_burger_menu()

    with allure.step("Дія 6: Виконати Reset App State для очищення стану кошика"):
        inventory_page.reset_app_state()

    with allure.step("Дія 7: Закрити бокове меню та перевірити обнулення лічильника кошика (0)"):
        inventory_page.close_burger_menu()
        assert inventory_page.get_cart_badge_count() == 0, "Reset App State має очистити кошик."

    with allure.step("Дія 8: Оновити сторінку (refresh) та переконатися, що кошик залишився порожнім"):
        inventory_page.refresh_page()
        assert inventory_page.get_cart_badge_count() == 0

    with allure.step("Дія 9: Відкрити бокове меню та виконати вихід із системи (Logout)"):
        inventory_page.open_burger_menu()
        inventory_page.logout()

    with allure.step("Дія 10: Перевірити перенаправлення на форму авторизації"):
        assert login_page.is_login_page_displayed(), "Після Logout має відображатися форма авторизації."

    with allure.step("Дія 11: Спробувати напряму відкрити захищений URL /inventory.html без авторизації"):
        login_page.open_url("https://www.saucedemo.com/inventory.html")

    with allure.step("Дія 12: Перевірити блокування доступу та повідомлення про необхідність входу"):
        error_text = login_page.get_error_message()
        assert "You can only access '/inventory.html' when you are logged in" in error_text, (
            f"Очікувалось повідомлення про блокування доступу, отримано: '{error_text}'"
        )


@allure.feature("E2E: Комплексні користувацькі сценарії (>10 дій)")
@allure.story("Сценарій 5: Усі режими сортування та наскрізна консистентність ціни товару")
@allure.title("E2E-05 (12 дій): 4 режими сортування та узгодженість ціни: Каталог -> Картка -> Кошик -> Чекаут")
@pytest.mark.ui
@pytest.mark.e2e
def test_e2e_05_all_sort_modes_and_cross_page_price_consistency(driver):
    """Complex E2E Scenario 5: 12 distinct actions testing all 4 sort modes and price consistency across pages."""
    customer = generate_checkout_customer()
    logger.info("Старт E2E-05")

    with allure.step("Дія 1: Відкрити сторінку авторизації Swag Labs"):
        login_page = LoginPage(driver).open()

    with allure.step("Дія 2: Авторизуватися під standard_user"):
        login_page.login("standard_user", "secret_sauce")
        inventory_page = InventoryPage(driver)
        assert inventory_page.is_loaded()

    with allure.step("Дія 3: Перевірити сортування за назвою A->Z (az)"):
        inventory_page.sort_products("az")
        names_az = inventory_page.get_item_names()
        assert names_az == sorted(names_az), f"Невірне сортування A->Z: {names_az}"

    with allure.step("Дія 4: Перевірити сортування за назвою Z->A (za)"):
        inventory_page.sort_products("za")
        names_za = inventory_page.get_item_names()
        assert names_za == sorted(names_za, reverse=True), f"Невірне сортування Z->A: {names_za}"

    with allure.step("Дія 5: Перевірити сортування за ціною від низької до високої (lohi)"):
        inventory_page.sort_products("lohi")
        prices_lohi = inventory_page.get_item_prices()
        assert prices_lohi == sorted(prices_lohi), f"Невірне сортування lohi: {prices_lohi}"

    with allure.step("Дія 6: Перевірити сортування за ціною від високої до низької (hilo)"):
        inventory_page.sort_products("hilo")
        prices_hilo = inventory_page.get_item_prices()
        assert prices_hilo == sorted(prices_hilo, reverse=True), f"Невірне сортування hilo: {prices_hilo}"

    with allure.step("Дія 7: Зафіксувати найдорожчий товар у каталозі та відкрити його детальну картку"):
        top_name = inventory_page.get_item_names()[0]
        top_price = prices_hilo[0]
        inventory_page.open_product_by_name(top_name)
        detail_page = ProductDetailPage(driver)
        assert detail_page.is_loaded()

    with allure.step("Дія 8: Перевірити точний збіг назви та ціни на детальній картці з каталогом"):
        assert detail_page.get_product_name() == top_name
        assert detail_page.get_product_price() == top_price

    with allure.step("Дія 9: Додати товар до кошика з картки та перевірити кнопку Remove і лічильник (1)"):
        detail_page.add_to_cart()
        assert detail_page.is_remove_button_visible()
        assert detail_page.get_cart_badge_count() == 1

    with allure.step("Дія 10: Перейти до кошика та перевірити точний збіг назви й ціни товару"):
        detail_page.open_cart()
        cart_page = CartPage(driver)
        assert cart_page.is_loaded()
        assert cart_page.get_cart_item_names() == [top_name]
        assert cart_page.get_cart_item_prices() == [top_price]

    with allure.step("Дія 11: Перейти на Checkout Step One, заповнити форму та відкрити Checkout: Overview"):
        cart_page.proceed_to_checkout()
        checkout_page = CheckoutPage(driver)
        assert checkout_page.is_step_one_loaded()
        checkout_page.fill_customer_info(
            customer["first_name"],
            customer["last_name"],
            customer["postal_code"],
        )
        checkout_page.click_continue()
        assert checkout_page.is_overview_loaded()

    with allure.step("Дія 12: Перевірити Item total, формулу Total та завершити замовлення"):
        assert checkout_page.get_item_subtotal() == top_price
        assert round(checkout_page.get_item_subtotal() + checkout_page.get_tax(), 2) == checkout_page.get_total()
        checkout_page.click_finish()
        assert checkout_page.is_complete_loaded()
        assert checkout_page.get_complete_header() == "Thank you for your order!"
