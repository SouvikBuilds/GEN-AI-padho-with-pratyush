# Spark Out of Memory Errors

This runbook covers memory failures in Spark jobs: executor out of memory, driver out of memory, containers killed by the cluster, and data skew. The Spark UI is the main tool. Use the Stages tab to find the failing stage and the Executors tab to see memory use and failed tasks.

## Executor out of memory

Errors like java.lang.OutOfMemoryError: Java heap space in executor logs mean a task needed more memory than the executor had. First, check whether the problem is too few partitions. If each partition is very large, every task must hold a lot of data at once. Increase spark.sql.shuffle.partitions, which defaults to 200, or repartition the data before the heavy step. A common target is around 100 to 200 MB per partition. If partitions are already reasonable, increase spark.executor.memory. Also check whether the job caches large DataFrames that are never reused, because cached data takes memory away from processing. Unpersist DataFrames when they are no longer needed.

## Container killed for exceeding memory limits

A message like "Container killed by YARN for exceeding memory limits", or exit code 137 on Kubernetes or EMR, means the cluster killed the process because its total memory went over the limit. This is often off-heap memory, not the Java heap. Python UDFs, pandas UDFs and native libraries use off-heap memory. Increase spark.executor.memoryOverhead first. If the job uses Python UDFs heavily, try replacing them with built-in Spark SQL functions, which run inside the JVM and are faster and safer.

## Driver out of memory

If the driver fails with an out of memory error, look for code that brings data back to the driver. The usual causes are collect(), toPandas() on a large DataFrame, and broadcasting a table that is too big. Avoid collecting large results. Write them to storage instead, or use take() or limit() for a small sample. If a job must return larger results, raise spark.driver.memory and spark.driver.maxResultSize, but treat that as a last option.

## Data skew

Skew means a few keys have far more rows than others, so a few tasks do most of the work. In the Spark UI, open the slow stage and compare the max task duration to the median. If the max is many times larger, the stage is skewed, and those large tasks are the ones that run out of memory. On Spark 3, make sure adaptive query execution is enabled and turn on spark.sql.adaptive.skewJoin.enabled, which splits skewed partitions in joins automatically. If skew is still a problem, find the hot keys and either handle them separately or add a random salt to the key to spread the rows across more tasks.

## Broadcast join problems

Spark automatically broadcasts tables smaller than spark.sql.autoBroadcastJoinThreshold, which is 10 MB by default. A broadcast copies the whole table to every executor. If statistics are wrong, Spark may broadcast a table that is actually much larger and run out of memory. If a failure happens during a broadcast exchange, set the threshold to -1 to disable automatic broadcasting for that job, or remove any manual broadcast hint on a large table.

## Escalation

If a job keeps failing after tuning memory and partitions, share the application ID, the failing stage number and a screenshot of the stage task summary in #data-platform-oncall.