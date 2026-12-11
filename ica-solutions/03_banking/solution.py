"""Solution: Banking System

Data shape:
  self.acc      = {account_id: {"bal": int, "out": int}}
  self.hist     = {account_id: ([times], [balance or None])}   None = merged away
  self.payments = {payment_id: {"acc": account_id, "status": str}}
  self.pending  = heap of (due_time, seq, payment_id, cashback_amount)
Every public method calls self._process(ts) FIRST to apply due cashbacks.
"""
import bisect, heapq
DAY = 86_400_000

class Bank:
    def __init__(self):
        self.acc = {}       # id -> {"bal", "out"}
        self.hist = {}      # id -> ([t], [bal|None])
        self.payments = {}  # pid -> {"acc", "status"}
        self.pending = []   # (due, seq, pid, amount)
        self.n = 0

    def _rec(self, ts, a, bal):
        t, v = self.hist.setdefault(a, ([], []))
        if t and t[-1] == ts:
            v[-1] = bal
        else:
            t.append(ts); v.append(bal)

    def _process(self, ts):
        while self.pending and self.pending[0][0] <= ts:
            due, seq, pid, amt = heapq.heappop(self.pending)
            p = self.payments[pid]
            a = p["acc"]
            self.acc[a]["bal"] += amt
            self._rec(due, a, self.acc[a]["bal"])
            p["status"] = "CASHBACK_RECEIVED"

    def create_account(self, ts, a):
        self._process(ts)
        if a in self.acc:
            return False
        self.acc[a] = {"bal": 0, "out": 0}
        self._rec(ts, a, 0)
        return True

    def deposit(self, ts, a, amount):
        self._process(ts)
        if a not in self.acc:
            return None
        self.acc[a]["bal"] += amount
        self._rec(ts, a, self.acc[a]["bal"])
        return self.acc[a]["bal"]

    def transfer(self, ts, src, tgt, amount):
        self._process(ts)
        if src == tgt or src not in self.acc or tgt not in self.acc or self.acc[src]["bal"] < amount:
            return None
        self.acc[src]["bal"] -= amount
        self.acc[src]["out"] += amount
        self.acc[tgt]["bal"] += amount
        self._rec(ts, src, self.acc[src]["bal"])
        self._rec(ts, tgt, self.acc[tgt]["bal"])
        return self.acc[src]["bal"]

    def top_spenders(self, ts, n):
        self._process(ts)
        ids = sorted(self.acc, key=lambda a: (-self.acc[a]["out"], a))[:max(n, 0)]
        return [f"{a}({self.acc[a]['out']})" for a in ids]

    def pay(self, ts, a, amount):
        self._process(ts)
        if a not in self.acc or self.acc[a]["bal"] < amount:
            return None
        self.acc[a]["bal"] -= amount
        self.acc[a]["out"] += amount
        self._rec(ts, a, self.acc[a]["bal"])
        self.n += 1
        pid = f"payment{self.n}"
        self.payments[pid] = {"acc": a, "status": "IN_PROGRESS"}
        heapq.heappush(self.pending, (ts + DAY, self.n, pid, amount * 2 // 100))
        return pid

    def get_payment_status(self, ts, a, pid):
        self._process(ts)
        if a not in self.acc or pid not in self.payments or self.payments[pid]["acc"] != a:
            return None
        return self.payments[pid]["status"]

    def merge_accounts(self, ts, a1, a2):
        self._process(ts)
        if a1 == a2 or a1 not in self.acc or a2 not in self.acc:
            return False
        A, B = self.acc[a1], self.acc[a2]
        A["bal"] += B["bal"]
        A["out"] += B["out"]
        for p in self.payments.values():
            if p["acc"] == a2:
                p["acc"] = a1
        del self.acc[a2]
        self._rec(ts, a1, A["bal"])
        self._rec(ts, a2, None)
        return True

    def get_balance(self, ts, a, time_at):
        self._process(ts)
        h = self.hist.get(a)
        if not h:
            return None
        i = bisect.bisect_right(h[0], time_at) - 1
        return h[1][i] if i >= 0 else None
