"""Implement FileSystem here. Spec: problem.md. Tests: python -m unittest tests.TestLevel1 -v"""


class FileSystem:
    def __init__(self):
        pass

    # ── Level 1 ──────────────────────────────────────────────────
    def create_file(self, timestamp: int, path: str, content: str) -> bool:
        raise NotImplementedError

    def read_file(self, timestamp: int, path: str) -> str | None:
        raise NotImplementedError

    def write_file(self, timestamp: int, path: str, content: str) -> bool:
        raise NotImplementedError

    def delete_file(self, timestamp: int, path: str) -> bool:
        raise NotImplementedError

    # ── Level 2 ──────────────────────────────────────────────────
    def list_dir(self, timestamp: int, dir_path: str) -> list[str]:
        raise NotImplementedError

    def find_files(self, timestamp: int, dir_path: str, suffix: str) -> list[str]:
        raise NotImplementedError

    # ── Level 3 ──────────────────────────────────────────────────
    def copy_file(self, timestamp: int, src: str, dst: str) -> bool:
        raise NotImplementedError

    def move_file(self, timestamp: int, src: str, dst: str) -> bool:
        raise NotImplementedError

    def delete_dir(self, timestamp: int, dir_path: str) -> int:
        raise NotImplementedError

    # ── Level 4 ──────────────────────────────────────────────────
    def get_file_at(self, timestamp: int, path: str, at_timestamp: int) -> str | None:
        raise NotImplementedError

    def rollback(self, timestamp: int, path: str, to_timestamp: int) -> bool:
        raise NotImplementedError
