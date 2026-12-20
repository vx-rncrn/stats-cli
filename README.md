# stats-cli — калькулятор статистики

Фролов Данил, ИТ-3 · ИКМ по Python · Тема №3 · Версия 1.1.0

Публичная ссылка появится после публикации на GitHub.

Калькулятор читает числовой ряд, отбирает значения и рассчитывает статистику. Например, при обработке измерений можно сравнить среднее и медиану до и после исключения выброса. Исходный файл сохраняется.

## Запуск

Нужен Python 3.10 или новее. Выполняйте команды из корня проекта. В Linux при необходимости замените python на python3. Для самого калькулятора хватает стандартной библиотеки.

```sh
python main.py --help
python main.py -i data/values.txt --mode process --min-value 10 --max-value 20
python main.py -i data/values.txt --mode analyze --outlier-threshold 50
python main.py -i data/values.txt --mode stats
python main.py -i data/values.txt -o data/output.json -m process --outlier-threshold 50 --normalize minmax -v
python main.py -i data/input.json -m stats --max-value 10 --normalize zscore
```

Первые три команды взяты из задания №3. Четвёртая записывает нормализованные значения в data/output.json. В PowerShell файл можно открыть командой `Get-Content data/output.json`, в Linux — `cat data/output.json`. Пятая команда проверяет обработку JSON.

В stats и analyze доступны count, minimum, maximum, range, mean, median, variance и stddev. Размах равен разности максимума и минимума. Дисперсия считается по всей совокупности с делением на N. Стандартное отклонение равно её квадратному корню.

Входной ряд проходит отбор по модулю, затем по диапазону, затем нормализацию. Все три шага необязательны. minmax преобразует x в (x − min) / (max − min), zscore — в (x − среднее) / стандартное отклонение. Постоянный ряд при нормализации превращается в нули. Точность ограничена типом float. При переполнении или потере ненулевой дисперсии программа возвращает код 3.

## Данные и аргументы

В JSON передайте массив чисел `[12.5, 15.3, 14.8, 100.0, 13.9, 14.2, 15.1, 13.5]`. В TXT запишите `12.5 15.3 14.8 100.0 13.9 14.2 15.1 13.5`. Разделитель в TXT — пробельный символ, десятичный знак — точка. В обоих случаях используйте UTF-8. Для пустого набора неопределённые показатели равны null.

| Параметр | Тип | Действие |
|---|---|---|
| -i, --input | путь | Обязательный вход TXT или JSON |
| -o, --output | путь | Запись JSON в файл с заменой содержимого. Без параметра JSON выводится в консоль, как в примерах задания |
| -m, --mode | строка | Обязательный режим. process выводит числа, stats выводит все показатели, analyze добавляет числа и список шагов |
| --min-value, --min | число | Нижняя граница включительно |
| --max-value, --max | число | Верхняя граница включительно |
| --outlier-threshold | число | Оставляет значения с модулем не больше заданного порога |
| --normalize | метод | minmax или zscore после отбора |
| -v, --verbose | флаг | Включает DEBUG в консоли |
| -h, --help | флаг | Показывает справку |

Коды завершения — 0 при успехе, 1 при ошибке чтения, 2 при ошибке записи или синтаксиса команды, 3 при неверных данных. Журнал data/app.log дополняется при каждом запуске. Консоль показывает INFO, WARNING и ERROR, файл также содержит DEBUG.

## Структура

```text
stats-cli/
├── main.py, benchmark.py
├── README.md, REPORT.md, LICENSE, requirements.txt, pyproject.toml
├── data/ (values.txt, input.txt, input.json)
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

На контрольном запуске прошли 53 теста. Покрытие строк пакета statscli составило 100%. Скрипт benchmark.py запускает cProfile и timeit. Подробные результаты есть в REPORT.md. При push и pull request GitHub Actions запускает тесты с порогом покрытия 75%.

## Установка команды по желанию

```sh
python -m pip install -e .
stats-cli --help
```
