@ui @bdd
Feature: Авторизація користувачів у Swag Labs
  Як зареєстрований покупець інтернет-магазину Swag Labs
  Я хочу увійти у свій обліковий запис за логіном та паролем
  Щоб отримати доступ до каталогу товарів або побачити зрозуміле повідомлення про помилку

  Background:
    Given користувач відкриває сторінку авторизації Swag Labs

  @smoke
  Scenario: Успішна авторизація стандартного користувача
    When користувач входить з логіном "standard_user" та паролем "secret_sauce"
    Then відкривається сторінка каталогу товарів

  @negative
  Scenario Outline: Відхилення авторизації з невалідними обліковими даними
    When користувач входить з логіном "<username>" та паролем "<password>"
    Then відображається повідомлення про помилку "<error_text>"

    Examples:
      | username        | password       | error_text                            |
      | locked_out_user | secret_sauce   | Sorry, this user has been locked out  |
      | standard_user   | invalid_secret | Username and password do not match    |
