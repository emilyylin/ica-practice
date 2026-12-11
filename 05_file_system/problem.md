# Problem 5: Hierarchical File System with Versioning (★★★★ hard)

Based on CodeSignal ICA "in-memory file system" reports (Airbnb, Ramp) and path-based cloud storage variants. Implement `FileSystem` in `solution.py`.

**Global rules**
* Paths are absolute POSIX-style strings like `"/docs/a.txt"`. A **valid file path** starts with `/`, doesn't end with `/`, and contains no `//`.
* Directories are **implicit**: `/docs` exists as a directory while some file lives under `/docs/`. The root `/` always exists.
* File `size` = `len(content)`.
* Every method gets `timestamp: int` first, strictly increasing.

> ⚠️ Read only your current level. Run `python -m unittest tests.TestLevel1 -v`.

---

## Level 1: Files

* `create_file(timestamp, path, content) -> bool`: `False` if the path is invalid, a file already exists there, the path is currently a directory (some file lives under `path + "/"`), or any ancestor (e.g. `/docs` for `/docs/a.txt`) is currently a **file**.
* `read_file(timestamp, path) -> str | None`
* `write_file(timestamp, path, content) -> bool`: overwrite an **existing** file. `False` if missing.
* `delete_file(timestamp, path) -> bool`

<br><br><br><br><br><br><br><br><br><br>

---

## Level 2: Listing and search

* `list_dir(timestamp, dir_path) -> list[str]`: **direct** children of the directory, sorted ascending. Files appear as their name (`"a.txt"`), sub-directories as name + `/` (`"img/"`). `[]` if the directory doesn't exist. `dir_path` may be `"/"`.
* `find_files(timestamp, dir_path, suffix) -> list[str]`: every file **anywhere** under `dir_path` whose full path ends with `suffix`, formatted `"path(size)"`, sorted by size descending, then path ascending.

<br><br><br><br><br><br><br><br><br><br>

---

## Level 3: Copy, move and delete directories

* `copy_file(timestamp, src, dst) -> bool`: `False` if `src` doesn't exist, `src == dst`, or `dst` couldn't be created under the `create_file` rules.
* `move_file(timestamp, src, dst) -> bool`: same failure rules as copy, but the source disappears. A failed move changes nothing. Note: you may move `/a` to `/a/b` (once `/a` is gone, it's no longer a file blocking `/a/b`).
* `delete_dir(timestamp, dir_path) -> int`: delete every file under `dir_path` (recursively) and return how many were deleted. `"/"` deletes everything.

<br><br><br><br><br><br><br><br><br><br>

---

## Level 4: Versioning

History is tracked **per path**: create, write, delete, copy-into, move-out-of / move-into, `delete_dir` and rollback all count as changes at that path at their timestamp.

* `get_file_at(timestamp, path, at_timestamp) -> str | None`: the content at `path` right after the operation at `at_timestamp` (`at_timestamp <= timestamp`). `None` if no file was there.
* `rollback(timestamp, path, to_timestamp) -> bool`: make the file at `path` have the content it had at `to_timestamp`. `False` if there was no file at that path at `to_timestamp`.
  * If the file currently exists, overwrite it.
  * If it's currently deleted, recreate it (subject to the `create_file` rules, so `False` if that fails).
  * A rollback is itself a new change at `timestamp`.
