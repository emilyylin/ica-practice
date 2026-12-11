"""Implement InMemoryDB here. Spec: problem.md. Tests: python -m unittest tests.TestLevel1 -v"""


class InMemoryDB:

    def __init__(self):
        self.database={}  # key -> {field: (value, expires_at)}
        self.backups = [] # (ts, {key: {field: (value, rem|None)}})

    # ── Level 1 ──────────────────────────────────────────────────
    def set(self, timestamp: int, key: str, field: str, value: str) -> None:
        self.database.setdefault(key,{})[field] = (value, float("inf"))

    def get(self, timestamp: int, key: str, field: str) -> str | None:
        if not self.alive(timestamp, key, field):
            return None

        return self.database[key][field][0]

    def delete(self, timestamp: int, key: str, field: str) -> bool:
        
        if not self.alive(timestamp, key, field):
            return None

        print("before delete: ", self.database)
        del self.database[key][field]

        print("after field delete delete: ", self.database)
        
        if not self.database[key]:
            del self.database[key]
            print("after key delete: ", self.database)

        return True

    # ── Level 2 ──────────────────────────────────────────────────
    def scan(self, timestamp: int, key: str) -> list[str]:
        return self.scan_by_prefix(timestamp, key, "")

    def scan_by_prefix(self, timestamp: int, key: str, prefix: str) -> list[str]:
        record = self.database.get(key,{})

        return [f"{field}({value})" for field, (value, exp) in sorted(record.items()) if field.startswith(prefix) and timestamp < exp ]

    # ── Level 3 ──────────────────────────────────────────────────
    def set_with_ttl(self, timestamp: int, key: str, field: str, value: str, ttl: int) -> None:
        self.database.setdefault(key,{})[field] = (value, timestamp + ttl)
        print("set with ttl: ", self.database)
    
    def alive(self, timestamp: int, key:str, field: str):
        if key not in self.database or field not in self.database[key]:
            print("not alive")
            return False

        value, exp = self.database[key][field]
        return timestamp < exp

    def compare_and_set(self, timestamp: int, key: str, field: str, expected_value: str, new_value: str) -> bool:
        if not self.alive(timestamp, key, field):
            return False 

        current, exp = self.database[key][field]

        if current != expected_value:
            return False

        self.database[key][field] = (new_value, exp)
        return True

    def compare_and_set_with_ttl(self, timestamp: int, key: str, field: str, expected_value: str, new_value: str, ttl: int) -> bool:

        if not self.alive(timestamp, key, field):
            return False

        current, exp = self.database[key][field] 

        print("current, exp", current, exp)

        if current != expected_value:                   
            return False

        self.set_with_ttl(timestamp, key, field, new_value, ttl)
        print("after CAS:", self.database)
        return True

    def compare_and_delete(self, timestamp: int, key: str, field: str, expected_value: str) -> bool:
        if not self.alive(timestamp, key, field):
            return False
        
        current, exp = self.database[key][field]
        if current != expected_value:
            return False
        
        self.delete(timestamp, key, field)
        print("after cad delete")

        return True

    # ── Level 4 ──────────────────────────────────────────────────
    def backup(self, timestamp: int) -> int:
        raise NotImplementedError

    def restore(self, timestamp: int, timestamp_to_restore: int) -> bool:
        raise NotImplementedError

    def get_value_at(self, timestamp: int, key: str, field: str, at_timestamp: int) -> str | None:
        raise NotImplementedError
