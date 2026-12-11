"""Solution: Cloud File Storage

Data shape:
  self.files   = {name: {"size": int, "owner": user_id}}
  self.users   = {user_id: {"cap": int, "used": int}}     admin has cap = inf
  self.backups = {user_id: {name: size}}
"""
class CloudStorage:
    def __init__(self):
        self.files = {}   # name -> {"size", "owner"}
        self.users = {"admin": {"cap": float("inf"), "used": 0}}
        self.backups = {}

    def _add(self, uid, name, size):
        self.files[name] = {"size": size, "owner": uid}
        self.users[uid]["used"] += size

    def add_file(self, ts, name, size):
        if name in self.files:
            return False
        self._add("admin", name, size)
        return True

    def get_file_size(self, ts, name):
        f = self.files.get(name)
        return f["size"] if f else None

    def delete_file(self, ts, name):
        f = self.files.pop(name, None)
        if f is None:
            return None
        self.users[f["owner"]]["used"] -= f["size"]
        return f["size"]

    def get_n_largest(self, ts, prefix, n):
        m = [x for x in self.files if x.startswith(prefix)]
        m.sort(key=lambda x: (-self.files[x]["size"], x))
        return [f"{x}({self.files[x]['size']})" for x in m[:max(n, 0)]]

    def add_user(self, ts, uid, cap):
        if uid in self.users:
            return False
        self.users[uid] = {"cap": cap, "used": 0}
        return True

    def add_file_by(self, ts, uid, name, size):
        if uid not in self.users or name in self.files:
            return None
        u = self.users[uid]
        if u["used"] + size > u["cap"]:
            return None
        self._add(uid, name, size)
        return u["cap"] - u["used"]

    def merge_user(self, ts, u1, u2):
        if u1 == u2 or u1 not in self.users or u2 not in self.users or "admin" in (u1, u2):
            return None
        A, B = self.users[u1], self.users[u2]
        for f in self.files.values():
            if f["owner"] == u2:
                f["owner"] = u1
        A["cap"] += B["cap"]
        A["used"] += B["used"]
        del self.users[u2]
        self.backups.pop(u2, None)
        return A["cap"] - A["used"]

    def backup_user(self, ts, uid):
        if uid not in self.users:
            return None
        snap = {n: f["size"] for n, f in self.files.items() if f["owner"] == uid}
        self.backups[uid] = snap
        return len(snap)

    def restore_user(self, ts, uid):
        if uid not in self.users:
            return None
        for n in [n for n, f in self.files.items() if f["owner"] == uid]:
            self.delete_file(ts, n)
        cnt = 0
        for n, s in sorted(self.backups.get(uid, {}).items()):
            if n in self.files:
                continue
            self._add(uid, n, s)
            cnt += 1
        return cnt
