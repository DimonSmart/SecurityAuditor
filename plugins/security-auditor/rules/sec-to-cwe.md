# Ориентировочный справочник SEC → CWE

Внутренние идентификаторы `SEC-001`–`SEC-074` обозначают **проверки**, а не типы обнаруженных уязвимостей. CWE описывает **классы слабостей**. Соответствие здесь примерное, не является исчерпывающим или нормативным и не доказывает наличие дефекта.

Правила использования:

- Не назначать CWE автоматически только по `SEC`: выбирать наиболее специфичный CWE после анализа конкретного механизма и доказательств.
- Один `SEC` может соответствовать нескольким CWE, а отдельные проверки не имеют единого прямого аналога.
- Не считать все перечисленные CWE одновременно присутствующими в находке; это альтернативные характерные сценарии.
- Этот файл — справочный материал. Канонические проверки: [security-code-audit-checklist.md](security-code-audit-checklist.md). Схемы агентов и workflow не изменяются.
- Справочник CWE: [MITRE CWE](https://cwe.mitre.org/).

## Аутентификация и авторизация

### SEC-001

**Обход аутентификации.** CWE: [CWE-287](https://cwe.mitre.org/data/definitions/287.html), [CWE-306](https://cwe.mitre.org/data/definitions/306.html). Неправильная или отсутствующая проверка пользователя.

### SEC-002

**Проверка токенов.** CWE: [CWE-347](https://cwe.mitre.org/data/definitions/347.html), [CWE-613](https://cwe.mitre.org/data/definitions/613.html). Непроверенная подпись токена либо недействительное завершение срока сессии; issuer/audience оцениваются по механизму.

### SEC-003

**Предсказуемые идентификаторы сессий.** CWE: [CWE-330](https://cwe.mitre.org/data/definitions/330.html). Недостаточная случайность идентификатора сессии.

### SEC-004

**Объектная авторизация (IDOR/BOLA).** CWE: [CWE-639](https://cwe.mitre.org/data/definitions/639.html), [CWE-862](https://cwe.mitre.org/data/definitions/862.html). Доступ к чужому объекту по управляемому идентификатору либо отсутствие авторизации.

### SEC-005

**Разделение разрешений по действиям.** CWE: [CWE-863](https://cwe.mitre.org/data/definitions/863.html). Неверные разрешения для конкретного действия.

### SEC-006

**Авторизация в бизнес-контексте.** CWE: [CWE-863](https://cwe.mitre.org/data/definitions/863.html), [CWE-639](https://cwe.mitre.org/data/definitions/639.html). Ошибка в контекстной или объектной авторизации.

### SEC-007

**Эскалация привилегий.** CWE: [CWE-269](https://cwe.mitre.org/data/definitions/269.html), [CWE-863](https://cwe.mitre.org/data/definitions/863.html). Избыточные права или обход проверки разрешений.

### SEC-008

**Конфликты политик доступа.** CWE: [CWE-863](https://cwe.mitre.org/data/definitions/863.html). Несогласованное применение политик разрешений.

### SEC-009

**Недостаточность клиентских проверок.** CWE: [CWE-602](https://cwe.mitre.org/data/definitions/602.html). Сервер полагается на проверки клиента.

### SEC-010

**Целостность бизнес-процессов.** CWE: [CWE-841](https://cwe.mitre.org/data/definitions/841.html). Неправильно ограничены переходы бизнес-процесса.

### SEC-011

**Подмена действующего пользователя.** CWE: [CWE-807](https://cwe.mitre.org/data/definitions/807.html). Использование недоверенной идентичности в решении о доступе.

### SEC-012

**Неоднозначная идентификация пользователей.** CWE: [CWE-287](https://cwe.mitre.org/data/definitions/287.html), [CWE-807](https://cwe.mitre.org/data/definitions/807.html). Неверная идентификация или доверие неоднозначным данным об actor.

### SEC-013

**Доступ к неопубликованным данным.** CWE: [CWE-862](https://cwe.mitre.org/data/definitions/862.html). Недостающая проверка доступа к неопубликованным материалам.

## Ввод и инъекции

### SEC-014

**Серверная валидация.** CWE: [CWE-20](https://cwe.mitre.org/data/definitions/20.html). Недостаточная проверка входных данных на сервере.

### SEC-015

**Инъекции в запросы.** CWE: [CWE-89](https://cwe.mitre.org/data/definitions/89.html), [CWE-943](https://cwe.mitre.org/data/definitions/943.html). Инъекция SQL либо другого языка запросов.

### SEC-016

**Подмена семантики поиска.** CWE: [CWE-20](https://cwe.mitre.org/data/definitions/20.html). Некорректная обработка спецсимволов и операторов поиска.

### SEC-017

**Отказ в обслуживании через регулярные выражения (ReDoS).** CWE: [CWE-1333](https://cwe.mitre.org/data/definitions/1333.html), [CWE-400](https://cwe.mitre.org/data/definitions/400.html). Чрезмерная сложность регулярного выражения или исчерпание ресурсов.

### SEC-018

**Границы числовых значений.** CWE: [CWE-1284](https://cwe.mitre.org/data/definitions/1284.html), [CWE-190](https://cwe.mitre.org/data/definitions/190.html). Непроверенное количество либо переполнение числового значения.

### SEC-019

**Некорректно закодированные данные.** CWE: [CWE-20](https://cwe.mitre.org/data/definitions/20.html), [CWE-755](https://cwe.mitre.org/data/definitions/755.html). Невалидная кодировка или неверная обработка ошибки.

### SEC-020

**Инъекции в генерируемые форматы.** CWE: [CWE-116](https://cwe.mitre.org/data/definitions/116.html), [CWE-93](https://cwe.mitre.org/data/definitions/93.html). Неэкранированный вывод; CRLF-инъекция — частный случай.

### SEC-021

**Неправильная обработка ошибок валидации.** CWE: [CWE-209](https://cwe.mitre.org/data/definitions/209.html), [CWE-755](https://cwe.mitre.org/data/definitions/755.html). Раскрытие деталей ошибки либо некорректная обработка исключения.

## XSS и отображаемое содержимое

### SEC-022

**Stored и reflected XSS.** CWE: [CWE-79](https://cwe.mitre.org/data/definitions/79.html). Исполнение сохранённого или отражённого скрипта.

### SEC-023

**DOM-based XSS.** CWE: [CWE-79](https://cwe.mitre.org/data/definitions/79.html). Исполнение скрипта через DOM.

### SEC-024

**Форматированное содержимое.** CWE: [CWE-79](https://cwe.mitre.org/data/definitions/79.html), [CWE-116](https://cwe.mitre.org/data/definitions/116.html). Опасный HTML/Markdown или некорректное экранирование.

### SEC-025

**Обход фильтрации через кодирование.** CWE: [CWE-174](https://cwe.mitre.org/data/definitions/174.html), [CWE-116](https://cwe.mitre.org/data/definitions/116.html). Двойное декодирование либо обход контекстного экранирования.

### SEC-026

**Опасные URL-схемы.** CWE: [CWE-79](https://cwe.mitre.org/data/definitions/79.html). Исполнение скрипта через опасную схему URL в HTML-контексте.

### SEC-027

**Open Redirect.** CWE: [CWE-601](https://cwe.mitre.org/data/definitions/601.html). Перенаправление на недоверенный сайт.

### SEC-028

**Активное содержимое вложенных документов.** CWE: [CWE-79](https://cwe.mitre.org/data/definitions/79.html), [CWE-94](https://cwe.mitre.org/data/definitions/94.html). Выполнение активного содержимого: скрипта либо кода.

## Файлы и файловая система

### SEC-029

**Неограниченная загрузка файлов.** CWE: [CWE-434](https://cwe.mitre.org/data/definitions/434.html), [CWE-400](https://cwe.mitre.org/data/definitions/400.html). Опасный тип загруженного файла либо неограниченный объём.

### SEC-030

**Доверие к метаданным файлов.** CWE: [CWE-20](https://cwe.mitre.org/data/definitions/20.html), [CWE-434](https://cwe.mitre.org/data/definitions/434.html). Доверие имени, типу или формату файла без проверки.

### SEC-031

**Path Traversal.** CWE: [CWE-22](https://cwe.mitre.org/data/definitions/22.html), [CWE-59](https://cwe.mitre.org/data/definitions/59.html). Path traversal либо неправильная обработка символических ссылок.

### SEC-032

**Ошибки проверки границ каталогов.** CWE: [CWE-22](https://cwe.mitre.org/data/definitions/22.html), [CWE-59](https://cwe.mitre.org/data/definitions/59.html). Обход границы корневого каталога, в том числе через ссылки.

### SEC-033

**Авторизация файловых операций.** CWE: [CWE-862](https://cwe.mitre.org/data/definitions/862.html), [CWE-863](https://cwe.mitre.org/data/definitions/863.html). Отсутствие или ошибочность проверки доступа к файлам.

### SEC-034

**Безопасность обработки документов.** CWE: [CWE-611](https://cwe.mitre.org/data/definitions/611.html), [CWE-918](https://cwe.mitre.org/data/definitions/918.html), [CWE-94](https://cwe.mitre.org/data/definitions/94.html). XXE, SSRF или выполнение кода при обработке документа.

### SEC-035

**Последовательность проверок и операций.** CWE: [CWE-367](https://cwe.mitre.org/data/definitions/367.html). Изменение файла между проверкой и использованием (TOCTOU).

## Сеть и исходящие запросы

### SEC-036

**Server-Side Request Forgery (SSRF).** CWE: [CWE-918](https://cwe.mitre.org/data/definitions/918.html). SSRF.

### SEC-037

**Обход сетевых ограничений.** CWE: [CWE-918](https://cwe.mitre.org/data/definitions/918.html), [CWE-20](https://cwe.mitre.org/data/definitions/20.html). Обход запрета сетевых адресов/направлений; зависит от механизма.

### SEC-038

**Утечка токенов при исходящих запросах.** CWE: [CWE-201](https://cwe.mitre.org/data/definitions/201.html), [CWE-522](https://cwe.mitre.org/data/definitions/522.html). Передача токена недоверенному адресату либо слабая защита credentials.

### SEC-039

**Проверка TLS-сертификатов.** CWE: [CWE-295](https://cwe.mitre.org/data/definitions/295.html). Неправильная валидация TLS-сертификата.

### SEC-040

**Нешифрованный транспорт.** CWE: [CWE-319](https://cwe.mitre.org/data/definitions/319.html). Передача конфиденциальных данных без шифрования.

### SEC-041

**Хранение токенов на клиенте.** CWE: [CWE-922](https://cwe.mitre.org/data/definitions/922.html), [CWE-312](https://cwe.mitre.org/data/definitions/312.html). Ненадёжное хранение чувствительных данных на клиенте.

### SEC-042

**Некорректное построение URL.** CWE: [CWE-116](https://cwe.mitre.org/data/definitions/116.html), [CWE-601](https://cwe.mitre.org/data/definitions/601.html), [CWE-918](https://cwe.mitre.org/data/definitions/918.html). Некорректное формирование URL; тип CWE зависит от последствий.

## Конфигурация и развёртывание

### SEC-043

**Секреты в коде и конфигурации.** CWE: [CWE-798](https://cwe.mitre.org/data/definitions/798.html), [CWE-321](https://cwe.mitre.org/data/definitions/321.html). Встроенные credentials или криптографические ключи.

### SEC-044

**Несогласованность окружений.** CWE: [CWE-1188](https://cwe.mitre.org/data/definitions/1188.html). Опасный default одного из окружений; единого CWE для любого drift нет.

### SEC-045

**Небезопасные значения по умолчанию.** CWE: [CWE-1188](https://cwe.mitre.org/data/definitions/1188.html). Инициализация с небезопасным значением по умолчанию.

### SEC-046

**Избыточные правила CORS.** CWE: [CWE-942](https://cwe.mitre.org/data/definitions/942.html). Небезопасная междоменная политика.

### SEC-047

**Недостающие HTTP security headers.** CWE: —. Прямого универсального CWE нет: отсутствие конкретного заголовка само по себе не всегда уязвимость; классифицировать подтверждённый обход защиты.

### SEC-048

**Открытые диагностические интерфейсы.** CWE: [CWE-489](https://cwe.mitre.org/data/definitions/489.html), [CWE-306](https://cwe.mitre.org/data/definitions/306.html). Активный debug-код либо незакрытый служебный endpoint.

### SEC-049

**Раскрытие конфигурации клиенту.** CWE: [CWE-201](https://cwe.mitre.org/data/definitions/201.html), [CWE-200](https://cwe.mitre.org/data/definitions/200.html). Раскрытие чувствительной конфигурации в клиентском ответе.

### SEC-050

**Безопасность CI/CD.** CWE: [CWE-798](https://cwe.mitre.org/data/definitions/798.html), [CWE-552](https://cwe.mitre.org/data/definitions/552.html). Секреты в автоматизации или опубликованные служебные файлы; единого CWE для всей CI/CD безопасности нет.

## Мобильные приложения и WebView

### SEC-051

**Источник сообщений WebView.** CWE: [CWE-940](https://cwe.mitre.org/data/definitions/940.html), [CWE-346](https://cwe.mitre.org/data/definitions/346.html). Непроверенный отправитель сообщений WebView.

### SEC-052

**Навигация WebView.** CWE: [CWE-601](https://cwe.mitre.org/data/definitions/601.html), [CWE-939](https://cwe.mitre.org/data/definitions/939.html). Небезопасная навигация или разрешения обработчика собственной URL-схемы.

### SEC-053

**Доступ WebView к локальным ресурсам.** CWE: [CWE-552](https://cwe.mitre.org/data/definitions/552.html), [CWE-862](https://cwe.mitre.org/data/definitions/862.html). Неправомерный доступ WebView к локальным ресурсам.

### SEC-054

**Разрешения устройства.** CWE: [CWE-250](https://cwe.mitre.org/data/definitions/250.html), [CWE-269](https://cwe.mitre.org/data/definitions/269.html). Предоставление лишних полномочий устройству или процессу.

### SEC-055

**Mixed content, cookies и резервное копирование.** CWE: [CWE-319](https://cwe.mitre.org/data/definitions/319.html), [CWE-614](https://cwe.mitre.org/data/definitions/614.html), [CWE-922](https://cwe.mitre.org/data/definitions/922.html). Mixed content, небезопасный cookie или хранение; контекст обязателен.

### SEC-056

**SSL pinning и доверие сертификатам.** CWE: [CWE-295](https://cwe.mitre.org/data/definitions/295.html). Неправильная валидация сертификата; отсутствие pinning само по себе не дефект.

### SEC-057

**Корректность условий защиты.** CWE: [CWE-693](https://cwe.mitre.org/data/definitions/693.html). Отказ защитного механизма из-за логики/настроек; зависит от причины.

### SEC-058

**Специальные URL и форматы.** CWE: [CWE-20](https://cwe.mitre.org/data/definitions/20.html), [CWE-939](https://cwe.mitre.org/data/definitions/939.html). Непроверенная собственная URL-схема либо неверный ввод.

## AI, LLM и инструменты

### SEC-059

**Prompt Injection.** CWE: [CWE-1427](https://cwe.mitre.org/data/definitions/1427.html). Недоверенный текст может подменять инструкции модели.

### SEC-060

**Разделение доверенных инструкций и данных.** CWE: [CWE-1427](https://cwe.mitre.org/data/definitions/1427.html). Недоверенные данные ошибочно интерпретируются как инструкции.

### SEC-061

**Авторизация AI-функциональности.** CWE: [CWE-862](https://cwe.mitre.org/data/definitions/862.html), [CWE-863](https://cwe.mitre.org/data/definitions/863.html). Отсутствующая или неправильная авторизация AI-функций.

### SEC-062

**Безопасность инструментов и протоколов вызова.** CWE: [CWE-862](https://cwe.mitre.org/data/definitions/862.html), [CWE-269](https://cwe.mitre.org/data/definitions/269.html). Недостаточный контроль доступа или избыточные полномочия инструментов.

### SEC-063

**Изоляция внешнего содержимого.** CWE: [CWE-1427](https://cwe.mitre.org/data/definitions/1427.html), [CWE-94](https://cwe.mitre.org/data/definitions/94.html). Недоверенный вывод интерпретируется как инструкция или код.

### SEC-064

**Ограничения ресурсоёмких AI-операций.** CWE: [CWE-400](https://cwe.mitre.org/data/definitions/400.html), [CWE-770](https://cwe.mitre.org/data/definitions/770.html). Неограниченная стоимость или частота AI-операций.

## Журналы, ошибки и конфиденциальность

### SEC-065

**Утечки через журналы.** CWE: [CWE-532](https://cwe.mitre.org/data/definitions/532.html). Чувствительные сведения попадают в журналы.

### SEC-066

**Избыточная диагностика.** CWE: [CWE-215](https://cwe.mitre.org/data/definitions/215.html). Чувствительные сведения попадают в отладочную информацию.

### SEC-067

**Раскрытие внутренних ошибок.** CWE: [CWE-209](https://cwe.mitre.org/data/definitions/209.html). Чувствительные данные раскрываются через сообщение об ошибке.

### SEC-068

**Изоляция кэшированных данных.** CWE: [CWE-524](https://cwe.mitre.org/data/definitions/524.html). Чувствительные данные сохраняются в неправильно изолированном кэше.

### SEC-069

**Корректные ошибки доступа.** CWE: [CWE-203](https://cwe.mitre.org/data/definitions/203.html), [CWE-209](https://cwe.mitre.org/data/definitions/209.html). Наблюдаемое различие ответов или раскрытие деталей ошибки.

## Устойчивость и отказоустойчивость

### SEC-070

**Неограниченный объём операций.** CWE: [CWE-400](https://cwe.mitre.org/data/definitions/400.html), [CWE-770](https://cwe.mitre.org/data/definitions/770.html). Исчерпание ресурсов из-за неограниченной выборки или операции.

### SEC-071

**Отсутствие ограничения частоты.** CWE: [CWE-770](https://cwe.mitre.org/data/definitions/770.html), [CWE-307](https://cwe.mitre.org/data/definitions/307.html). Отсутствие ограничения ресурсов или числа попыток входа.

### SEC-072

**Неконтролируемые исключения.** CWE: [CWE-755](https://cwe.mitre.org/data/definitions/755.html), [CWE-248](https://cwe.mitre.org/data/definitions/248.html). Неправильно обработанное условие ошибки либо неперехваченное исключение.

### SEC-073

**Неполное исправление уязвимости.** CWE: —. Прямого CWE нет: это требование полноты исправления; классифицировать оставшийся конкретный дефект.

### SEC-074

**Принцип Fail Closed.** CWE: [CWE-636](https://cwe.mitre.org/data/definitions/636.html). Открытие доступа при отказе защитного механизма.

