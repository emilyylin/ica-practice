# Problem 2: Cloud File Storage (★★★ medium-hard)

Based on CodeSignal ICA reports from Airbnb, CloudKitchens and Ramp. Implement `CloudStorage` in `solution.py`.

**Global rules**
* File names are **globally unique** strings. Each file has a positive integer `size`.
* Every method gets `timestamp: int` first, strictly increasing. Nothing expires in this problem.

> ⚠️ Read only your current level. Run `python -m unittest tests.TestLevel1 -v`.

---

## Level 1: Files

* `add_file(timestamp, name, size) -> bool`: add a file owned by the user `"admin"` (unlimited capacity). `False` if a file with that name already exists.
* `get_file_size(timestamp, name) -> int | None`: the size, or `None` if missing.
* `delete_file(timestamp, name) -> int | None`: delete the file and return its size, or `None` if missing. This works on any user's file.

<br><br><br><br><br><br><br><br><br><br>

---

## Level 2: Largest files

* `get_n_largest(timestamp, prefix, n) -> list[str]`: up to `n` files whose name starts with `prefix`, formatted `"name(size)"`, sorted by size **descending**, ties broken by name **ascending**. `[]` if there are none.

<br><br><br><br><br><br><br><br><br><br>

---

## Level 3: Users and capacity

* `add_user(timestamp, user_id, capacity) -> bool`: `False` if the user already exists (`"admin"` always exists).
* `add_file_by(timestamp, user_id, name, size) -> int | None`: add a file owned by `user_id`. Fails (`None`) if the user doesn't exist, the name is taken, or it would push the user's used storage over `capacity`. On success, returns the user's **remaining** capacity.
* Deleting a file frees its size from the owner's usage.
* `merge_user(timestamp, user_id_1, user_id_2) -> int | None`: move all of user 2's files to user 1, add user 2's capacity to user 1's capacity, then delete user 2 (and any backup user 2 had). Returns user 1's remaining capacity. Fails (`None`) if the ids are equal, either user doesn't exist, or either is `"admin"`. A merged-away id can be added again later as a brand-new user.

<br><br><br><br><br><br><br><br><br><br>

---

## Level 4: Backup and restore

* `backup_user(timestamp, user_id) -> int | None`: store a snapshot of the names and sizes of all files `user_id` owns right now, **overwriting** any previous backup for that user. Returns the number of files backed up, or `None` if the user doesn't exist.
* `restore_user(timestamp, user_id) -> int | None`: `None` if the user doesn't exist. Otherwise:
  1. Delete every file `user_id` currently owns.
  2. If the user has a backup, recreate each backed-up file **unless its name is currently taken by another user** (including `"admin"`). Skipped files are simply not restored.
  3. Return the number of files restored (`0` if there was no backup).
  * Capacity usage must reflect exactly the restored files. The backup itself stays in place, so restoring again later works.
