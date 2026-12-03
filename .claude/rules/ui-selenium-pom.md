---
paths:
  - "pages/**/*.py"
  - "tests/ui/**/*.py"
  - "features/**/*.py"
---

# Правила для UI-автотестів (Selenium + Page Object Model)

## 1. Архітектура Page Object Model (POM)
- Усі сторінки успадковуються від `BasePage` (`pages/base_page.py`).
- Усі локатори оголошуються виключно як константи класу (`UPPER_SNAKE_CASE`) всередині відповідного класу сторінки в `pages/`.
- У файлах `tests/ui/*.py` **заборонено** імпортувати `By`, викликати `driver.find_element` або тримати CSS/XPath-селектори. Тести викликають лише бізнес-методи сторінок (`login_page.login(...)`, `inventory_page.add_item_to_cart(...)`).

## 2. Пріоритет та якість локаторів
Використовуйте стабільні відносні локатори у такому порядку пріоритету:
1. `data-test` / `data-testid` через CSS-селектор (`[data-test='login-button']`)
2. Унікальний `id` (`By.ID`)
3. Лаконічний CSS-селектор за класом або атрибутом
4. Відносний XPath (наприклад, `//div[@class='inventory_item' and .//div[text()='Sauce Labs Backpack']]//button`)
- **Суворо заборонено:** абсолютні XPath (`/html/body/div[1]/...`), індекси без прив'язки до семантики (`//div[3]/span[2]`) та динамічні автогенеровані класи.

## 3. Очікування та стабільність
- **Суворо заборонено `time.sleep()`** у будь-якому UI-файлі (`pages/`, `tests/ui/`, `features/steps/`).
- Використовуйте лише явні очікування через `WebDriverWait` та `expected_conditions` у методах `BasePage` (`find`, `click`, `type_text`, `get_text`, `wait_for_url_contains`).
- Стандартний таймаут явного очікування — `10` секунд.

## 4. Керування браузером та фікстури
- Ініціалізація WebDriver виконується централізовано в `conftest.py` через `webdriver-manager`.
- Режим headless керується змінною середовища `HEADLESS` (`0` — віконний режим із `maximize_window()`, `1` — `--headless=new`, `--no-sandbox`, `--disable-dev-shm-usage`, `--window-size=1920,1080`).
- Завжди вимикайте вбудований менеджер паролів Chrome (`credentials_enable_service=False`, `profile.password_manager_enabled=False`).
- Кожен UI-тест маркується `@pytest.mark.ui`.
