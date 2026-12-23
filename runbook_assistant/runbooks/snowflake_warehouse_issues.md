# Snowflake Warehouse Issues

This runbook covers slow queries, queuing, suspended warehouses, locks and high credit usage in Snowflake. The best starting points are the Query Profile for a single query and the QUERY_HISTORY and WAREHOUSE_METERING_HISTORY views for patterns over time.

## Queries queuing on the warehouse

If queries wait before they start running, the warehouse is overloaded. In QUERY_HISTORY, look at QUEUED_OVERLOAD_TIME. A high value means queries waited because the warehouse had no free capacity. By default, a warehouse runs around 8 queries at once, controlled by MAX_CONCURRENCY_LEVEL. To fix queuing, scale out rather than up. If the account supports it, make the warehouse multi-cluster and raise MAX_CLUSTER_COUNT so Snowflake adds clusters during busy periods. Also separate workloads: dbt builds, BI dashboards and ad hoc analyst queries should run on different warehouses so one heavy job does not block everyone else.

## Slow query on a single run

Open the Query Profile for the slow query and look at three things. First, check for spilling. Bytes spilled to local storage slow things down, and bytes spilled to remote storage slow things down a lot. Spilling means the warehouse does not have enough memory for the query, so size the warehouse up one step and compare. Second, check partition pruning. Compare partitions scanned to partitions total. If the query scans almost every partition, the filter is not using the clustering of the table. Filter on the clustering key, or add a clustering key to large tables that are always filtered on the same column. Third, look for exploding joins, where the output row count of a join is far larger than its inputs. This usually means a join condition is missing or the join key is not unique.

## Warehouse suspended or not resuming

If a query fails because the warehouse is suspended, check that AUTO_RESUME is set to TRUE. If it is, check whether a resource monitor suspended the warehouse because it reached its credit quota for the month. In that case the warehouse will not resume until an account admin raises the quota or resets the monitor. Do not create a new warehouse to get around a resource monitor without approval.

## Query waiting on a lock

Queries that run UPDATE, DELETE or MERGE on the same table can block each other. A blocked query shows as waiting on a lock in the query history. Run SHOW LOCKS and SHOW TRANSACTIONS to find the transaction holding the lock. If it is an abandoned transaction from a crashed session, it can be stopped with SYSTEM$ABORT_TRANSACTION. Avoid scheduling two jobs that write to the same table at the same time.

## Query timeout

The default STATEMENT_TIMEOUT_IN_SECONDS is very long, so most teams set a lower value at the warehouse or user level. If a query is cancelled for timing out, first follow the slow query steps above. Only raise the timeout if the query is expected to be long and has already been optimized.

## High credit usage

Use WAREHOUSE_METERING_HISTORY to find which warehouses use the most credits. Common causes are an AUTO_SUSPEND value that is too high, which keeps warehouses running while idle, and warehouses that are bigger than their workload needs. An AUTO_SUSPEND of 60 seconds is a good default for most warehouses. Dashboards that refresh every few minutes can keep a warehouse awake all day, so check refresh schedules too.
