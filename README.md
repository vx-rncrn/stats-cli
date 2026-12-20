# stats-cli — калькулятор статистики

Фролов Данил, ИТ-3 · ИКМ по Python · Тема №3 · Версия 1.0.0

Публичная ссылка появится после публикации на GitHub.

Калькулятор обрабатывает набор чисел из файла. Например, при проверке оценок по десятибалльной шкале можно сначала посмотреть сводку, затем исключить значения вне шкалы и повторить расчёт. Исходный файл сохраняется.

## Запуск

Нужен Python 3.10 или новее. Выполняйте команды из корня проекта. В Linux при необходимости замените python на python3. Для самого калькулятора хватает стандартной библиотеки.

```sh
python main.py --help
python main.py -i data/input.json -o data/output1.json -m stats
python main.py -i data/input.txt -o data/output2.json -m process --min 0 --max 10 -v
python main.py -i data/input.json -o data/output3.json -m stats --max 10
python main.py -i data/input.txt -o data/output4.json -m analyze --max 10
python main.py -i data/input.txt -o data/output5.json -m process --max 10 --scale 10
```

Команды последовательно создают файлы data/output1.json … data/output5.json. Для просмотра в PowerShell выполните `Get-Content data/output3.json`, в Linux — `cat data/output3.json`. Среднее после отбора равно 8.

## Данные и аргументы

В JSON передайте массив чисел `[7, 9, 8, 10, 6, 8, 50]`. В TXT запишите `7 9 8 10 6 8 50`. Разделитель в TXT — пробельный символ, десятичный знак — точка. В обоих случаях используйте UTF-8. Для пустого набора неопределённые показатели равны null.

| Параметр | Тип | Действие |
|---|---|---|
| -i, --input | путь | Обязательный вход TXT или JSON |
| -o, --output | путь | Обязательный путь для записи JSON. Существующий результат заменяется |
| -m, --mode | строка | process возвращает числа, stats считает количество, минимум, максимум и среднее, analyze вычисляет медиану и стандартное отклонение по всей совокупности |
| --min | число | Нижняя граница включительно |
| --max | число | Верхняя граница включительно |
| --scale | число | Множитель после фильтрации |
| -v, --verbose | флаг | Включает DEBUG в консоли |
| -h, --help | флаг | Показывает справку |

Коды завершения — 0 при успехе, 1 при ошибке чтения, 2 при ошибке записи или синтаксиса команды, 3 при неверных данных. Журнал data/app.log дополняется при каждом запуске. Консоль показывает INFO, WARNING и ERROR, файл также содержит DEBUG.

## Структура

```text
stats-cli/
├── main.py, benchmark.py
├── README.md, REPORT.md, LICENSE, requirements.txt, pyproject.toml
├── data/ (input.txt, input.json)
├── examples/demo_usage.sh
├── src/statscli/
│   ├── __init__.py, cli.py, logger.py
│   ├── analyzers/analyzer.py
│   ├── factories/transformers.py
│   ├── decorators/tools.py
│   └── pipeline/processor.py
├── tests/ (фабрики, декораторы, анализатор, конвейер, ошибки)
└── .github/workflows/tests.yml
```

## Проверки и профилирование

```sh
python -m pip install -r requirements.txt
python -m coverage run -m pytest -q
python -m coverage report -m
python benchmark.py
```

На контрольном запуске прошли 35 тестов. Покрытие строк пакета statscli составило 100%. Скрипт benchmark.py запускает cProfile и timeit. Подробные результаты есть в REPORT.md. При push и pull request GitHub Actions запускает тесты с порогом покрытия 70%.

## Установка команды по желанию

```sh
python -m pip install -e .
stats-cli --help
```
