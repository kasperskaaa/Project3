# AGENTS.md — AI-Native QA Repository Instructions

## 1. Призначення репозиторію
Цей репозиторій реалізує **AI-Native QA Framework** для автоматизованого тестування вебзастосунку **Swag Labs** (`https://www.saucedemo.com/`) та публічного REST API **JSONPlaceholder** (`https://jsonplaceholder.typicode.com`).
Інструкції цього файлу є обов'язковим глобальним контекстом для всіх ШІ-агентів, субагентів та автоматизованих інструментів розробки тестів.

---

## 2. Архітектура репозиторію
```text
qa-ai-project/
├── AGENTS.md                        # Головний контекст та глобальні правила для ШІ
├── .mcp.json                        # Конфігурація MCP-серверів (без секретів)
├── .claude/
│   ├── settings.json                # Права інструментів та детерміновані хуки
│   ├── rules/                       # Контекстні правила за типами файлів
│   │   ├── ui-selenium-pom.md       # Правила UI-тестів та POM
│   │   ├── api-requests.md          # Правила REST API тестів
│   │   └── reporting-logging.md     # Правила Allure, pytest та logging
│   ├── skills/                      # Модульні QA-скіли
│   │   ├── test-design/SKILL.md     # Техніки тест-дизайну (EP, BVA, Decision Table)
│   │   ├── failure-triage/SKILL.md  # Тріаж падінь та генерація баг-репортів Jira
│   │   └── bdd-gherkin/SKILL.md     # Генерація BDD-сценаріїв Gherkin / behave
│   ├── commands/                    # Кастомні slash-команди
│   │   ├── gen-test.md              # /gen-test — генерація API/UI/BDD тестів
│   │   ├── review-qa.md             # /review-qa — аудит тестів на QA-антипатерни
│   │   └── analyze-fail.md          # /analyze-fail — аналіз падінь та баг-репорт
│   ├── agents/                      # Спеціалізовані субагенти
│   │   ├── qa-reviewer.md           # Read-only субагент-рев'юер
│   │   └── test-writer.md           # Субагент-розробник тестів
│   └── hooks/                       # Детерміновані хуки-запобіжники
│       ├── block_secrets.py         # PreToolUse: блокування секретів і небезпечних команд
│       ├── lint_and_check.py        # PostToolUse: flake8 + перевірка QA-антипатернів
│       ├── run_affected_tests.py    # Stop / Verification: запуск тестів і behave --dry-run
│       └── run_affected_tests.sh    # Shell-обгортка для Linux/macOS/CI
├── pages/                           # Page Object класи (BasePage, LoginPage, InventoryPage, ProductDetailPage, CartPage, CheckoutPage)
├── utils/                           # Генерація тестових даних та конфігурація логування
├── tests/
│   ├── ui/                          # UI автотести (Selenium + POM + pytest)
│   └── api/                         # REST API автотести (requests + pytest)
├── features/                        # BDD-сценарії Gherkin та кроки behave
│   ├── steps/
│   └── environment.py
├── .github/workflows/qa-ai-ci.yml   # CI/CD пайплайн GitHub Actions
├── Dockerfile                       # Контейнер для запуску тестів у HEADLESS=1
├── conftest.py                      # Фікстури pytest, WebDriver, Allure-скріншоти
├── pytest.ini                       # Конфігурація pytest та маркерів
├── requirements.txt                 # Зафіксовані залежності Python
├── AI_WORKFLOW_DEMO.md              # Доказ роботи ШІ-системи (Proof of Work)
└── README.md                        # Документація проєкту
```

---

## 3. Технологічний стек
- **Мова:** Python 3.11+
- **Тестовий раннер:** `pytest`
- **UI-автоматизація:** `selenium`, `webdriver-manager` (Chrome / Chromium)
- **API-автоматизація:** `requests`
- **BDD:** `behave`, `allure-behave`
- **Звітність:** `allure-pytest`, Allure CLI
- **Якість коду:** `flake8` (PEP 8, max-line-length = 120)
- **Контейнеризація та CI/CD:** Docker, GitHub Actions

---

## 4. Основні команди запуску
```bash
# Встановлення залежностей
pip install -r requirements.txt

# Запуск усіх тестів (UI + API) із генерацією результатів Allure
pytest --alluredir=reports/allure-results

# Запуск лише API-тестів
pytest tests/api -m api -v

# Запуск лише UI-тестів (у headless-режимі)
HEADLESS=1 pytest tests/ui -m ui -v

# Валідація синтаксису BDD-сценаріїв (dry-run) та запуск behave
behave --dry-run
HEADLESS=1 behave

# Статичний аналіз коду
flake8 pages tests utils features conftest.py

# Перегляд або генерація HTML-звіту Allure
allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report
```

---

## 5. Глобальні обмеження та стандарти (Guardrails)
1. **Заборона секретів у коді:** Ніколи не записуйте API-ключі, токени або реальні паролі у код. Використовуйте змінні середовища (`os.getenv`) або тестові константи з `.env` / тестових стендів.
2. **Заборона `time.sleep()`:** У UI-тестах та Page Object класах дозволені виключно явні очікування (`WebDriverWait` + `expected_conditions`).
3. **Суворий Page Object Model:** Тести в `tests/ui/` не мають містити прямих селекторів (`By.ID`, `By.CSS_SELECTOR`, `By.XPATH`) — лише виклики бізнес-методів класів із `pages/`.
4. **Обов'язкові перевірки (`assert`):** Кожен тестовий метод повинен містити явну перевірку очікуваного результату (`assert` або `pytest.raises`).
5. **Ізоляція тестів:** Тести не повинні залежати від порядку виконання чи спільного змінюваного стану.
6. **Керування браузером:** Режим `HEADLESS` контролюється змінною середовища (`HEADLESS=0` локально за замовчуванням, `HEADLESS=1` у CI/Docker). Менеджер паролів Chrome завжди вимкнений.
7. **Мова звітності:** Декоратори `@allure.step`, `@allure.title`, `@allure.feature` та повідомлення `assert` оформлюються зрозумілою українською мовою.
8. **Верифікація перед завершенням:** Жодна зміна не вважається завершеною до проходження `flake8`, детермінованих хуків, `pytest` та `behave --dry-run`.
