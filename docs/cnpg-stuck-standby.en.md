# CloudNativePG: replica stuck on a frozen former primary after node freeze

English summary of [`cnpg-stuck-standby.md`](cnpg-stuck-standby.md) (investigation, 2026-12-23) and [`b5-verification-plan.md`](b5-verification-plan.md) (verification experiment, 2026-12-25). Upstream issue: [cloudnative-pg/cloudnative-pg#12286](https://github.com/cloudnative-pg/cloudnative-pg/issues/12286).

## Setup
CloudNativePG 1.30.2, PostgreSQL 18.7, kind 0.33.0 (Kubernetes 1.37.0), 3 instances, asynchronous replication, default settings (`wal_receiver_timeout = 5s`). A writer inserts one row every 50 ms through the `-rw` Service during the whole run.

**Fault:** `docker pause` on the kind node that runs the primary, hold, then `docker unpause`. Nothing else is done.

## What happens (campaign `campaign-02`, scenario `cnpg-node-freeze`, 10 out of 10 runs, 600 s freeze)
Failover succeeded in every run with no data loss, and the operator reported the cluster as healthy. But the replica that was neither frozen nor promoted never followed the new primary.

Run 1 (`results/campaign-02/20261220-110045/run-01`, T0 = freeze):

| From T0 | Source | Event |
|---|---|---|
| 0 | events.csv | Primary's node (pg-exp-1) paused |
| +5.3 s | pg-exp-3.log | `terminating walreceiver due to timeout` |
| +5.5 s | pg-exp-3.log | Last line before ~10 minutes of silence |
| +49.8 s | operator.log | `Failing over`, new primary pg-exp-2 |
| +71 s | operator.log | `Setting primary label` on pg-exp-2 |
| +600.0 s | events.csv | Node unpaused |
| +600.5 s | pg-exp-3.log | `started streaming WAL from primary at 0/13000000 on timeline 31` (from the former primary) |
| +601.5 s | pg-exp-3.log | `End of WAL reached on timeline 31 at 0/150000A0` |
| +601.7 s → | pg-exp-3.log | Every 5 s: `requested starting point 0/15000000 on timeline 31 is not in this server's history. This server's history forked from timeline 31 at 0/13036C98` |
| +621.7 s | events.csv | Operator: cluster healthy, 3/3 ready |

The other 9 runs show the same sequence (`run-NN/after/pg-exp-3.log`).

## Verification experiment (B5, 180 s freeze, sampled every second)
Data: `results/b5-verify/20261225-030858-v1` (V1) and `results/b5-verify/20261225-040810-v2` (V2). Every second the engine read `/proc/net/tcp` in the replica pod, `pg_stat_activity` / `pg_stat_wal_receiver` on the replica, the `-rw` EndpointSlice and the `Cluster` status.

**V1: observe only (5 runs).**
- In every run the replica's WAL receiver entered the `LibpqwalreceiverConnect` wait event 5.2–5.6 s after the freeze and stayed there until the thaw (≈179.5 s), also after `-rw` had moved to the new primary (70–76 s).
- Its sockets to port 5432 were ESTABLISHED (or FIN_WAIT2 for the closing old connection) with an empty send queue the whole time; SYN_SENT was never seen. The TCP connection is set up and the data is ACKed by the frozen node's kernel, but the frozen PostgreSQL process never answers.
- At thaw, all 5 runs streamed from the former primary on the old timeline and then looped on `requested starting point ... is not in this server's history`.

**V2: one SIGTERM to the WAL receiver right after failover (5 runs).**

| Run | Failover (s) | `-rw` on new primary (s) | SIGTERM (s) | Stuck | Replica caught up (s) | Lost writes |
|---|---|---|---|---|---|---|
| 1 | 69.7 | 74.7 | 75.2 | no | 194.8 | 0 |
| 2 | 96.5 | 101.0 | 101.5 | no | 201.8 | 0 |
| 3 | 93.6 | 98.0 | 98.4 | no | 204.5 | 0 |
| 4 | 97.6 | 102.0 | 102.4 | no | 192.3 | 0 |
| 5 | 93.9 | 98.0 | 98.4 | no | 214.9 | 0 |

- In all 5 runs the new WAL receiver connected through the updated `-rw` Service and streamed from the new primary on the new timeline (run 1: 1.6 s after the signal). No divergence at thaw.
- `pg_terminate_backend()` cannot be used for this: it returns `f` with "PID ... is not a PostgreSQL backend process", because the WAL receiver is an auxiliary process. The signal was sent with `kill -TERM` inside the container.
- Not explained: failover took 94–98 s in V2 runs 2–5, against 66–72 s in V1 and V2 run 1.

## Checked sources (2026-12-23 / 2026-12-25)
1. The replica connects to the primary through the `<cluster>-rw` Service name; the connection string gets `tcp_user_timeout='5000'` but no `connect_timeout` or keepalives. — [`pkg/management/postgres/instance.go`](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/pkg/management/postgres/instance.go) (`GetPrimaryConnInfo`)
2. CloudNativePG defaults `wal_receiver_timeout` and `wal_sender_timeout` to `5s`. — [PostgreSQL configuration (1.30)](https://cloudnative-pg.io/docs/1.30/postgresql_conf/)
3. PostgreSQL restarts the WAL receiver only when `primary_conninfo` changes. — [runtime-config-replication (18)](https://www.postgresql.org/docs/18/runtime-config-replication.html). In CloudNativePG the string stays `-rw` across failovers, and `primary_conninfo` is a fixed parameter users cannot change ([`configuration.go`](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/pkg/management/postgres/configuration.go)).
4. The WAL receiver connects with `libpqsrv_connect_params`, which waits in `WaitLatchOrSocket(..., 0, ...)` without `WL_TIMEOUT`; wait event `LibpqwalreceiverConnect`. — [`libpqwalreceiver.c`](https://github.com/postgres/postgres/blob/REL_18_STABLE/src/backend/replication/libpqwalreceiver/libpqwalreceiver.c), [`libpq-be-fe-helpers.h`](https://github.com/postgres/postgres/blob/REL_18_STABLE/src/include/libpq/libpq-be-fe-helpers.h). libpq ignores `connect_timeout` when `PQconnectPoll` is used ([libpq-connect](https://www.postgresql.org/docs/18/libpq-connect.html)).

## Conclusion
- With default settings, the 5 s `wal_receiver_timeout` makes the replica reconnect while `-rw` still points to the frozen primary; no manual WAL receiver restart is needed to trigger the problem (in #12286 the trigger is a manual restart).
- The new connection waits without a timeout, and nothing ends that wait after failover.
- Restarting the WAL receiver once after failover removed the problem in 5 out of 5 runs, which supports the fix proposed in #12286 (restart a WAL receiver that is not streaming from the new primary when `currentPrimary` changes).
- In the same campaign, the node-freeze scenarios for Percona Operator for PostgreSQL and for manual management did not leave a replica behind. Why is not verified here.

Limits: one machine, kind, asynchronous replication only, 10 + 5 + 5 runs.
