# AI-Native QA Repository (`qa-ai-project`)

Індивідуальний проєкт №3 з дисципліни **«Надійність програмно-апаратних систем»** — вбудована ШІ-система автоматизації тестування безпосередньо всередині тестового репозиторію.

## Архітектура ШІ-системи в репозиторії

```text
qa-ai-project/
├── AGENTS.md                        # Глобальний контекст репозиторію, стек, команди та обмеження
├── .mcp.json                        # Конфігурація MCP-серверів (Playwright, SQLite, GitHub) без секретів
├── .claude/
│   ├── settings.json                # Політика прав доступу та прив'язка хуків (PreToolUse, PostToolUse, Stop)
│   ├── rules/                       # Контекстні правила за директоріями та типами файлів
│   │   ├── ui-selenium-pom.md       # POM, data-test/CSS/XPath локатори, заборона time.sleep()
│   │   ├── api-requests.md          # requests, статус-коди, ізоляція даних, заборона токенів у коді
│   │   └── reporting-logging.md     # Allure steps, рівні logging, фікстури pytest
│   ├── skills/                      # Модульні QA-скіли
│   │   ├── test-design/SKILL.md     # EP, BVA, Decision Table, чек-листи та тест-кейси
│   │   ├── failure-triage/SKILL.md  # Класифікація падінь та баг-репорти Jira
│   │   └── bdd-gherkin/SKILL.md     # Генерація Gherkin .feature та кроків behave
│   ├── commands/                    # Повторно використовувані slash-команди
│   │   ├── gen-test.md              # /gen-test — генерація API / UI / BDD автотесту
│   │   ├── review-qa.md             # /review-qa — аудит коду на QA-антипатерни
│   │   └── analyze-fail.md          # /analyze-fail — тріаж падіння та баг-репорт
│   ├── agents/                      # Спеціалізовані субагенти з розмежуванням прав
│   │   ├── qa-reviewer.md           # Read-only субагент (Read, Grep, Glob)
│   │   └── test-writer.md           # Субагент-розробник (Read, Write, Edit, Bash)
│   └── hooks/                       # Детерміновані запобіжники (Guardrails)
│       ├── block_secrets.py         # PreToolUse: блокування секретів і небезпечних команд
│       ├── lint_and_check.py        # PostToolUse: flake8 + AST-перевірка QA-антипатернів
│       ├── run_affected_tests.py    # Stop: запуск pytest та behave --dry-run
│       └── run_affected_tests.sh    # Shell-обгортка для CI/Unix
├── pages/                           # Page Object Model (BasePage, LoginPage, InventoryPage, ProductDetailPage, CartPage, CheckoutPage)
├── utils/                           # Логування та генерація тестових даних
├── tests/
│   ├── ui/                          # UI автотести Swag Labs (Selenium + POM + 5 комплексних E2E-сценаріїв >10 дій)
│   └── api/                         # REST API автотести JSONPlaceholder (requests)
├── features/                        # BDD-сценарії Gherkin та кроки behave
├── .github/workflows/qa-ai-ci.yml   # GitHub Actions CI/CD пайплайн
├── Dockerfile                       # Docker-образ для запуску тестів у HEADLESS=1
├── AI_WORKFLOW_DEMO.md              # Доказ роботи системи (Proof of Work)
└── requirements.txt                 # Зафіксовані залежності
```

## Швидкий старт

### 1. Встановлення середовища
```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Запуск автотестів
```bash
# Усі тести (API + UI) у headless-режимі з результатами Allure
HEADLESS=1 pytest -v --alluredir=reports/allure-results

# Лише REST API тести
pytest tests/api -m api -v

# Лише UI тести (віконний режим локально)
pytest tests/ui -m ui -v

# BDD-сценарії Gherkin / behave
behave --dry-run
HEADLESS=1 behave
```

### 3. Перевірка детермінованих хуків та лінтера
```bash
# Перевірка стилю коду PEP 8
flake8 --max-line-length=120 pages tests utils features conftest.py .claude/hooks

# Guardrail 1: перевірка на секрети
python .claude/hooks/block_secrets.py --file tests/api/test_posts_api.py

# Guardrail 2: лінтер + QA-антипатерни (time.sleep, абсолютний XPath, відсутність assert)
python .claude/hooks/lint_and_check.py --file tests/ui/test_swag_labs_ui.py

# Guardrail 3: верифікація тестів і BDD-сценаріїв
python .claude/hooks/run_affected_tests.py --api-only
```

### 4. Генерація звіту Allure
```bash
allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report
```

### 5. Запуск у Docker
```bash
docker build -t qa-ai-project .
docker run --rm qa-ai-project
```

## Доказ роботи системи
Детальні приклади виклику `/gen-test`, реальні логи спрацювання всіх трьох хуків, таблиці тест-дизайну та Jira баг-репорт див. у файлі [`AI_WORKFLOW_DEMO.md`](AI_WORKFLOW_DEMO.md).
