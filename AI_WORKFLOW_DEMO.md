# AI Workflow Demo — Доказ роботи AI-Native QA системи (Proof of Work)

Цей документ фіксує реальні результати роботи налаштованої ШІ-інфраструктури в репозиторії `qa-ai-project`: виклик кастомної команди `/gen-test`, спрацювання детермінованих хуків-запобіжників (`PreToolUse`, `PostToolUse`, `Stop`), результати застосування скілів `test-design` та `failure-triage`, а також підсумки прогону автотестів (`pytest`, `behave`, `Allure`).

---

## 1. Приклад виклику кастомної команди `/gen-test`

**Виклик команди:**
```text
/gen-test api REST CRUD та негативні перевірки для ендпоінту /posts (GET, POST, DELETE, 404)
```

**Виконаний ШІ-агентом робочий процес (згідно з `.claude/commands/gen-test.md` та `.claude/rules/api-requests.md`):**
1. Визначено цільову директорію `tests/api/test_posts_api.py` та маркер `@pytest.mark.api`.
2. Підключено фікстури `api_session` та `api_base_url` із `conftest.py`, задано `REQUEST_TIMEOUT = 10` та ізольований генератор даних `utils/data_generator.py`.
3. Застосовано параметризацію `@pytest.mark.parametrize` для позитивних (`[1, 5, 10]`) та негативних/граничних (`[0, 99999, "nonexistent-id"]`) наборів даних.
4. Додано декоратори `@allure.feature`, `@allure.story`, `@allure.title`, `with allure.step(...)` українською мовою та логування через `utils/logger.py`.
5. Виконано верифікацію (`flake8` + `pytest tests/api -v`):

```text
tests/api/test_posts_api.py::test_get_post_by_id_returns_valid_schema[1] PASSED      [ 12%]
tests/api/test_posts_api.py::test_get_post_by_id_returns_valid_schema[5] PASSED      [ 25%]
tests/api/test_posts_api.py::test_get_post_by_id_returns_valid_schema[10] PASSED     [ 37%]
tests/api/test_posts_api.py::test_create_post_returns_201_created PASSED             [ 50%]
tests/api/test_posts_api.py::test_delete_post_returns_200 PASSED                     [ 62%]
tests/api/test_posts_api.py::test_get_nonexistent_post_returns_404[0] PASSED         [ 75%]
tests/api/test_posts_api.py::test_get_nonexistent_post_returns_404[99999] PASSED     [ 87%]
tests/api/test_posts_api.py::test_get_nonexistent_post_returns_404[nonexistent-id] PASSED [100%]

============================== 8 passed in 1.00s ==============================
```

---

## 2. Спрацювання детермінованих хуків-запобіжників (Hooks & Guardrails)

### 2.1. PreToolUse Hook — блокування секретів та небезпечних команд (`.claude/hooks/block_secrets.py`)

**Сценарій А — спроба записати API-ключ у тестовий файл:**
```bash
echo '{"tool_name":"Write","tool_input":{"file_path":"tests/api/test_bad.py","content":"api_key = \"sk-live-9876543210abcdef9876543210\""}}' | python .claude/hooks/block_secrets.py
```
**Фактичний результат (Exit Code = 2 — операцію заблоковано):**
```text
SECURITY GUARDRAIL VIOLATION:
  - [SECRET BLOCKED] OpenAI / Anthropic API Key: виявлено патерн `sk-live-9876543210abcdef...`
  - [SECRET BLOCKED] Hardcoded API Key / Token / Secret: виявлено патерн `api_key = "sk-live-98765...`
Використовуйте змінні середовища (os.getenv) замість секретів у коді.
```

**Сценарій Б — спроба виконати деструктивну команду видалення:**
```bash
python .claude/hooks/block_secrets.py --command "rm -rf tests/"
```
**Фактичний результат (Exit Code = 2 — команду заблоковано):**
```text
SECURITY GUARDRAIL VIOLATION:
  - [DANGEROUS COMMAND BLOCKED] Recursive force delete: `rm -rf tests/`
Використовуйте змінні середовища (os.getenv) замість секретів у коді.
```

### 2.2. PostToolUse Hook — виявлення `time.sleep()`, порушення POM, відсутності `assert` та помилок `flake8` (`.claude/hooks/lint_and_check.py`)

Для демонстрації створено тимчасовий файл `tests/ui/test_bad_ui.py` з типовими QA-антипатернами:
```python
import time
from selenium.webdriver.common.by import By
def test_bad(driver):
    time.sleep(3)
    el = driver.find_element(By.XPATH, '/html/body/div[1]/button')
    el.click()
```

**Фактичний результат спрацювання хука (Exit Code = 2):**
```text
CODE QUALITY HOOK FAILED:
  - tests\ui\test_bad_ui.py:4: заборонено використання time.sleep() у UI-коді — застосуйте WebDriverWait.
  - tests\ui\test_bad_ui.py: виявлено абсолютний XPath (/html/body...) — використовуйте відносні CSS/data-test локатори.
  - tests\ui\test_bad_ui.py: порушення POM — локатори By.* мають зберігатися в pages/, а не в tests/ui/.
  - tests\ui\test_bad_ui.py:3: тест `test_bad` не містить assert або pytest.raises.
  - [flake8] tests\ui\test_bad_ui.py:3:1: E302 expected 2 blank lines, found 0
  - [flake8] tests\ui\test_bad_ui.py:7:1: W391 blank line at end of file
```

На чистих файлах репозиторію хук повертає `Exit Code = 0`:
```text
[OK] Code quality hook passed для 11 файл(ів): flake8 та QA-перевірки чисті.
```

### 2.3. Stop Verification Hook — фінальна верифікація перед завершенням задачі (`.claude/hooks/run_affected_tests.py`)

```text
[VERIFY] Запуск pytest для: tests/api
============================== 8 passed in 1.00s ==============================
[VERIFY] Перевірка синтаксису BDD-сценаріїв (behave --dry-run)...
[OK] Verification hook passed: усі тести та BDD-сценарії валідні.
```

---

## 3. Результат роботи скілу `test-design` (EP + BVA + Decision Table)

**Вхідна вимога:** *Форма авторизації Swag Labs (`username`, `password`) та ендпоінт `GET /posts/{id}` (допустимі ID: `1..100`).*

### 3.1. Класи еквівалентності (Equivalence Partitioning)
| Параметр | Клас ID | Тип | Опис класу | Приклад даних |
|---|---|---|---|---|
| `username` | EP-1 | Valid | Активний зареєстрований користувач | `standard_user` |
| `username` | EP-2 | Invalid | Заблокований обліковий запис | `locked_out_user` |
| `username` | EP-3 | Invalid | Порожнє поле логіну | `""` |
| `password` | EP-4 | Valid | Коректний пароль користувача | `secret_sauce` |
| `password` | EP-5 | Invalid | Невірний або порожній пароль | `"wrong_pass_123"`, `""` |
| `post_id` | EP-6 | Valid | Ціле число у діапазоні `[1; 100]` | `1`, `5`, `10` |
| `post_id` | EP-7 | Invalid | Неіснуючий числовий або рядковий ID | `0`, `99999`, `"nonexistent-id"` |

### 3.2. Граничні значення (Boundary Value Analysis) для `GET /posts/{id}` (`Min=1`, `Max=100`)
| Параметр | `Min - 1` | `Min` | `Min + 1` | `Max - 1` | `Max` | `Max + 1` |
|---|---|---|---|---|---|---|
| `post_id` | `0` (404) | `1` (200) | `2` (200) | `99` (200) | `100` (200) | `101` (404) |

### 3.3. Таблиця рішень (Decision Table) для авторизації Swag Labs
| Умова / Дія | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| Логін непорожній | Так | Так | Так | Ні | Так |
| Пароль непорожній | Так | Так | Так | Так | Ні |
| Обліковий запис активний | Так | Ні | Так | — | — |
| Пароль співпадає | Так | Так | Ні | — | — |
| **Результат** | Перехід у `/inventory.html` | `user has been locked out` | `do not match` | `Username is required` | `Password is required` |

---

## 4. Результат роботи команди `/analyze-fail` та скілу `failure-triage` (Баг-репорт Jira)

**Вхідний лог падіння (симульований кейс для `problem_user` на Swag Labs):**
```text
FAILED tests/ui/test_swag_labs_ui.py::test_sort_products_price_low_to_high
AssertionError: Ціни мають бути відсортовані за зростанням, отримано: [29.99, 9.99, 15.99, 49.99, 7.99, 15.99]
```

**Висновок скілу `failure-triage`:**
- **Класифікація:** `Product Defect` (тест та локатор `[data-test='product-sort-container']` коректні, що підтверджується проходженням тесту для `standard_user`; дефект відтворюється у бізнес-логіці сортування для профілю `problem_user`).
- **Впевненість:** Висока.

**Згенерований баг-репорт (Jira Format):**
- **Summary:** `[Inventory] Сортування товарів за ціною (Price: low to high) не змінює порядок карток для problem_user`
- **Environment:** `Windows 11, Chrome 158 (Headless), Selenium 4.54.0, https://www.saucedemo.com/`
- **Severity:** `Major`
- **Priority:** `High`
- **Preconditions:**
  1. Відкрито вебзастосунок Swag Labs.
  2. Користувач авторизований під обліковим записом `problem_user`.
- **Steps to Reproduce:**
  1. Перейти на сторінку каталогу `/inventory.html`.
  2. У випадаючому списку сортування (`[data-test='product-sort-container']`) вибрати значення `Price (low to high)` (`lohi`).
  3. Зчитати порядок цін карток товарів на сторінці.
- **Actual Result:** Порядок товарів залишається незмінним: `[$29.99, $9.99, $15.99, $49.99, $7.99, $15.99]`.
- **Expected Result:** Товари відсортовані за зростанням ціни: `[$7.99, $9.99, $15.99, $15.99, $29.99, $49.99]`.
- **Attachments / Evidence:** `reports/allure-results/` (скріншот при падінні та URL сторінки, прикріплені автоматично хуком `conftest.py`).

---

## 5. Комплексні E2E-сценарії (>10 дій кожен)

У модулі `tests/ui/test_complex_e2e_scenarios.py` (на базі Page Objects `LoginPage`, `InventoryPage`, `ProductDetailPage`, `CartPage`, `CheckoutPage`) реалізовано **5 комплексних наскрізних сценаріїв**, кожен із яких містить **12–13 атомарних дій**, задокументованих через `@allure.step`:

| ID | Тест-функція | К-сть дій | Покритий бізнес-потік |
|---|---|---|---|
| E2E-01 | `test_e2e_01_multi_item_checkout_full_cycle` | **13 дій** | Логін → перевірка 6 товарів → сортування `lohi` → додавання 3 товарів → кошик → заповнення доставки → перевірка `Item total + Tax = Total` → `Finish` → `Back Home` → обнулення кошика |
| E2E-02 | `test_e2e_02_product_detail_cart_editing_and_cancel_recovery` | **12 дій** | Логін → сортування `za` → картка товару → перевірка опису й ціни → додавання з картки → `Back to products` → додавання 2-го товару → видалення 1-го в кошику → `Continue Shopping` → додавання 3-го → `Checkout` → `Cancel` із перевіркою збереження кошика |
| E2E-03 | `test_e2e_03_form_validation_and_error_recovery_flow` | **12 дій** | Негативна валідація порожнього логіну → закриття банера `X` → `locked_out_user` → відновлення (`standard_user`) → кошик → послідовна валідація порожніх `First Name`, `Last Name`, `Postal Code` → заповнення всіх полів → `Overview` → `Finish` |
| E2E-04 | `test_e2e_04_session_reset_logout_and_access_control` | **12 дій** | Логін → додавання 2 товарів → Burger Menu → `Reset App State` → закриття меню → перевірка `0` → `refresh` → перевірка збереження `0` → `Logout` → перевірка форми входу → прямий перехід на `/inventory.html` → перевірка блокування доступу |
| E2E-05 | `test_e2e_05_all_sort_modes_and_cross_page_price_consistency` | **12 дій** | Логін → перевірка всіх 4 режимів сортування (`az`, `za`, `lohi`, `hilo`) → вибір найдорожчого товару → картка товару (збіг назви/ціни) → додавання з картки → кошик (збіг ціни) → чекаут → перевірка `Item total == ціна каталогу` і `Total` → `Finish` |

---

## 6. Підсумок повного прогону автотестів
- **Pytest (API + UI POM + 5 комплексних E2E-сценаріїв >10 дій):** `20 passed` (8 API + 7 UI smoke/negative + 5 комплексних E2E-сценаріїв).
- **Behave (BDD Gherkin):** `1 feature passed, 3 scenarios passed, 9 steps passed`.
- **Flake8 & Quality Hook:** `0 errors`, усі 14 Python-модулів відповідають PEP 8 та QA-правилам.
- **Allure Report:** успішно згенеровано в `reports/allure-report`.
