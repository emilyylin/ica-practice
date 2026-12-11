"""Solution: Hierarchical File System

Data shape:
  self.files = {path: content}                     flat dict; directories are implicit
  self.hist  = {path: ([times], [content or None])}  for get_file_at / rollback
"""
import bisect

class FileSystem:
    def __init__(self):
        self.files = {}   # path -> content
        self.hist = {}    # path -> ([t], [content|None])

    @staticmethod
    def _valid(p):
        return isinstance(p, str) and p.startswith("/") and not p.endswith("/") and "//" not in p

    def _rec(self, ts, p, c):
        t, v = self.hist.setdefault(p, ([], []))
        if t and t[-1] == ts:
            v[-1] = c
        else:
            t.append(ts); v.append(c)

    def _set(self, ts, p, c):
        self.files[p] = c
        self._rec(ts, p, c)

    def _del(self, ts, p):
        del self.files[p]
        self._rec(ts, p, None)

    def _is_dir(self, d):
        pre = d.rstrip("/") + "/"
        return any(p.startswith(pre) for p in self.files)

    def create_file(self, ts, p, content):
        if not self._valid(p) or p in self.files or self._is_dir(p):
            return False
        # parent components must not be files
        parts = p.split("/")[1:-1]
        for i in range(1, len(parts) + 1):
            if "/" + "/".join(parts[:i]) in self.files:
                return False
        self._set(ts, p, content)
        return True

    def read_file(self, ts, p):
        return self.files.get(p)

    def write_file(self, ts, p, content):
        if p not in self.files:
            return False
        self._set(ts, p, content)
        return True

    def delete_file(self, ts, p):
        if p not in self.files:
            return False
        self._del(ts, p)
        return True

    def list_dir(self, ts, d):
        pre = d.rstrip("/") + "/"
        if d != "/" and not self._is_dir(d):
            return []
        out = set()
        for p in self.files:
            if p.startswith(pre):
                rest = p[len(pre):]
                out.add(rest.split("/")[0] + "/" if "/" in rest else rest)
        return sorted(out)

    def find_files(self, ts, d, suffix):
        pre = d.rstrip("/") + "/"
        m = [p for p in self.files if p.startswith(pre) and p.endswith(suffix)]
        m.sort(key=lambda p: (-len(self.files[p]), p))
        return [f"{p}({len(self.files[p])})" for p in m]

    def copy_file(self, ts, src, dst):
        if src not in self.files or src == dst:
            return False
        c = self.files[src]
        return self.create_file(ts, dst, c)

    def move_file(self, ts, src, dst):
        if src not in self.files or src == dst:
            return False
        c = self.files[src]
        self._del(ts, src)
        if not self.create_file(ts, dst, c):
            self._set(ts, src, c)  # undo (same ts → overwrites the None)
            return False
        return True

    def delete_dir(self, ts, d):
        pre = d.rstrip("/") + "/"
        victims = [p for p in self.files if p.startswith(pre)]
        for p in victims:
            self._del(ts, p)
        return len(victims)

    def get_file_at(self, ts, p, at_ts):
        h = self.hist.get(p)
        if not h:
            return None
        i = bisect.bisect_right(h[0], at_ts) - 1
        return h[1][i] if i >= 0 else None

    def rollback(self, ts, p, to_ts):
        old = self.get_file_at(ts, p, to_ts)
        if old is None:
            return False
        if p in self.files:
            self._set(ts, p, old)
            return True
        return self.create_file(ts, p, old)
