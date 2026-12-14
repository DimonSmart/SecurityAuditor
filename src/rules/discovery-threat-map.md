# Discovery threat map

Navigation index only; canonical definitions are in `rules/security-code-audit-checklist.md`. Consider every relevant class in a single primary review. Hints never exclude a class. Load detailed rules on demand.

## 1. Аутентификация и авторизация

Specialist reference: `roles/01-authentication.md`. In fast candidate review use relevant domain knowledge only, not the Finder's task/output/coverage instructions.

- SEC-001 — Обход аутентификации.
- SEC-002 — Проверка токенов.
- SEC-003 — Предсказуемые идентификаторы сессий.
- SEC-004 — Объектная авторизация (IDOR/BOLA).
- SEC-005 — Разделение разрешений по действиям.
- SEC-006 — Авторизация в бизнес-контексте.
- SEC-007 — Эскалация привилегий.
- SEC-008 — Конфликты политик доступа.
- SEC-009 — Недостаточность клиентских проверок.
- SEC-010 — Целостность бизнес-процессов.
- SEC-011 — Подмена действующего пользователя.
- SEC-012 — Неоднозначная идентификация пользователей.
- SEC-013 — Доступ к неопубликованным данным.

## 2. Входные данные и инъекции

Specialist reference: `roles/02-injection.md`. In fast candidate review use relevant domain knowledge only, not the Finder's task/output/coverage instructions.

- SEC-014 — Серверная валидация.
- SEC-015 — Инъекции в запросы.
- SEC-016 — Подмена семантики поиска.
- SEC-017 — Отказ в обслуживании через регулярные выражения (ReDoS).
- SEC-018 — Границы числовых значений.
- SEC-019 — Некорректно закодированные данные.
- SEC-020 — Инъекции в генерируемые форматы.
- SEC-021 — Неправильная обработка ошибок валидации.

## 3. XSS и отображаемое содержимое

Specialist reference: `roles/03-xss.md`. In fast candidate review use relevant domain knowledge only, not the Finder's task/output/coverage instructions.

- SEC-022 — Stored и reflected XSS.
- SEC-023 — DOM-based XSS.
- SEC-024 — Форматированное содержимое.
- SEC-025 — Обход фильтрации через кодирование.
- SEC-026 — Опасные URL-схемы.
- SEC-027 — Open Redirect.
- SEC-028 — Активное содержимое вложенных документов.

## 4. Файлы и файловая система

Specialist reference: `roles/04-files.md`. In fast candidate review use relevant domain knowledge only, not the Finder's task/output/coverage instructions.

- SEC-029 — Неограниченная загрузка файлов.
- SEC-030 — Доверие к метаданным файлов.
- SEC-031 — Path Traversal.
- SEC-032 — Ошибки проверки границ каталогов.
- SEC-033 — Авторизация файловых операций.
- SEC-034 — Безопасность обработки документов.
- SEC-035 — Последовательность проверок и операций.

## 5. URL, сеть, токены и соединения

Specialist reference: `roles/05-network.md`. In fast candidate review use relevant domain knowledge only, not the Finder's task/output/coverage instructions.

- SEC-036 — Server-Side Request Forgery (SSRF).
- SEC-037 — Обход сетевых ограничений.
- SEC-038 — Утечка токенов при исходящих запросах.
- SEC-039 — Проверка TLS-сертификатов.
- SEC-040 — Нешифрованный транспорт.
- SEC-041 — Хранение токенов на клиенте.
- SEC-042 — Некорректное построение URL.

## 6. Конфигурация и защита приложения

Specialist reference: `roles/06-configuration.md`. In fast candidate review use relevant domain knowledge only, not the Finder's task/output/coverage instructions.

- SEC-043 — Секреты в коде и конфигурации.
- SEC-044 — Несогласованность окружений.
- SEC-045 — Небезопасные значения по умолчанию.
- SEC-046 — Избыточные правила CORS.
- SEC-047 — Недостающие HTTP security headers.
- SEC-048 — Открытые диагностические интерфейсы.
- SEC-049 — Раскрытие конфигурации клиенту.
- SEC-050 — Безопасность CI/CD.

## 7. Мобильные приложения и WebView

Specialist reference: `roles/07-mobile.md`. In fast candidate review use relevant domain knowledge only, not the Finder's task/output/coverage instructions.

- SEC-051 — Источник сообщений WebView.
- SEC-052 — Навигация WebView.
- SEC-053 — Доступ WebView к локальным ресурсам.
- SEC-054 — Разрешения устройства.
- SEC-055 — Mixed content, cookies и резервное копирование.
- SEC-056 — SSL pinning и доверие сертификатам.
- SEC-057 — Корректность условий защиты.
- SEC-058 — Специальные URL и форматы.

## 8. AI, LLM и агентские инструменты

Specialist reference: `roles/08-ai.md`. In fast candidate review use relevant domain knowledge only, not the Finder's task/output/coverage instructions.

- SEC-059 — Prompt Injection.
- SEC-060 — Разделение доверенных инструкций и данных.
- SEC-061 — Авторизация AI-функциональности.
- SEC-062 — Безопасность инструментов и протоколов вызова.
- SEC-063 — Изоляция внешнего содержимого.
- SEC-064 — Ограничения ресурсоёмких AI-операций.

## 9. Журналирование, ошибки и конфиденциальность

Specialist reference: `roles/09-privacy.md`. In fast candidate review use relevant domain knowledge only, not the Finder's task/output/coverage instructions.

- SEC-065 — Утечки через журналы.
- SEC-066 — Избыточная диагностика.
- SEC-067 — Раскрытие внутренних ошибок.
- SEC-068 — Изоляция кэшированных данных.
- SEC-069 — Корректные ошибки доступа.

## 10. Устойчивость к ошибкам и исчерпанию ресурсов

Specialist reference: `roles/10-resilience.md`. In fast candidate review use relevant domain knowledge only, not the Finder's task/output/coverage instructions.

- SEC-070 — Неограниченный объём операций.
- SEC-071 — Отсутствие ограничения частоты.
- SEC-072 — Неконтролируемые исключения.
- SEC-073 — Неполное исправление уязвимости.
- SEC-074 — Принцип Fail Closed.
