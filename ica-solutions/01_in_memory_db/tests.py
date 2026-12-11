"""Run:  python -m unittest tests.TestLevel1 -v   (then TestLevel2, 3, 4, or just `python -m unittest tests -v`)"""
import unittest
from solution import InMemoryDB


class TestLevel1(unittest.TestCase):
    def setUp(self):
        self.db = InMemoryDB()

    def test_set_get(self):
        self.db.set(1, "user1", "name", "alice")
        self.assertEqual(self.db.get(2, "user1", "name"), "alice")

    def test_get_missing(self):
        self.assertIsNone(self.db.get(1, "nope", "x"))
        self.db.set(2, "k", "a", "1")
        self.assertIsNone(self.db.get(3, "k", "b"))

    def test_overwrite(self):
        self.db.set(1, "k", "f", "v1")
        self.db.set(2, "k", "f", "v2")
        self.assertEqual(self.db.get(3, "k", "f"), "v2")

    def test_delete(self):
        self.db.set(1, "k", "f", "v")
        self.assertTrue(self.db.delete(2, "k", "f"))
        self.assertIsNone(self.db.get(3, "k", "f"))
        self.assertFalse(self.db.delete(4, "k", "f"))
        self.assertFalse(self.db.delete(5, "ghost", "f"))

    def test_fields_independent(self):
        self.db.set(1, "k", "a", "1")
        self.db.set(2, "k", "b", "2")
        self.db.delete(3, "k", "a")
        self.assertEqual(self.db.get(4, "k", "b"), "2")

    def test_empty_string_value(self):
        self.db.set(1, "k", "f", "")
        self.assertEqual(self.db.get(2, "k", "f"), "")
        self.assertTrue(self.db.delete(3, "k", "f"))


class TestLevel2(unittest.TestCase):
    def setUp(self):
        self.db = InMemoryDB()
        self.db.set(1, "k", "b", "2")
        self.db.set(2, "k", "a", "1")
        self.db.set(3, "k", "ab", "3")
        self.db.set(4, "other", "a", "x")

    def test_scan_sorted(self):
        self.assertEqual(self.db.scan(5, "k"), ["a(1)", "ab(3)", "b(2)"])

    def test_scan_missing(self):
        self.assertEqual(self.db.scan(5, "zzz"), [])

    def test_prefix(self):
        self.assertEqual(self.db.scan_by_prefix(5, "k", "a"), ["a(1)", "ab(3)"])
        self.assertEqual(self.db.scan_by_prefix(6, "k", "c"), [])
        self.assertEqual(self.db.scan_by_prefix(7, "k", ""), ["a(1)", "ab(3)", "b(2)"])

    def test_scan_after_delete(self):
        self.db.delete(5, "k", "ab")
        self.assertEqual(self.db.scan(6, "k"), ["a(1)", "b(2)"])
        self.db.delete(7, "other", "a")
        self.assertEqual(self.db.scan(8, "other"), [])

    def test_capitalization_sort(self):
        db = InMemoryDB()
        db.set(1, "k", "b", "1")
        db.set(2, "k", "B", "2")
        db.set(3, "k", "a", "3")
        self.assertEqual(db.scan(4, "k"), ["B(2)", "a(3)", "b(1)"])  # plain string order


class TestLevel3(unittest.TestCase):
    def setUp(self):
        self.db = InMemoryDB()

    def test_ttl_boundary(self):
        self.db.set_with_ttl(10, "k", "f", "v", 5)    # alive [10, 15)
        self.assertEqual(self.db.get(14, "k", "f"), "v")
        self.assertIsNone(self.db.get(15, "k", "f"))

    def test_expired_hidden_everywhere(self):
        self.db.set_with_ttl(1, "k", "a", "1", 3)    # dies at 4
        self.db.set(2, "k", "b", "2")
        self.assertEqual(self.db.scan(3, "k"), ["a(1)", "b(2)"])
        self.assertEqual(self.db.scan(4, "k"), ["b(2)"])
        self.assertFalse(self.db.delete(5, "k", "a"))
        self.assertFalse(self.db.compare_and_set(6, "k", "a", "1", "z"))
        self.assertFalse(self.db.compare_and_delete(7, "k", "a", "1"))
        self.assertEqual(self.db.scan_by_prefix(8, "k", "a"), [])

    def test_plain_set_clears_ttl(self):
        self.db.set_with_ttl(1, "k", "f", "v", 2)
        self.db.set(2, "k", "f", "w")
        self.assertEqual(self.db.get(100, "k", "f"), "w")

    def test_ttl_overwrites_plain(self):
        self.db.set(1, "k", "f", "v")
        self.db.set_with_ttl(2, "k", "f", "w", 3)
        self.assertEqual(self.db.get(4, "k", "f"), "w")
        self.assertIsNone(self.db.get(5, "k", "f"))

    def test_set_after_expiry_revives(self):
        self.db.set_with_ttl(1, "k", "f", "v", 1)
        self.assertIsNone(self.db.get(2, "k", "f"))
        self.db.set_with_ttl(3, "k", "f", "w", 10)
        self.assertEqual(self.db.get(12, "k", "f"), "w")

    def test_cas_keeps_expiry(self):
        self.db.set_with_ttl(1, "k", "f", "v", 10)  # dies at 11
        self.assertTrue(self.db.compare_and_set(5, "k", "f", "v", "w"))
        self.assertEqual(self.db.get(10, "k", "f"), "w")
        self.assertIsNone(self.db.get(11, "k", "f"))

    def test_cas_no_ttl_stays_forever(self):
        self.db.set(1, "k", "f", "v")
        self.assertTrue(self.db.compare_and_set(2, "k", "f", "v", "w"))
        self.assertEqual(self.db.get(10**9, "k", "f"), "w")

    def test_cas_wrong_expected(self):
        self.db.set(1, "k", "f", "v")
        self.assertFalse(self.db.compare_and_set(2, "k", "f", "nope", "w"))
        self.assertEqual(self.db.get(3, "k", "f"), "v")
        self.assertFalse(self.db.compare_and_set(4, "k", "missing", "v", "w"))
        self.assertIsNone(self.db.get(5, "k", "missing"))

    def test_cas_with_ttl_fresh_lifetime(self):
        self.db.set(1, "k", "f", "v")
        self.assertTrue(self.db.compare_and_set_with_ttl(2, "k", "f", "v", "w", 3))  # [2,5)
        self.assertEqual(self.db.get(4, "k", "f"), "w")
        self.assertIsNone(self.db.get(5, "k", "f"))

    def test_cas_with_ttl_extends(self):
        self.db.set_with_ttl(1, "k", "f", "v", 2)   # dies at 3
        self.assertTrue(self.db.compare_and_set_with_ttl(2, "k", "f", "v", "w", 100))
        self.assertEqual(self.db.get(50, "k", "f"), "w")

    def test_compare_and_delete(self):
        self.db.set(1, "k", "f", "v")
        self.assertFalse(self.db.compare_and_delete(2, "k", "f", "x"))
        self.assertTrue(self.db.compare_and_delete(3, "k", "f", "v"))
        self.assertIsNone(self.db.get(4, "k", "f"))
        self.assertEqual(self.db.scan(5, "k"), [])


class TestLevel4(unittest.TestCase):
    def setUp(self):
        self.db = InMemoryDB()

    def test_backup_counts_alive_records(self):
        self.db.set(1, "a", "f", "1")
        self.db.set_with_ttl(2, "b", "f", "2", 3)   # dies at 5
        self.db.set(3, "c", "f", "3")
        self.db.delete(4, "c", "f")
        self.assertEqual(self.db.backup(5), 1)      # only "a"
        self.assertEqual(self.db.backup(6), 1)

    def test_backup_empty(self):
        self.assertEqual(self.db.backup(1), 0)

    def test_restore_no_backup(self):
        self.db.set(1, "a", "f", "1")
        self.assertFalse(self.db.restore(2, 1))
        self.assertEqual(self.db.get(3, "a", "f"), "1")

    def test_restore_basic(self):
        self.db.set(1, "a", "f", "1")
        self.assertEqual(self.db.backup(2), 1)
        self.db.set(3, "a", "f", "changed")
        self.db.set(4, "a", "g", "new")
        self.db.set(5, "b", "x", "y")
        self.assertTrue(self.db.restore(6, 2))
        self.assertEqual(self.db.scan(7, "a"), ["f(1)"])
        self.assertEqual(self.db.scan(8, "b"), [])

    def test_restore_picks_latest_at_or_before(self):
        self.db.set(1, "a", "f", "v1")
        self.db.backup(2)
        self.db.set(3, "a", "f", "v2")
        self.db.backup(4)
        self.db.set(5, "a", "f", "v3")
        self.db.backup(6)
        self.assertTrue(self.db.restore(7, 5))       # latest <= 5 is backup@4
        self.assertEqual(self.db.get(8, "a", "f"), "v2")
        self.assertTrue(self.db.restore(9, 2))       # exactly at 2
        self.assertEqual(self.db.get(10, "a", "f"), "v1")
        self.assertFalse(self.db.restore(11, 1))
        self.assertEqual(self.db.get(12, "a", "f"), "v1")

    def test_restore_recalculates_ttl(self):
        self.db.set_with_ttl(10, "a", "f", "v", 20)   # dies at 30
        self.db.backup(25)                             # 5 left
        self.db.set(26, "a", "f", "other")
        self.db.restore(100, 25)                       # now dies at 105
        self.assertEqual(self.db.get(104, "a", "f"), "v")
        self.assertIsNone(self.db.get(105, "a", "f"))

    def test_restore_twice_and_isolation(self):
        self.db.set(1, "a", "f", "v")
        self.db.backup(2)
        self.db.restore(3, 2)
        self.db.set(4, "a", "f", "mutated")
        self.db.set(5, "a", "g", "extra")
        self.db.restore(6, 2)
        self.assertEqual(self.db.scan(7, "a"), ["f(v)"])

    def test_restore_ttl_twice(self):
        self.db.set_with_ttl(1, "a", "f", "v", 10)   # dies 11, backup at 5 → 6 left
        self.db.backup(5)
        self.db.restore(20, 5)                       # dies 26
        self.assertEqual(self.db.get(25, "a", "f"), "v")
        self.db.restore(30, 5)                       # dies 36
        self.assertEqual(self.db.get(35, "a", "f"), "v")
        self.assertIsNone(self.db.get(36, "a", "f"))

    def test_value_at_basic(self):
        self.db.set(1, "a", "f", "v1")
        self.db.set(5, "a", "f", "v2")
        self.db.delete(9, "a", "f")
        self.assertIsNone(self.db.get_value_at(10, "a", "f", 0))
        self.assertEqual(self.db.get_value_at(11, "a", "f", 1), "v1")
        self.assertEqual(self.db.get_value_at(12, "a", "f", 4), "v1")
        self.assertEqual(self.db.get_value_at(13, "a", "f", 5), "v2")
        self.assertIsNone(self.db.get_value_at(14, "a", "f", 9))
        self.assertIsNone(self.db.get_value_at(15, "zz", "f", 5))

    def test_value_at_ttl(self):
        self.db.set_with_ttl(1, "a", "f", "v", 4)   # dies 5
        self.assertEqual(self.db.get_value_at(10, "a", "f", 4), "v")
        self.assertIsNone(self.db.get_value_at(11, "a", "f", 5))

    def test_value_at_cas(self):
        self.db.set(1, "a", "f", "v")
        self.db.compare_and_set(3, "a", "f", "v", "w")
        self.db.compare_and_set(4, "a", "f", "nope", "x")   # fails, no change
        self.assertEqual(self.db.get_value_at(5, "a", "f", 2), "v")
        self.assertEqual(self.db.get_value_at(6, "a", "f", 4), "w")

    def test_value_at_across_restore(self):
        self.db.set_with_ttl(1, "a", "f", "old", 10)   # dies 11
        self.db.set(2, "a", "g", "keep")
        self.db.backup(3)                               # f: 8 left
        self.db.set(4, "a", "f", "new")
        self.db.set(5, "a", "h", "temp")
        self.db.restore(6, 3)                           # f → old, dies 14; h removed
        self.assertEqual(self.db.get_value_at(7, "a", "f", 5), "new")
        self.assertEqual(self.db.get_value_at(8, "a", "f", 6), "old")
        self.assertEqual(self.db.get_value_at(9, "a", "h", 5), "temp")
        self.assertIsNone(self.db.get_value_at(10, "a", "h", 6))
        self.assertEqual(self.db.get_value_at(11, "a", "g", 6), "keep")
        self.assertEqual(self.db.get_value_at(20, "a", "f", 13), "old")
        self.assertIsNone(self.db.get_value_at(21, "a", "f", 14))

    def test_value_at_before_backup_unchanged_by_restore(self):
        self.db.set(1, "a", "f", "x")
        self.db.backup(2)
        self.db.set(3, "a", "f", "y")
        self.db.restore(4, 2)
        self.assertEqual(self.db.get_value_at(5, "a", "f", 3), "y")
        self.assertEqual(self.db.get_value_at(6, "a", "f", 4), "x")


if __name__ == "__main__":
    unittest.main()
