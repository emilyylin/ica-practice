# Problem 4: Task Management System (★★★ medium-hard, the reported Airbnb prompt)

Based on CodeSignal ICA reports from Airbnb (2026) and Meta. Implement `TaskManager` in `solution.py`.

**Global rules**
* Every method gets `timestamp: int` first, strictly increasing.
* Task ids are generated as `"task_id_1"`, `"task_id_2"`, … in creation order.
* Priorities are non-negative ints. **Priority order** = priority **descending**, then creation order **ascending**.

> ⚠️ Read only your current level. Run `python -m unittest tests.TestLevel1 -v`.

---

## Level 1: Tasks

* `add_task(timestamp, name, priority) -> str`: create the task and return its id. Names do NOT need to be unique.
* `update_task(timestamp, task_id, name, priority) -> bool`: overwrite name and priority. `False` if the task doesn't exist.
* `get_task(timestamp, task_id) -> str | None`: `"name(priority)"`, or `None` if missing.

<br><br><br><br><br><br><br><br><br><br>

---

## Level 2: Search and listing

* `search_tasks(timestamp, name_filter, max_results) -> list[str]`: ids of tasks whose name **contains** `name_filter` (case-sensitive substring; `""` matches all), in priority order, at most `max_results`. `max_results <= 0` gives `[]`.
* `list_tasks_sorted(timestamp, limit) -> list[str]`: up to `limit` task ids in priority order. `limit <= 0` gives `[]`.

<br><br><br><br><br><br><br><br><br><br>

---

## Level 3: Users, quotas and expiring assignments

* `add_user(timestamp, user_id, quota) -> bool`: `False` if the user exists. `quota` = max number of **active** assignments the user may hold at once.
* `assign_task(timestamp, task_id, user_id, finish_time) -> bool`: create an assignment that's **active during `[timestamp, finish_time)`**. Returns `False` if:
  * the task or user doesn't exist, or `finish_time <= timestamp`;
  * the user already has `quota` active assignments;
  * the user already has an **active** assignment of this same task.
  * The same task may be assigned to several users. Once an assignment expires, it frees quota and the task can be reassigned to the same user.
* `get_user_tasks(timestamp, user_id) -> list[str]`: task ids of the user's active assignments, sorted by `finish_time` ascending, then assignment time ascending. `[]` for unknown users.

<br><br><br><br><br><br><br><br><br><br>

---

## Level 4: Completion and overdue report

* `complete_task(timestamp, task_id, user_id) -> bool`: mark the user's **active** assignment of that task as completed. It stops being active immediately (freeing quota). `False` if there's no such active assignment, including when it already expired or was already completed.
* `get_overdue_assignments(timestamp, user_id) -> list[str]`: task ids of the user's assignments that were **never completed** and whose `finish_time <= timestamp`, sorted by `finish_time` ascending, then assignment time ascending. A task can appear more than once if it went overdue more than once. `[]` for unknown users.
