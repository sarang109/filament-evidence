# Contribution ledger: galaxy-io/filament

Contributor: `sarang109` · generated 2026-12-20 · every row is verifiable against `code/` (mirror) and the JSON exports.

| # | Type | Title | State | Created | Merged | Commits by me | Comments by others | Release credit | Link | Full transcript |
|---|------|-------|-------|---------|--------|---------------|--------------------|----------------|------|-----------------|
| 977 | PR | fix(mysql): decode non-UTF-8 text columns in CDC | merged | 2026-12-15 | 2026-12-15 | 2 | 5 | v0.66.0 | https://github.com/galaxy-io/filament/pull/977 | [pull-requests/00977.md](pull-requests/00977.md) |
| 978 | PR | fix(tracker): keep the CDC stream position when the control plane restarts before run completion | open | 2026-12-15 | - | 7 | 10 | - | https://github.com/galaxy-io/filament/pull/978 | [pull-requests/00978.md](pull-requests/00978.md) |
| 980 | Issue | [feature]: Quarantine bad rows instead of failing the run | open | 2026-12-15 | - | 0 | 2 | - | https://github.com/galaxy-io/filament/issues/980 | [issues/00980.md](issues/00980.md) |
| 1000 | PR | fix(postgres): release replication slots left by failed runs and deleted pipelines | open | 2026-12-16 | - | 3 | 10 | - | https://github.com/galaxy-io/filament/pull/1000 | [pull-requests/01000.md](pull-requests/01000.md) |
| 1008 | PR | fix(mysql): refuse statement-logged writes and fix two CDC startup failures | open | 2026-12-17 | - | 4 | 6 | - | https://github.com/galaxy-io/filament/pull/1008 | [pull-requests/01008.md](pull-requests/01008.md) |
| 1009 | PR | feat(mariadb): add MariaDB source and sink | open | 2026-12-17 | - | 14 | 19 | - | https://github.com/galaxy-io/filament/pull/1009 | [pull-requests/01009.md](pull-requests/01009.md) |
| 1037 | PR | feat: quarantine invalid rows in bounded runs | open | 2026-12-19 | - | 5 | 16 | - | https://github.com/galaxy-io/filament/pull/1037 | [pull-requests/01037.md](pull-requests/01037.md) |

## Commits authored by me

| Date | SHA | Subject | PR(s) | On main | First release |
|---|---|---|---|---|---|
| 2026-12-15 | `06aa05f3` | Implement character set decoding for MySQL binlog text columns | #977 | no | - |
| 2026-12-15 | `bdcf93b7` | fix(mysql): decode non-UTF-8 text columns in CDC (#977) | #977 | yes | v0.66.0 |
| 2026-12-15 | `b810b326` | feat(tracker): implement durable stream position handling and add tests for checkpoint persistence | #978 | no | - |
| 2026-12-15 | `bcfc982e` | fix(tracker): address review of the CDC stream position change | #978 | no | - |
| 2026-12-15 | `9a4e9c4f` | fix(tracker): record a held resource once and clear discarded positions | #978 | no | - |
| 2026-12-15 | `9efc4ddd` | fix(tracker): clear a discarded position only for a held routed stream | #978 | no | - |
| 2026-12-15 | `8005ae45` | fix(tracker): drop a lost attempt's positions when the run restarts | #978 | no | - |
| 2026-12-15 | `63b31e3f` | refactor(tracker): split the resource.failed fold out of applyWithSeq | #978 | no | - |
| 2026-12-15 | `6ff1aad7` | fix(tracker): forget a remembered position when no saved position remains | #978 | no | - |
| 2026-12-16 | `2d4be28b` | feat(streamrelease): implement stream consumer release mechanism | #1000 | no | - |
| 2026-12-16 | `a9bf3c4c` | fix(replication): prevent saving positions on retired streams and enhance error handling | #1000 | no | - |
| 2026-12-16 | `0e8a8cb4` | fix(tests): refactor heldSink to gatedSink for improved synchronization in Postgres tests | #1000 | no | - |
| 2026-12-17 | `db1d5021` | refactor(mysql): route server differences through a flavor | #1009 | no | - |
| 2026-12-17 | `229ee673` | feat(mariadb): add MariaDB source and sink | #1009 | no | - |
| 2026-12-17 | `36395422` | feat(mariadb): change data capture from the binlog | #1009 | no | - |
| 2026-12-17 | `7bac4499` | feat(mariadb): continuous stream from the binlog | #1009 | no | - |
| 2026-12-17 | `0a9faf50` | fix(mysql): refuse statement-logged loads and stored functions in CDC | #1008, #1009 | no | - |
| 2026-12-17 | `c6ddbe68` | fix(mysql): start a continuous stream's copy from an empty GTID position | #1008, #1009 | no | - |
| 2026-12-17 | `45270581` | fix(mysql): connect to the binlog in plaintext when the server has no TLS | #1008, #1009 | no | - |
| 2026-12-17 | `5e5b56d3` | docs(mysql): re-snapshot every table after a statement-logged change | #1008 | no | - |
| 2026-12-17 | `46ed41c2` | docs(mysql): re-snapshot every table after a statement-logged change | #1009 | no | - |
| 2026-12-17 | `6a42270c` | fix(mariadb): address review findings on schema and binlog checks | #1009 | no | - |
| 2026-12-19 | `f3391940` | test(mariadb): cover the reported table name with a comment marker | #1009 | no | - |
| 2026-12-19 | `0dc11169` | Enhance MariaDB connector with improved handling of executable comments, rollback scenarios, and case sensitivity | #1009 | no | - |
| 2026-12-19 | `7c12821c` | Refactor MariaDB change capture to handle rolled back changes | #1009 | no | - |
| 2026-12-19 | `dc6b6d5a` | feat(mariadb): enhance handling of identifiers and improve snapshot management in continuous streams | #1009 | no | - |
| 2026-12-19 | `321b241c` | feat: implement row quarantine functionality in pipeline | #1037 | no | - |
| 2026-12-19 | `b609b381` | fix: preserve row quarantine across retries | #1037 | no | - |
| 2026-12-19 | `56aefd84` | feat: Enhance quarantine handling and reporting | #1037 | no | - |
| 2026-12-19 | `92ef4cc9` | fix: harden row quarantine replay and reporting | #1037 | no | - |
| 2026-12-20 | `6e9b7b6c` | test(mariadb): enhance binlog purge validation and ensure proper error handling | #1009 | no | - |
| 2026-12-20 | `218b9e47` | feat: add max quarantined rows per resource configuration and enhance quarantine documentation | #1037 | no | - |

## Other threads I commented on, reviewed, or was @-mentioned in

| # | Type | Title | State | My comments | My reviews | Mentions of me | Link | Full transcript |
|---|------|-------|-------|-------------|------------|----------------|------|-----------------|
| 1004 | Issue | [connector]: MariaDB (Source and Sink) | open | 0 | 0 | 2 | https://github.com/galaxy-io/filament/issues/1004 | [involved/issues/01004.md](involved/issues/01004.md) |

## Release notes that credit my work

- **v0.66.0** (2026-12-15) https://github.com/galaxy-io/filament/releases/tag/v0.66.0
  - * **mysql:** decode non-UTF-8 text columns in CDC ([#977](https://github.com/galaxy-io/filament/issues/977)) ([bdcf93b](https://github.com/galaxy-io/filament/commit/bdcf93b772ceb7586d4c87d2d03215acd7ac463e))
