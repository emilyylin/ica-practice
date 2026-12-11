"""Solution: In-Memory Database

Data shape:
  self.db      = {key: {field: (value, expires_at)}}     expires_at = inf if no TTL
  self.backups = [(backup_ts, {key: {field: (value, remaining_ttl or None)}})]
  self.hist    = {(key, field): ([times], [(value, expires_at) or None])}   for get_value_at
"""
import bisect
INF = float("inf")

class InMemoryDB:
    def __init__(self):
        self.db = {}        # key -> {field: (value, exp)}
        self.backups = []   # (ts, {key: {field: (value, rem|None)}})
        self.hist = {}      # (key, field) -> ([times], [(value, exp)])

    def _rec(self, ts, key, field, entry):
        t, v = self.hist.setdefault((key, field), ([], []))
        if t and t[-1] == ts:
            v[-1] = entry
        else:
            t.append(ts); v.append(entry)

    def _alive(self, ts, key, field):
        e = self.db.get(key, {}).get(field)
        return e is not None and ts < e[1]

    def _put(self, ts, key, field, value, exp):
        self.db.setdefault(key, {})[field] = (value, exp)
        self._rec(ts, key, field, (value, exp))

    def _remove(self, ts, key, field):
        del self.db[key][field]
        if not self.db[key]:
            del self.db[key]
        self._rec(ts, key, field, None)

    # L1
    def set(self, ts, key, field, value):
        self._put(ts, key, field, value, INF)

    def get(self, ts, key, field):
        return self.db[key][field][0] if self._alive(ts, key, field) else None

    def delete(self, ts, key, field):
        if not self._alive(ts, key, field):
            return False
        self._remove(ts, key, field)
        return True

    # L2
    def scan(self, ts, key):
        return self.scan_by_prefix(ts, key, "")

    def scan_by_prefix(self, ts, key, prefix):
        out = []
        for f in sorted(self.db.get(key, {})):
            v, exp = self.db[key][f]
            if ts < exp and f.startswith(prefix):
                out.append(f"{f}({v})")
        return out

    # L3
    def set_with_ttl(self, ts, key, field, value, ttl):
        self._put(ts, key, field, value, ts + ttl)

    def compare_and_set(self, ts, key, field, expected, new_value):
        if not self._alive(ts, key, field) or self.db[key][field][0] != expected:
            return False
        self._put(ts, key, field, new_value, self.db[key][field][1])
        return True

    def compare_and_set_with_ttl(self, ts, key, field, expected, new_value, ttl):
        if not self._alive(ts, key, field) or self.db[key][field][0] != expected:
            return False
        self._put(ts, key, field, new_value, ts + ttl)
        return True

    def compare_and_delete(self, ts, key, field, expected):
        if not self._alive(ts, key, field) or self.db[key][field][0] != expected:
            return False
        self._remove(ts, key, field)
        return True

    # L4
    def backup(self, ts):
        snap = {}
        for k, fields in self.db.items():
            alive = {f: (v, None if exp == INF else exp - ts) for f, (v, exp) in fields.items() if ts < exp}
            if alive:
                snap[k] = alive
        self.backups.append((ts, snap))
        return len(snap)

    def restore(self, ts, ts_to_restore):
        times = [t for t, _ in self.backups]
        i = bisect.bisect_right(times, ts_to_restore) - 1
        if i < 0:
            return False
        snap = self.backups[i][1]
        for k in list(self.db):
            for f in list(self.db[k]):
                if not (k in snap and f in snap[k]):
                    if self._alive(ts, k, f):
                        self._rec(ts, k, f, None)
                    del self.db[k][f]
            if not self.db[k]:
                del self.db[k]
        for k, fields in snap.items():
            for f, (v, rem) in fields.items():
                self._put(ts, k, f, v, INF if rem is None else ts + rem)
        return True

    def get_value_at(self, ts, key, field, at_ts):
        h = self.hist.get((key, field))
        if not h:
            return None
        i = bisect.bisect_right(h[0], at_ts) - 1
        if i < 0 or h[1][i] is None:
            return None
        v, exp = h[1][i]
        return v if at_ts < exp else None
