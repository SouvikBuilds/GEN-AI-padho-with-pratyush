# Airflow DAG Failures

This runbook covers common Airflow problems on our Astronomer deployment: tasks that never start, tasks that get killed, and DAGs that fail to load. Always check the Airflow UI first, then the task logs, then the scheduler and worker health in the Astronomer UI.

## Task stuck in queued state

A task in the queued state has been picked by the scheduler but no worker has started it yet. First, open the Astronomer UI and confirm the scheduler and workers are healthy and not restarting. Next, go to Admin → Pools and check the pool the task uses. If default_pool shows 0 open slots, other tasks are holding every slot. Either increase the pool size or find the DAG that is hogging slots. Long-running sensors are the usual culprit, because a sensor in poke mode holds a slot the whole time it waits. Also check the concurrency limits: parallelism at the deployment level, max_active_tasks on the DAG, and max_active_runs. If many old DAG runs are still active, new tasks will wait behind them. Finally, check that the task's queue matches a worker queue that actually exists. A task sent to a queue with no workers will stay queued forever.

## Task stuck in scheduled state or DAG not running

If tasks stay in the scheduled state, or the DAG does not create runs at all, check the simple things first. Make sure the DAG is not paused using the toggle on the DAGs page. Check that the start_date is in the past and is a fixed date, not a dynamic value like datetime.now(). Confirm the schedule is what you expect. If catchup is enabled and the start_date is old, the scheduler may be busy creating many backfill runs. Look for a red import error banner at the top of the DAGs page, because a DAG with an import error will not be scheduled.

## Task killed with SIGKILL or marked as zombie

A task that ends with "Task exited with return code -9" or a SIGKILL message was usually killed because the worker ran out of memory. Zombie tasks are tasks whose process died without reporting back, which also often points to memory pressure or a worker restart. Airflow workers are meant to orchestrate, not to process large data. If the task loads a big file into pandas or pulls a large query result into memory, move that work into Spark or Snowflake and let Airflow only trigger it. As a short-term fix, increase the worker size in the Astronomer deployment settings. Check the worker metrics in Astronomer for memory spikes at the time of the failure.

## DAG import errors

When a DAG file cannot be parsed, it disappears from the UI or shows an import error banner. Common causes are a Python syntax error, a package missing from requirements.txt, or a wrong import path. Another cause is heavy top-level code, such as database calls or API requests outside of tasks. That code runs every time the scheduler parses the file and can hit the dagbag_import_timeout, which is 30 seconds by default. Keep top-level code light and move all real work inside tasks. Test locally with the Astro CLI before deploying.

## Sensors blocking other tasks

Sensors that wait for files or upstream DAGs can fill every pool slot. Use mode="reschedule" so the sensor releases its slot between checks, or use the deferrable version of the operator if one exists. Always set a timeout on sensors so they do not wait forever.

## Escalation

If the scheduler itself is unhealthy or restarting in a loop, post in #data-platform-oncall with the deployment name, the time the problem started, and a screenshot of the Astronomer health page.
