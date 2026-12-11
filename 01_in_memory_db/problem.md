# Problem 1: In-Memory Database (★★★★ hard L4)

Based on CodeSignal ICA reports from eBay, Anthropic, Trade Desk, Meta. Implement `InMemoryDB` in `solution.py`.

**Global rules**
* A database holds **records** (by `key`). Each record holds **fields**, and each field holds a string **value**.
* Every method gets `timestamp: int` first. Timestamps are **strictly increasing** across calls.
* A record "exists" only while it has at least one live field.

> ⚠️ Simulate the real test: read ONLY the level you're on. Run `python -m unittest tests.TestLevel1 -v`, and once it passes, scroll down.

---

## Level 1: Basic operations

* `set(timestamp, key, field, value) -> None`: insert or overwrite `field` in record `key` (creating the record if needed). The field never expires.
* `get(timestamp, key, field) -> str | None`: the value, or `None` if the record or field doesn't exist.
* `delete(timestamp, key, field) -> bool`: remove the field. Returns `True` if it existed, `False` otherwise.

<br><br><br><br><br><br><br><br><br><br>

---

## Level 2: Scanning

* `scan(timestamp, key) -> list[str]`: all fields of record `key` as `"field(value)"`, sorted by field name ascending. `[]` if the record doesn't exist.
* `scan_by_prefix(timestamp, key, prefix) -> list[str]`: same, but only fields whose name starts with `prefix`.

<br><br><br><br><br><br><br><br><br><br>

---

## Level 3: TTL and conditional writes

* `set_with_ttl(timestamp, key, field, value, ttl) -> None`: like `set`, but the field is alive only during `[timestamp, timestamp + ttl)`. At time `timestamp + ttl` it's gone.
* `compare_and_set(timestamp, key, field, expected_value, new_value) -> bool`: if the field is alive and its value equals `expected_value`, set it to `new_value` and **keep its current expiry** (a field with no TTL stays without one). Returns whether it was updated.
* `compare_and_set_with_ttl(timestamp, key, field, expected_value, new_value, ttl) -> bool`: same, but the new value gets a fresh lifetime `[timestamp, timestamp + ttl)`.
* `compare_and_delete(timestamp, key, field, expected_value) -> bool`: delete the field only if it's alive and equals `expected_value`.

**From now on, an expired field doesn't exist for ANY operation** (`get`, `delete`, `scan`, compare ops).
A plain `set` on a field that had a TTL replaces it with a non-expiring value.

<br><br><br><br><br><br><br><br><br><br>

---

## Level 4: Backup, restore and look-back

* `backup(timestamp) -> int`: snapshot every **alive** field. For fields with a TTL, the snapshot stores the **remaining** lifetime (`expiry - timestamp`). Returns the number of records with at least one alive field.
* `restore(timestamp, timestamp_to_restore) -> bool`: find the **latest** backup taken at a time `<= timestamp_to_restore`. If there isn't one, return `False` and change nothing. Otherwise replace the whole database with that snapshot and return `True`.
  * TTL is **recalculated**: a field that had `r` time units left at backup time now expires at `timestamp + r`.
  * Restoring the same backup twice must work. Later writes must never change a stored backup.
* `get_value_at(timestamp, key, field, at_timestamp) -> str | None`: the value the field had **at `at_timestamp`** (`at_timestamp <= timestamp`), i.e. what `get(at_timestamp, key, field)` would have returned right after the operation at `at_timestamp` finished. TTL expiry applies (if it had expired by `at_timestamp`, the answer is `None`). Deletes, conditional ops and **restores** all count as changes at the timestamp they happened.
