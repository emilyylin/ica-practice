"""Implement CloudStorage here. Spec: problem.md. Tests: python -m unittest tests.TestLevel1 -v"""


class CloudStorage:
    def __init__(self):
        pass

    # ── Level 1 ──────────────────────────────────────────────────
    def add_file(self, timestamp: int, name: str, size: int) -> bool:
        raise NotImplementedError

    def get_file_size(self, timestamp: int, name: str) -> int | None:
        raise NotImplementedError

    def delete_file(self, timestamp: int, name: str) -> int | None:
        raise NotImplementedError

    # ── Level 2 ──────────────────────────────────────────────────
    def get_n_largest(self, timestamp: int, prefix: str, n: int) -> list[str]:
        raise NotImplementedError

    # ── Level 3 ──────────────────────────────────────────────────
    def add_user(self, timestamp: int, user_id: str, capacity: int) -> bool:
        raise NotImplementedError

    def add_file_by(self, timestamp: int, user_id: str, name: str, size: int) -> int | None:
        raise NotImplementedError

    def merge_user(self, timestamp: int, user_id_1: str, user_id_2: str) -> int | None:
        raise NotImplementedError

    # ── Level 4 ──────────────────────────────────────────────────
    def backup_user(self, timestamp: int, user_id: str) -> int | None:
        raise NotImplementedError

    def restore_user(self, timestamp: int, user_id: str) -> int | None:
        raise NotImplementedError
