# dbt Test Failures

This runbook covers failing dbt tests, model build errors, incremental model problems and source freshness failures. When a dbt job fails, read the error in the job log first, then look at the compiled SQL in the target folder, and finally check logs/dbt.log for the full details.

## Unique test failing

A unique test fails when the column has duplicate values. Start by finding the duplicates. Run the test with --store-failures so dbt saves the failing rows to a table, or run a query that groups by the column and keeps groups with a count above one. The three most common causes are a join that multiplies rows (join fan-out), duplicate rows already present in the upstream source, and an incremental model without a unique_key, which inserts the same record again on every run. To fix fan-out, check that every join key is unique on the side you expect. To fix upstream duplicates, remove them in the staging model, for example with a row_number window and a qualify filter that keeps the latest record. For incremental models, set the unique_key so dbt merges instead of appending.

## Not null test failing

A not_null test fails when a column that should always have a value contains nulls. Check if the source data itself has nulls, perhaps because a loader changed or a new upstream system started sending incomplete records. Also check left joins in the model. When the joined table has no matching row, every column from that table becomes null. If nulls are expected for a short time, for example during a late arriving load, discuss with the model owner before changing the test.

## Relationships test failing

A relationships test checks that every key in one model exists in another model, such as every customer_id in orders existing in customers. Failures usually mean orphaned records or late arriving dimensions, where the fact data arrives before the matching dimension data. Find the missing keys, check whether they appear later in the dimension, and decide with the model owner whether the test should be set to severity warn instead of error.

## Model build errors

Build errors come in two types. A compilation error happens before anything runs in the database. Common causes are a ref to a model that does not exist, a typo in Jinja, or a missing variable. Run dbt compile on the model to see the problem quickly. A database error happens when Snowflake rejects the compiled SQL. Common causes are a column that no longer exists upstream, a permission problem on a schema, or an object that was dropped. Copy the compiled SQL from the target/run folder and run it directly in Snowflake to see the exact error.

## Incremental model problems

If an incremental model fails after an upstream column was added or removed, check the on_schema_change setting. The default ignores new columns, while append_new_columns or sync_all_columns handles changes automatically. If the incremental data is corrupted or the logic changed, rebuild the model with --full-refresh. Be careful with full refreshes on very large tables and check the expected run time first.

## Source freshness failing

If dbt source freshness fails, the upstream data has not arrived within the expected time. Check the loaded_at_field configured for the source and confirm it is the right column. Then check the upstream ingestion job, which is often an Airflow DAG. A freshness failure is usually a symptom of a late load, not a dbt problem.
