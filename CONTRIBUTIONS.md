# Contribution ledger: galaxy-io/filament

Contributor: `sarang109` · generated 2026-12-30 · every row is verifiable against `code/` (mirror) and the JSON exports.

| # | Type | Title | State | Created | Merged | Commits by me | Comments by others | Release credit | Link | Full transcript |
|---|------|-------|-------|---------|--------|---------------|--------------------|----------------|------|-----------------|
| 977 | PR | fix(mysql): decode non-UTF-8 text columns in CDC | merged | 2026-12-15 | 2026-12-15 | 2 | 5 | v0.66.0 | https://github.com/galaxy-io/filament/pull/977 | [pull-requests/00977.md](pull-requests/00977.md) |
| 978 | PR | fix(tracker): keep the CDC stream position when the control plane restarts before run completion | open | 2026-12-15 | - | 7 | 12 | - | https://github.com/galaxy-io/filament/pull/978 | [pull-requests/00978.md](pull-requests/00978.md) |
| 980 | Issue | [feature]: Quarantine bad rows instead of failing the run | open | 2026-12-15 | - | 0 | 2 | - | https://github.com/galaxy-io/filament/issues/980 | [issues/00980.md](issues/00980.md) |
| 1000 | PR | fix(postgres): release replication slots left by failed runs and deleted pipelines | open | 2026-12-16 | - | 23 | 41 | - | https://github.com/galaxy-io/filament/pull/1000 | [pull-requests/01000.md](pull-requests/01000.md) |
| 1008 | PR | fix(mysql): refuse statement-logged writes and fix two CDC startup failures | open | 2026-12-17 | - | 4 | 6 | - | https://github.com/galaxy-io/filament/pull/1008 | [pull-requests/01008.md](pull-requests/01008.md) |
| 1009 | PR | feat(mariadb): add MariaDB source and sink | open | 2026-12-17 | - | 17 | 27 | - | https://github.com/galaxy-io/filament/pull/1009 | [pull-requests/01009.md](pull-requests/01009.md) |
| 1037 | PR | feat: quarantine invalid rows in bounded runs | open | 2026-12-19 | - | 16 | 44 | - | https://github.com/galaxy-io/filament/pull/1037 | [pull-requests/01037.md](pull-requests/01037.md) |
| 1043 | PR | fix(postgres): never land null for unchanged TOAST values in CDC | open | 2026-12-20 | - | 11 | 18 | - | https://github.com/galaxy-io/filament/pull/1043 | [pull-requests/01043.md](pull-requests/01043.md) |
| 1044 | PR | fix(postgres): refuse a replica identity index without the primary key | open | 2026-12-20 | - | 13 | 32 | - | https://github.com/galaxy-io/filament/pull/1044 | [pull-requests/01044.md](pull-requests/01044.md) |
| 1090 | Issue | [bug]: Rows deleted at the source after a killed initial CDC copy stay in the destination | open | 2026-12-28 | - | 0 | 1 | - | https://github.com/galaxy-io/filament/issues/1090 | [issues/01090.md](issues/01090.md) |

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
| 2026-12-20 | `39e2255c` | fix: reject stale heartbeats without advancing the dedup mark | #1037 | no | - |
| 2026-12-20 | `534b73c1` | feat: update tracker to handle terminal facts with later events and improve deduplication logic | #1037 | no | - |
| 2026-12-20 | `cf00da3a` | fix: record the saved run outcome so terminal retries are not lost | #1037 | no | - |
| 2026-12-20 | `5f2ac33a` | fix: keep worker outcomes over reaper failures and unknown sequences | #1037 | no | - |
| 2026-12-20 | `f823489d` | fix: redeliver tracker facts that have no stream sequence | #1037 | no | - |
| 2026-12-20 | `2a0b9706` | fix: keep in-process delivery in order when a fact is retried | #1037 | no | - |
| 2026-12-20 | `660ea6ff` | fix(postgres): never land a null for an unchanged TOAST value | #1043 | no | - |
| 2026-12-20 | `71436892` | docs(postgres): explain unchanged TOAST values and how to recover | #1043 | no | - |
| 2026-12-20 | `7d326dc3` | test(postgres): prove recovery from an unreadable TOAST update | #1043 | no | - |
| 2026-12-20 | `88e7e166` | feat(postgres): warn of tables an unchanged TOAST value can stop | #1043 | no | - |
| 2026-12-20 | `b3077218` | docs(postgres): require a replica identity that includes the primary key | #1044 | no | - |
| 2026-12-20 | `7e49b86a` | test(postgres): prove an identity index without the key is refused | #1044 | no | - |
| 2026-12-20 | `3bbc8da4` | fix(postgres): refuse a replica identity index without the primary key | #1044 | no | - |
| 2026-12-20 | `4ff9c713` | fix(postgres): name partitions and INCLUDE columns in TOAST advice | #1043 | no | - |
| 2026-12-20 | `1b692b13` | fix(postgres): keep the schema of a partition in TOAST risk warnings | #1043 | no | - |
| 2026-12-20 | `bc8c3127` | test(postgres): prove a stopped key change lands neither row | #1043 | no | - |
| 2026-12-20 | `61d5c0a6` | fix(postgres): enforce primary key inclusion in replica identity indexes and update related documentation | #1044 | no | - |
| 2026-12-20 | `ffdfe51c` | fix(postgres): enhance checks for replica identity indexes and update related tests and documentation | #1044 | no | - |
| 2026-12-21 | `c06d399a` | docs(postgres): say a NOTHING identity rejects writes instead of stopping the stream | #1044 | no | - |
| 2026-12-21 | `7d12e6b3` | docs(postgres): tell upgrading users to resync tables that landed TOAST nulls | #1043 | no | - |
| 2026-12-21 | `fe524dcd` | docs(postgres): qualify TOAST null recovery by destination and snapshot mode | #1043 | no | - |
| 2026-12-21 | `747d1a12` | docs(postgres): say a failed TOAST risk check leaves the risk unknown | #1043 | no | - |
| 2026-12-22 | `46a29470` | fix(datastore): renumber quarantine migrations after usage data | #1037 | no | - |
| 2026-12-22 | `bcffc365` | test(sqlite): assert a legacy run loads without quarantined rows | #1037 | no | - |
| 2026-12-22 | `606dbc8a` | test(sqlite): run the quarantine migration over the legacy run | #1037 | no | - |
| 2026-12-23 | `65c51b11` | Merge remote-tracking branch 'upstream/main' into fix/postgres-cdc-replica-identity-index | #1044 | no | - |
| 2026-12-23 | `b20888de` | Merge remote-tracking branch 'upstream/main' into fix/postgres-cdc-toast-recovery-894 | #1043 | no | - |
| 2026-12-23 | `9418edf1` | Merge remote-tracking branch 'upstream/main' into feat/mariadb-continuous | #1009 | no | - |
| 2026-12-23 | `175a6c98` | Merge remote-tracking branch 'upstream/main' into fix/release-replication-slots-893 | #1000 | no | - |
| 2026-12-23 | `e6eb2d1c` | test(release): take WithTenant from the identity module | #1000 | no | - |
| 2026-12-23 | `09fba8a5` | Merge remote-tracking branch 'upstream/main' into feat/row-quarantine-980 | #1037 | no | - |
| 2026-12-23 | `18f68e62` | fix(datastore): lock the stream before retiring it automatically | #1000 | no | - |
| 2026-12-23 | `912fc6b1` | fix(postgres): refuse a leaf identity without the key during a stream | #1044 | no | - |
| 2026-12-23 | `2d585374` | fix(postgres): keep a leaf check off inserts and off a held repair | #1044 | no | - |
| 2026-12-23 | `e5ba3ca8` | fix(postgres): check leaf identities beside a TOAST repair, not after it | #1044 | no | - |
| 2026-12-23 | `107a832b` | fix(postgres): keep the identity check off newer catalog features | #1044 | no | - |
| 2026-12-23 | `29587918` | fix(postgres): leave refused changes to the decoder during a TOAST repair | #1044 | no | - |
| 2026-12-23 | `5e373031` | test(postgres): say what the repair test's apply helper leaves out | #1044 | no | - |
| 2026-12-23 | `72efe249` | Merge remote-tracking branch 'upstream/main' into fix/release-replication-slots-893 | #1000 | no | - |
| 2026-12-23 | `0ded6ade` | fix(tracker): fail a late outcome on a retired replication stream | #1000 | no | - |
| 2026-12-23 | `c6aea65d` | fix(runner): stop waiting for a position a retired stream refuses | #1000 | no | - |
| 2026-12-23 | `59262787` | refactor(app): start the stream janitor with the other timers | #1000 | no | - |
| 2026-12-23 | `be9f7893` | fix(server): tail the outcome a run is stored with | #1000 | no | - |
| 2026-12-23 | `ca7fd6f9` | fix(control-plane): keep the stream of a run reaped without proof | #1000 | no | - |
| 2026-12-23 | `c0d1a796` | fix(runner): keep waiting through a failed stream read | #1000 | no | - |
| 2026-12-23 | `1d8abaa2` | fix(runner): leave the run's own stream to the control plane | #1000 | no | - |
| 2026-12-23 | `15fbc586` | fix(server): tail the tracker's decision on a late outcome | #1000 | no | - |
| 2026-12-23 | `5271d781` | fix(tracker): clear the reap hold only after the outcome folds | #1000 | no | - |
| 2026-12-23 | `0c231ae7` | fix(postgres): keep an unproven reap's stream out of every release path | #1000 | no | - |
| 2026-12-23 | `1750b63c` | docs(run-lifecycle): describe the reap hold and refused outcomes | #1000 | no | - |
| 2026-12-23 | `be16e239` | test(release): admit a run while an unproven reap holds its stream | #1000 | no | - |
| 2026-12-23 | `b6fce1ab` | docs(run-lifecycle): state the workload evidence a Kubernetes reap needs | #1000 | no | - |
| 2026-12-23 | `2d355da3` | fix(server): end a tail on the tracker's decision in any order | #1000 | no | - |
| 2026-12-23 | `5594ca6b` | fix(tracker): keep an unproven reap's cursors for the worker's outcome | #1000 | no | - |
| 2026-12-24 | `883cf7ec` | fix(runs): persist refused outcomes and expire reaped cursors | #1000 | no | - |
| 2026-12-24 | `07de11ff` | Merge upstream/main into feat/row-quarantine-980 | #1037 | no | - |
| 2026-12-25 | `1a8bc85f` | fix: keep schema review statuses and stored totals with quarantine | - | no | - |
| 2026-12-25 | `1179b06e` | Merge main and close the gaps it opened for MariaDB | #1009 | no | - |
| 2026-12-27 | `5dfcd7f9` | fix(mariadb): keep high-scale decimals and refuse ALTER IGNORE in CDC | #1009 | no | - |

## Other threads I commented on, reviewed, or was @-mentioned in

| # | Type | Title | State | My comments | My reviews | Mentions of me | Link | Full transcript |
|---|------|-------|-------|-------------|------------|----------------|------|-----------------|
| 660 | Issue | [Connectors] Claims & Tracking | open | 0 | 0 | 1 | https://github.com/galaxy-io/filament/issues/660 | [involved/issues/00660.md](involved/issues/00660.md) |
| 1004 | Issue | [connector]: MariaDB (Source and Sink) | open | 0 | 0 | 2 | https://github.com/galaxy-io/filament/issues/1004 | [involved/issues/01004.md](involved/issues/01004.md) |

## Release notes that credit my work

- **v0.71.0** (2026-12-23) https://github.com/galaxy-io/filament/releases/tag/v0.71.0
  - * **connector:** add google search console source ([#660](https://github.com/galaxy-io/filament/issues/660)) ([#800](https://github.com/galaxy-io/filament/issues/800)) ([0013733](https://github.com/galaxy-io/filament/commit/001373353b33c0d9548331267a3886f32474f22f))
  - * **connector:** add sendgrid source ([#660](https://github.com/galaxy-io/filament/issues/660)) ([#785](https://github.com/galaxy-io/filament/issues/785)) ([7f67780](https://github.com/galaxy-io/filament/commit/7f677802eea352e563281c278be4bb30b18342f6))
- **v0.66.0** (2026-12-15) https://github.com/galaxy-io/filament/releases/tag/v0.66.0
  - * **connector:** add calendly source ([#660](https://github.com/galaxy-io/filament/issues/660)) ([#702](https://github.com/galaxy-io/filament/issues/702)) ([3a862df](https://github.com/galaxy-io/filament/commit/3a862df89a510900c1abf11dfd548b2659c29f95))
  - * **connector:** add sentry source ([#660](https://github.com/galaxy-io/filament/issues/660)) ([#787](https://github.com/galaxy-io/filament/issues/787)) ([7b7d8e1](https://github.com/galaxy-io/filament/commit/7b7d8e129aedc717d8891646df0334c293230fda))
  - * **mysql:** decode non-UTF-8 text columns in CDC ([#977](https://github.com/galaxy-io/filament/issues/977)) ([bdcf93b](https://github.com/galaxy-io/filament/commit/bdcf93b772ceb7586d4c87d2d03215acd7ac463e))
- **v0.52.0** (2026-11-21) https://github.com/galaxy-io/filament/releases/tag/v0.52.0
  - * **connector:** add gitlab source ([#660](https://github.com/galaxy-io/filament/issues/660)) ([#779](https://github.com/galaxy-io/filament/issues/779)) ([9c31df0](https://github.com/galaxy-io/filament/commit/9c31df01c653e19998d0d8583a5dcdc4b1fd6d79))
  - * **connector:** add intercom source ([#660](https://github.com/galaxy-io/filament/issues/660)) ([#782](https://github.com/galaxy-io/filament/issues/782)) ([706cdfe](https://github.com/galaxy-io/filament/commit/706cdfe74ec7e2adf553421d41386a3343eabdbe))
- **v0.46.0** (2026-11-17) https://github.com/galaxy-io/filament/releases/tag/v0.46.0
  - * **connector:** add typeform source ([#660](https://github.com/galaxy-io/filament/issues/660)) ([#711](https://github.com/galaxy-io/filament/issues/711)) ([bf46770](https://github.com/galaxy-io/filament/commit/bf467707e65443bd21c7764c62cb37e6edd04403))
  - * **connector:** add zendesk source ([#660](https://github.com/galaxy-io/filament/issues/660)) ([#700](https://github.com/galaxy-io/filament/issues/700)) ([1561f35](https://github.com/galaxy-io/filament/commit/1561f35af955340aea955ca2a5a6d7ada647072e))
