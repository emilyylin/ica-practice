# ICA Practice (Java): Banking System

Java port of your Python `interview/ica-practice/03_banking`. Same spec, same tests, so results are comparable.

**Global rules**
* Every method takes `long timestamp` (milliseconds) first, and timestamps strictly increase.
* Amounts are positive integers.
* Python `None` becomes Java `null`; use the nullable return types (`Long`, `String`).

> Read only your current level. Levels are separated by blank space below.

---

## Level 1: Accounts

* `createAccount(timestamp, accountId) -> boolean`: new account with balance `0`. `false` if it already exists.
* `deposit(timestamp, accountId, amount) -> Long`: returns the new balance, or `null` if the account doesn't exist.
* `transfer(timestamp, sourceId, targetId, amount) -> Long`: moves money and returns the **source's** new balance. `null` if either account doesn't exist, `sourceId.equals(targetId)`, or the source has insufficient funds. A failed transfer changes nothing.




















---

## Level 2: Top spenders

* `topSpenders(timestamp, n) -> List<String>`: up to `n` accounts as `"accountId(totalOutgoing)"`, sorted by total outgoing **descending**, then account id **ascending** (normal `String` order). Accounts with `0` outgoing are included.
* **Outgoing** = successful transfers **out** of the account (plus, from Level 3, payments). Deposits and incoming transfers don't count.




















---

## Level 3: Payments with cashback

* `pay(timestamp, accountId, amount) -> String`: withdraws `amount` immediately. `null` if the account doesn't exist or has insufficient funds. On success, returns a payment id `"payment1"`, `"payment2"`, … (one global counter, incremented only on success). Payments count as **outgoing**.
  * **Cashback**: exactly `24h = 86_400_000` ms later (at `timestamp + 86_400_000`), `2%` of the amount, **rounded down**, is deposited back into the account. Cashback is not outgoing.
* `getPaymentStatus(timestamp, accountId, payment) -> String`: `"IN_PROGRESS"` before the cashback lands, `"CASHBACK_RECEIVED"` at or after it lands. `null` if the account doesn't exist, the payment doesn't exist, or the payment doesn't belong to that account.
* **Cashback due at time T is processed before any operation with timestamp >= T** (including an operation at exactly T). Multiple due cashbacks are processed in due-time order, then payment creation order.




















---

## Level 4: Merges and historical balances

* `mergeAccounts(timestamp, accountId1, accountId2) -> boolean`: merges account 2 **into** account 1, then account 2 stops existing. `false` if the ids are equal or either account doesn't exist.
  * Account 1's balance increases by account 2's balance, and its total outgoing increases by account 2's.
  * Account 2's payments now belong to account 1: their pending cashback lands in account 1, and `getPaymentStatus(…, accountId1, paymentOf2)` works.
  * Account 2's id can be created again later as a fresh account. Old payments don't come back to it.
* `getBalance(timestamp, accountId, timeAt) -> Long`: the balance `accountId` had at time `timeAt` (`timeAt <= timestamp`), i.e. right after all operations and cashbacks at `timeAt` were applied. `null` if no account with that id existed at `timeAt` (not created yet, or merged away at or before `timeAt`).
  * Cashback counts as a change at its **due time**, not when you happened to process it.
  * If the id was merged away and later re-created, a `timeAt` in its first life returns its first life's balance.

---

## Commands

Implement in `BankingSystem.java`. From this folder:

```bash
javac BankingSystem.java BankingSystemTest.java
java BankingSystemTest        # all levels
java BankingSystemTest 1      # one level (1-4); keep re-running earlier levels too
```

To check the reference solution (spoilers):

```bash
mkdir -p /tmp/ref && cp solution/BankingSystem.java BankingSystemTest.java /tmp/ref/ && cd /tmp/ref && javac BankingSystem.java BankingSystemTest.java && java BankingSystemTest
```

Practice like the real thing: 90-minute timer, L1 ≤ 15 min, L2 ≤ 20, L3 ≤ 30, L4 with what's left.
