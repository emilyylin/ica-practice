# Problem 3: Banking System (★★★★★ hardest, the most commonly reported ICA)

Based on CodeSignal ICA reports from Airbnb, Dropbox, Meta, eBay, Klaviyo and Capital One. Implement `Bank` in `solution.py`.

**Global rules**
* Every method gets `timestamp: int` (milliseconds) first, strictly increasing.
* Amounts are positive integers.

> ⚠️ Read only your current level. Run `python -m unittest tests.TestLevel1 -v`.

---

## Level 1: Accounts

* `create_account(timestamp, account_id) -> bool`: new account with balance `0`. `False` if it already exists.
* `deposit(timestamp, account_id, amount) -> int | None`: returns the new balance, or `None` if the account doesn't exist.
* `transfer(timestamp, source_id, target_id, amount) -> int | None`: move money and return the **source's** new balance. `None` if either account doesn't exist, `source_id == target_id`, or the source has insufficient funds. A failed transfer changes nothing.

<br><br><br><br><br><br><br><br><br><br>

---

## Level 2: Top spenders

* `top_spenders(timestamp, n) -> list[str]`: up to `n` accounts as `"account_id(total_outgoing)"`, sorted by total outgoing **descending**, then account id **ascending**. Accounts with `0` outgoing are included.
* **Outgoing** = successful transfers **out** of the account (plus, from Level 3, payments). Deposits and incoming transfers don't count.

<br><br><br><br><br><br><br><br><br><br>

---

## Level 3: Payments with cashback

* `pay(timestamp, account_id, amount) -> str | None`: withdraw `amount` immediately. `None` if the account doesn't exist or has insufficient funds. On success, return a payment id `"payment1"`, `"payment2"`, … (one global counter, incremented only on success). Payments count as **outgoing**.
  * **Cashback**: exactly `24h = 86_400_000` ms later (at `timestamp + 86_400_000`), `2%` of the amount, **rounded down**, is deposited back into the account. Cashback is not outgoing.
* `get_payment_status(timestamp, account_id, payment_id) -> str | None`: `"IN_PROGRESS"` before the cashback lands, `"CASHBACK_RECEIVED"` after. `None` if the account doesn't exist, the payment doesn't exist, or the payment doesn't belong to that account.
* **Cashback due at time T is processed before any operation with timestamp >= T** (including an operation at exactly T). Multiple due cashbacks are processed in due-time order, then payment creation order.

<br><br><br><br><br><br><br><br><br><br>

---

## Level 4: Merges and historical balances

* `merge_accounts(timestamp, account_id_1, account_id_2) -> bool`: merge account 2 **into** account 1, then account 2 stops existing. `False` if the ids are equal or either account doesn't exist.
  * Account 1's balance increases by account 2's balance, and its total outgoing increases by account 2's.
  * Account 2's payments now belong to account 1: their pending cashback lands in account 1, and `get_payment_status(…, account_id_1, payment_of_2)` works.
  * Account 2's id can be created again later as a fresh account. Old payments don't come back to it.
* `get_balance(timestamp, account_id, time_at) -> int | None`: the balance `account_id` had at time `time_at` (`time_at <= timestamp`), i.e. right after all operations and cashbacks at `time_at` were applied. `None` if no account with that id existed at `time_at` (not created yet, or merged away at/before `time_at`).
  * Cashback counts as a change at its **due time**, not when you happened to process it.
  * If the id was merged away and later re-created, `time_at` in its first life returns its first life's balance.
