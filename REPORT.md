# Итоговый проект. Калькулятор статистики

## 1. Титульная часть

| Поле | Значение |
|---|---|
| Проект | stats-cli |
| Предметная область | Обработка числовых данных |
| Автор | Фролов Данил |
| Группа | ИТ-3 |
| Репозиторий | https://github.com/vx-rncrn/stats-cli |
| Дата проверки | 20.12.2026 |
| Дата сдачи | 21.12.2026 |
| Версия | 1.1.0 |

## 2. Описание предметной области

### 2.1. Назначение

Калькулятор читает числовой ряд, отбирает значения и рассчитывает статистику. Например, при обработке измерений можно сравнить среднее и медиану до и после исключения выброса. Исходный файл сохраняется.

### 2.2. Формат

| Данные | Тип | Смысл |
|---|---|---|
| Вход | list[float] | Наблюдения в исходном порядке |
| Границы и порог | float | Условия отбора чисел |
| Выход | массив или объект JSON | Преобразованные значения или именованные показатели |

TXT удобен для ручного ввода по строкам. JSON сохраняет границы массива и позволяет проверить типы. Строки, логические значения и бесконечности в массиве отклоняются.

### 2.3. Пример

```json
[12.5, 15.3, 14.8, 100.0, 13.9, 14.2, 15.1, 13.5]
```

В исходном ряду 8 значений, среднее 24,9125 и медиана 14,5. После исключения 100,0 порогом 50 остаются 7 значений с суммой 99,3. Среднее примерно 14,1857, медиана 14,2. Медиана сдвинулась всего на 0,3. Так видна разница в чувствительности двух показателей к выбросу.

## 3. Архитектура проекта

### 3.1. Каталоги

```text
stats-cli/
├── .github/
│   └── workflows/
│       └── tests.yml
├── data/
│   ├── input.json
│   ├── input.txt
│   └── values.txt
├── examples/
│   └── demo_usage.sh
├── src/
│   └── statscli/
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── analyzer.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── transformers.py
│       ├── pipeline/
│       │   ├── __init__.py
│       │   └── processor.py
│       ├── __init__.py
│       ├── cli.py
│       └── logger.py
├── tests/
│   ├── __init__.py
│   ├── test_analyzers.py
│   ├── test_decorators.py
│   ├── test_edge_cases.py
│   ├── test_examples.py
│   ├── test_factories.py
│   └── test_pipeline.py
├── .gitignore
├── LICENSE
├── README.md
├── REPORT.md
├── benchmark.py
├── main.py
├── pyproject.toml
└── requirements.txt
```

### 3.2. Связь модулей с лабораторными

| Модуль | Задача | ЛР |
|---|---|---|
| analyzers | Dataset хранит числа и историю операций | 7, 9 |
| factories | Замыкания запоминают параметры | 8 |
| decorators | Подсчёт вызовов, журнал и замер времени | 8, 11 |
| pipeline | Выполнение шагов по порядку | 8 |
| main.py и cli.py | Точка входа, argparse, пути и коды ошибок | 10 |
| logger.py | Настройка консоли и файла | 11 |
| tests | Проверки pytest и измерение покрытия | 12 |

### 3.3. Компоненты

Фабрика create_outlier_filter(threshold) исключает числа с модулем больше порога. Формула фильтра в задании не указана, поэтому порог симметричен относительно нуля. create_range_filter(min_v, max_v) оставляет числа в заданных границах включительно. create_normalizer(method) поддерживает minmax и zscore. Фабрика create_pipeline(transforms) запоминает порядок функций. Если нормализовать данные до отбора, выброс 100 превратится в 1 и пройдёт проверку с порогом 50.

Режим stats возвращает количество, минимум, максимум, размах, среднее, медиану, дисперсию и стандартное отклонение. Дисперсия равна сумме квадратов отклонений от среднего, делённой на N. Стандартное отклонение вычисляется как корень из уже найденной дисперсии. В режиме minmax из числа вычитается минимум и результат делится на размах. В zscore вычитается среднее и результат делится на стандартное отклонение. При нулевом знаменателе нормализатор возвращает ряд нулей.

Декоратор log_calls записывает имя операции, count_calls считает вызовы result, а новый декоратор measure_time замеряет время process через perf_counter. Все три используют functools.wraps.

Конструкторы Dataset.from_string и Dataset.from_json создают объект через cls. Метод from_file выбирает один из них по расширению. Методы __len__ и __iter__ обеспечивают подсчёт элементов и перебор, __getitem__ поддерживает индексы и срезы, __str__ показывает размер, __call__ применяет конвейер и возвращает новый объект. Числа и история хранятся в кортежах.

### 3.4. Аргументы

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

## 4. Результаты тестирования

### 4.1. Сводка

| Всего | Прошли | Не прошли | Покрытие |
|---:|---:|---:|---:|
| 53 | 53 | 0 | 100% |

На Linux с Python 3.12.16 выполнены 53 проверки. Все прошли.

### 4.2. Вывод pytest

```text
python -m coverage run -m pytest -q
.....................................................                    [100%]
53 passed in 0.30s
```

### 4.3. Покрытие строк пакета statscli

```text
python -m coverage report -m
Name                                     Stmts   Miss  Cover   Missing
----------------------------------------------------------------------
src/statscli/__init__.py                     6      0   100%
src/statscli/analyzers/__init__.py           2      0   100%
src/statscli/analyzers/analyzer.py          63      0   100%
src/statscli/cli.py                         66      0   100%
src/statscli/decorators/__init__.py          2      0   100%
src/statscli/decorators/tools.py            25      0   100%
src/statscli/factories/__init__.py           2      0   100%
src/statscli/factories/transformers.py      44      0   100%
src/statscli/logger.py                      16      0   100%
src/statscli/pipeline/__init__.py            2      0   100%
src/statscli/pipeline/processor.py          14      0   100%
----------------------------------------------------------------------
TOTAL                                      242      0   100%
```

### 4.4. Область проверок

| Модуль | Проверки | Что проверяется |
|---|---:|---|
| test_factories | 12 | Диапазон, порог, нормализация |
| test_decorators | 4 | Метаданные функций, число вызовов |
| test_analyzers | 10 | Загрузка, индексы, расчёт статистики |
| test_pipeline | 2 | Шаги, история, сохранность исходных чисел |
| test_edge_cases | 22 | Ошибки, пустые данные и работа с файлами |
| test_examples | 3 | Команды из задания |
| Всего | 53 | |

Проверены независимость замыканий, порядок операций, декораторы, конструкторы, статистика, запись файлов и уровни журнала. Отдельные тесты моделируют пустой ввод, неверный формат, отсутствие файла, невозможность записи и попытку перезаписать вход. На пустом наборе среднее равно null, деление на ноль исключено. Использованы фикстуры, параметризация и pytest.raises.

В пакете не осталось непройденных исполняемых строк. Измерение не включает main.py и benchmark.py и не гарантирует проверку всех комбинаций аргументов.

## 5. Результаты профилирования

### 5.1. cProfile

Команда `python benchmark.py` создаёт набор из 10 000 чисел от 0 до 9999. Для analyze выведены пять функций с наибольшим накопленным временем. Время внешнего вызова включает вложенные вызовы.

```text
50188 function calls (50185 primitive calls) in 0.011 seconds

   Ordered by: cumulative time
   List reduced from 48 to 5 due to restriction <5>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.011    0.011 tools.py:24(wrapper)
        1    0.000    0.000    0.011    0.011 analyzer.py:69(result)
        1    0.000    0.000    0.006    0.006 statistics.py:468(mean)
        1    0.002    0.002    0.006    0.006 statistics.py:154(_sum)
    20000    0.002    0.000    0.005    0.000 statistics.py:287(_exact_ratio)
```

### 5.2. timeit

Дополнительный замер на Linux через timeit. Каждая функция получила ряд из 10 000 чисел от 0 до 9999. В таблице приведена отдельная серия из 1000 вызовов.

| Функция | 1000 вызовов, с | Один вызов, мс |
|---|---:|---:|
| Фильтр по модулю с порогом 5000 | 0,35966 | 0,35966 |
| Нормализация minmax | 0,49979 | 0,49979 |

Для каждого действия взято лучшее среднее из трёх серий по 5 запусков в памяти. Время чтения и записи файлов исключено.

```text
outliers           0.3030 мс
minmax             0.4310 мс
process            0.0243 мс
stats              4.4020 мс
analyze            4.5050 мс
stats до           5.4835 мс
stats после        4.4374 мс
```

### 5.3. Сравнение режимов

| Режим | Время одного вызова, с |
|---|---:|
| process | 0,0000243 |
| analyze | 0,0045050 |
| stats | 0,0044020 |

Проще всего работает process, который копирует значения. Режимы stats и analyze выполняют одинаковые расчёты. В analyze дополнительно формируются список значений и история. Среди функций стандартной библиотеки в профиле выделяется mean. Она использует точное суммирование через _sum.

### 5.4. Оптимизация

При отсутствии фильтров программа пропускает пустой конвейер. Это устраняет повторное создание и проверку набора. В этом замере время операции stats сократилось с 5,4835 до 4,4374 мс. Скрипт сравнивает результаты двух вариантов до замера. Для повторного анализа одной и той же выборки можно сохранять рассчитанную сводку и повторно использовать среднее.

## 6. Выводы

### 6.1. Что удалось

Удалось разделить загрузку, фильтры и вычисления и проверить их независимо.

### 6.2. Трудности

Главная трудность возникала после фильтрации, когда в наборе не оставалось чисел. В этом случае программа выдаёт предупреждение и сохраняет корректный JSON.

### 6.3. Что можно улучшить

Ограничение текущей версии - весь набор хранится в памяти. Для больших файлов полезно добавить построчное чтение TXT и отдельный расчёт сводки без хранения всех чисел.

## Приложение А. Примеры запуска

```sh
python main.py -i data/values.txt --mode process --min-value 10 --max-value 20
python main.py -i data/values.txt --mode analyze --outlier-threshold 50
python main.py -i data/values.txt --mode stats
python main.py -i data/values.txt -o data/output.json -m process --outlier-threshold 50 --normalize minmax -v
python main.py -i data/input.json -m stats --max-value 10 --normalize zscore
```

## Приложение Б. Фрагмент data/app.log

```text
[2026-12-20 14:29:53] [INFO] Калькулятор 1.1.0, режим process
[2026-12-20 14:29:53] [DEBUG] Параметры: {'input': PosixPath('data/values.txt'), 'output': PosixPath('data/output.json'), 'mode': 'process', 'min_value': None, 'max_value': None, 'outlier_threshold': 50.0, 'normalize': 'minmax', 'verbose': True}
[2026-12-20 14:29:53] [INFO] Загружено чисел: 8
[2026-12-20 14:29:53] [DEBUG] Вызов process
[2026-12-20 14:29:53] [DEBUG] outliers: осталось 7
[2026-12-20 14:29:53] [DEBUG] normalize: осталось 7
[2026-12-20 14:29:53] [DEBUG] process: 0.000043 с
[2026-12-20 14:29:53] [INFO] Готово. Результат: data/output.json
```

## Приложение В. История до обновления документации

```text
* aeb0890 docs: add GitHub repository link
* 5bb847f docs: use identical numbers in both input format examples
* 03c3e6d docs: align examples and measured results with topic 3
*   564150e feat: integrate topic 3 calculator and regression checks
|\
| * 58653f9 fix: guard variance underflow and test invalid input paths
| * 648f310 feat: implement Dataset, statistics and CLI examples for topic 3
|/
* 0d3363a docs: document usage, coverage and profiling results
* 49ea208 perf: bypass empty pipelines and benchmark modes
*   2ea0ea0 test: integrate verification suite
|\
| * e961f2c test: cover calculations and error paths with pytest and CI
|/
*   5fdc00a feat: integrate command line
|\
| * ab1843d feat: add CLI, file validation and dual logging
|/
*   92a8e99 feat: integrate analysis core
|\
| * 7177b8a feat: load TXT and JSON samples and calculate statistics
| * bf0a3be feat: add numeric filters, decorators and reusable pipeline
|/
* 14fbd9b chore: configure Python package and sample datasets
```
