# Як перевірити CI трекера

## Дефект 1. На pull request не з’являлися перевірки CI

У початковому `ci.yml` був лише тригер `push` для `main`. У [PR №20](https://github.com/0PePo0/HochuAvtomat/pull/20)
на [початковому коміті](https://github.com/0PePo0/HochuAvtomat/commit/0fafc0605633d092ba2861fe374cc2f2030c7ef6)
запустилася перевірка курсу, але серед перевірок бракувало `lint`, `test` і `build`.

Додав `pull_request:` у секцію `on` поруч із запуском після push у `main`.
У [першому прогоні CI для PR](https://github.com/0PePo0/HochuAvtomat/actions/runs/49174638232) з’явилися всі три завдання.

## Дефект 2. Завдання lint зупинялося під час налаштування Python

Кожне завдання починається на окремому runner. У `lint` пропустили крок отримання коду,
тому `setup-python` під час підготовки кешу pip не знайшов файлів залежностей.
У [журналі lint](https://github.com/0PePo0/HochuAvtomat/actions/runs/49174638232/job/151273195708)
видно повідомлення `No file ... matched to [**/requirements.txt or **/pyproject.toml] for pip`.
До команди `make lint` виконання навіть не дійшло.

Додав `actions/checkout@v7` першим кроком `lint`, перед `actions/setup-python@v7`.
Тепер runner бачить і `pyproject.toml`, і `Makefile`.

## Дефект 3. Завдання test приховувало падіння тесту

Для перевірки тимчасово змінив очікуваний статус відповіді на запит відсутньої витрати
з 404 на 200. У [журналі test](https://github.com/0PePo0/HochuAvtomat/actions/runs/49174638232/job/151273195912)
видно `assert 404 == 200` та `1 failed, 58 passed`. Попри код виходу 2, завдання
отримало статус успіху. Завдання `build` на тих самих тестах завершилося помилкою.

Прибрав `continue-on-error: true` із кроку `make test`. У [повторному прогоні](https://github.com/0PePo0/HochuAvtomat/actions/runs/49174745850)
те саме хибне очікування спричинило падіння `test`, а `lint` пройшов.
Після цього [відновив очікування 404](https://github.com/0PePo0/HochuAvtomat/commit/87351bb73af9b2e4882c4cbfd7a046cb350ef48c).
