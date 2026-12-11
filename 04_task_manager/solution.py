"""Implement TaskManager here. Spec: problem.md. Tests: python -m unittest tests.TestLevel1 -v"""


class TaskManager:
    def __init__(self):
        pass

    # ── Level 1 ──────────────────────────────────────────────────
    def add_task(self, timestamp: int, name: str, priority: int) -> str:
        raise NotImplementedError

    def update_task(self, timestamp: int, task_id: str, name: str, priority: int) -> bool:
        raise NotImplementedError

    def get_task(self, timestamp: int, task_id: str) -> str | None:
        raise NotImplementedError

    # ── Level 2 ──────────────────────────────────────────────────
    def search_tasks(self, timestamp: int, name_filter: str, max_results: int) -> list[str]:
        raise NotImplementedError

    def list_tasks_sorted(self, timestamp: int, limit: int) -> list[str]:
        raise NotImplementedError

    # ── Level 3 ──────────────────────────────────────────────────
    def add_user(self, timestamp: int, user_id: str, quota: int) -> bool:
        raise NotImplementedError

    def assign_task(self, timestamp: int, task_id: str, user_id: str, finish_time: int) -> bool:
        raise NotImplementedError

    def get_user_tasks(self, timestamp: int, user_id: str) -> list[str]:
        raise NotImplementedError

    # ── Level 4 ──────────────────────────────────────────────────
    def complete_task(self, timestamp: int, task_id: str, user_id: str) -> bool:
        raise NotImplementedError

    def get_overdue_assignments(self, timestamp: int, user_id: str) -> list[str]:
        raise NotImplementedError
