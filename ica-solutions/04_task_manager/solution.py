"""Solution: Task Management System

Data shape:
  self.tasks = {task_id: {"name", "priority", "seq"}}
  self.users = {user_id: quota}
  self.asg   = [{"task", "user", "start", "finish", "done": completed_ts or None}]
Active at ts: start <= ts < finish and done is None.
"""
class TaskManager:
    def __init__(self):
        self.tasks = {}   # id -> {"name","priority","seq"}
        self.users = {}   # uid -> quota
        self.asg = []     # {"task","user","start","finish","done"}
        self.n = 0

    def add_task(self, ts, name, priority):
        self.n += 1
        tid = f"task_id_{self.n}"
        self.tasks[tid] = {"name": name, "priority": priority, "seq": self.n}
        return tid

    def update_task(self, ts, tid, name, priority):
        if tid not in self.tasks:
            return False
        self.tasks[tid]["name"] = name
        self.tasks[tid]["priority"] = priority
        return True

    def get_task(self, ts, tid):
        t = self.tasks.get(tid)
        return f"{t['name']}({t['priority']})" if t else None

    def _order(self, ids):
        return sorted(ids, key=lambda i: (-self.tasks[i]["priority"], self.tasks[i]["seq"]))

    def search_tasks(self, ts, name_filter, max_results):
        if max_results <= 0:
            return []
        return self._order([i for i, t in self.tasks.items() if name_filter in t["name"]])[:max_results]

    def list_tasks_sorted(self, ts, limit):
        if limit <= 0:
            return []
        return self._order(list(self.tasks))[:limit]

    def add_user(self, ts, uid, quota):
        if uid in self.users:
            return False
        self.users[uid] = quota
        return True

    def _active(self, ts, uid):
        return [a for a in self.asg if a["user"] == uid and a["done"] is None and a["start"] <= ts < a["finish"]]

    def assign_task(self, ts, tid, uid, finish_time):
        if tid not in self.tasks or uid not in self.users or finish_time <= ts:
            return False
        act = self._active(ts, uid)
        if len(act) >= self.users[uid] or any(a["task"] == tid for a in act):
            return False
        self.asg.append({"task": tid, "user": uid, "start": ts, "finish": finish_time, "done": None})
        return True

    def get_user_tasks(self, ts, uid):
        if uid not in self.users:
            return []
        act = sorted(self._active(ts, uid), key=lambda a: (a["finish"], a["start"]))
        return [a["task"] for a in act]

    def complete_task(self, ts, tid, uid):
        for a in self._active(ts, uid):
            if a["task"] == tid:
                a["done"] = ts
                return True
        return False

    def get_overdue_assignments(self, ts, uid):
        if uid not in self.users:
            return []
        od = [a for a in self.asg if a["user"] == uid and a["done"] is None and a["finish"] <= ts]
        od.sort(key=lambda a: (a["finish"], a["start"]))
        return [a["task"] for a in od]
