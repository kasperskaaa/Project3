"""Step definitions for Swag Labs login BDD feature using Page Object Model."""

from behave import given, then, when

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


@given("користувач відкриває сторінку авторизації Swag Labs")
def step_open_login_page(context):
    context.login_page = LoginPage(context.driver).open()


@when('користувач входить з логіном "{username}" та паролем "{password}"')
def step_login_with_credentials(context, username, password):
    context.login_page.login(username, password)


@then("відкривається сторінка каталогу товарів")
def step_verify_inventory_opened(context):
    inventory_page = InventoryPage(context.driver)
    assert inventory_page.is_loaded(), "Сторінка каталогу товарів не відкрилася після авторизації."


@then('відображається повідомлення про помилку "{error_text}"')
def step_verify_error_message(context, error_text):
    actual_error = context.login_page.get_error_message()
    assert error_text in actual_error, f"Очікувалося '{error_text}', отримано '{actual_error}'."
