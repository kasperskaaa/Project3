---
description: Аналізує лог падіння тесту або звіт Allure, класифікує причину та формує баг-репорт Jira або патч виправлення.
argument-hint: "<лог падіння або шлях до файлу звіту/allure-results>"
---

# Команда `/analyze-fail`

Проаналізуй падіння тесту за вхідними даними: `$ARGUMENTS`.

## Алгоритм виконання
1. Прочитай переданий лог, стектрейс або файл результату у `reports/allure-results/`.
2. Знайди відповідний тестовий файл і Page Object у репозиторії та перевір код, у якому виникла помилка.
3. Активуй скіл `failure-triage` (`.claude/skills/failure-triage/SKILL.md`):
   - визнач тип винятку, фактичний та очікуваний результати;
   - класифікуй першопричину: `Product Defect`, `Test Automation Issue` або `Flaky / Environment Issue`.
4. Згенеруй результат за шаблоном скілу:
   - для `Product Defect` — готовий Jira-баг-репорт (`Summary`, `Environment`, `Severity`, `Priority`, `Preconditions`, `Steps to Reproduce`, `Actual Result`, `Expected Result`, `Attachments`);
   - для `Test Automation Issue` / `Flaky` — точний діагноз і готовий патч виправлення.
