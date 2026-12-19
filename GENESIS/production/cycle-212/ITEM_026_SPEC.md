# GEN-PROD-026 — Создание системы хранения исходников и производственных материалов

**Исходный пункт 26:** «Создание системы хранения исходников и производственных материалов».  
**Work package:** WP01  
**Entrypoint:** `compile_storage_manifest`

## Назначение
Сформировать декларативный реестр хранилищ и материалов: местоположение, владелец, область доступа, резервирование, классификация, retention, версия и контрольная сумма. Компилятор не загружает файлы и не заявляет, что удалённое хранилище доступно.

## Вход
- `project_id`;
- `storage_reviewed`: boolean;
- `team_member_ids`: участники из GEN-PROD-020;
- `version_ids`: непустой каталог известных version_id из GEN-PROD-025; каждый material должен ссылаться на запись этого каталога;
- `storage_locations`: `storage_id`, `provider`, `uri`, `kind`, `owner_id`, `access_scope`, `encryption_at_rest`, `backup_state`, `evidence`;
- `materials`: `material_id`, `name`, `category`, `storage_id`, `locator`, `version_id`, `content_sha256`, `classification`, `retention_policy`, `evidence`;
- `decision`: человеческая аттестация.

Виды хранилищ: object_storage, version_control, shared_drive, local_workspace, archive, other. Access scope: private, team, project, public. Backup state: verified, configured, unknown, not_configured. Категории материалов: source, working, approved, delivery, archive. Классификация: public, internal, confidential, restricted.

## Правила
1. ID хранилищ и материалов уникальны; ссылки на storage_id, owner_id и version_id должны разрешаться.
2. URI хранилища допускает только https/s3/gs/az схемы; locator материала — безопасный относительный путь или URI этих схем.
3. Traversal, абсолютные локальные пути, управляющие символы и некорректные SHA-256 отклоняются.
4. Confidential/restricted материалы нельзя размещать в хранилище с access_scope=public.
5. Encryption, backup, retention и evidence фиксируются явно; неизвестное состояние не трактуется как подтверждённая защита.
6. Пустой/нерассмотренный реестр или отсутствие evidence блокируют готовность.
7. LOCKED допускается только при APPROVED с approved_by и timezone-aware approved_at.

## Выход
Storage Manifest: хранилища и материалы с классификацией, ссылками, состояниями защиты, counts, missing_fields, warnings, approval и `storage_manifest_sha256`.

## Ограничения
Компилятор не проверяет доступность URI, не скачивает и не загружает байты, не вычисляет SHA-256 по файлам, не включает шифрование/backup и не меняет права доступа. Все эти операции требуют отдельного исполнителя и проверяемого результата.

## Acceptance
- Неизвестные/повторные ID, enum, владельцы, хранилища и версии отклоняются.
- Небезопасные URI/locators и traversal отклоняются.
- Публичное хранилище не принимает confidential/restricted материалы.
- Пустые или непроверенные записи остаются NEEDS_INPUT.
- Порядок входных записей не меняет manifest hash.
