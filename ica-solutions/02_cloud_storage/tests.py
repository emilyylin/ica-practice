"""Run:  python -m unittest tests.TestLevel1 -v"""
import unittest
from solution import CloudStorage


class TestLevel1(unittest.TestCase):
    def setUp(self):
        self.s = CloudStorage()

    def test_add_get(self):
        self.assertTrue(self.s.add_file(1, "/a.txt", 10))
        self.assertEqual(self.s.get_file_size(2, "/a.txt"), 10)

    def test_duplicate(self):
        self.s.add_file(1, "f", 10)
        self.assertFalse(self.s.add_file(2, "f", 99))
        self.assertEqual(self.s.get_file_size(3, "f"), 10)

    def test_missing(self):
        self.assertIsNone(self.s.get_file_size(1, "nope"))
        self.assertIsNone(self.s.delete_file(2, "nope"))

    def test_delete_returns_size(self):
        self.s.add_file(1, "f", 7)
        self.assertEqual(self.s.delete_file(2, "f"), 7)
        self.assertIsNone(self.s.get_file_size(3, "f"))
        self.assertTrue(self.s.add_file(4, "f", 3))
        self.assertEqual(self.s.get_file_size(5, "f"), 3)


class TestLevel2(unittest.TestCase):
    def setUp(self):
        self.s = CloudStorage()
        for i, (n, sz) in enumerate([("/dir/a", 10), ("/dir/b", 30), ("/dir/c", 10),
                                     ("/dir2/d", 50), ("/other", 30)]):
            self.s.add_file(i + 1, n, sz)

    def test_largest_prefix(self):
        self.assertEqual(self.s.get_n_largest(10, "/dir/", 2), ["/dir/b(30)", "/dir/a(10)"])

    def test_ties_by_name(self):
        self.assertEqual(self.s.get_n_largest(10, "/dir/", 10), ["/dir/b(30)", "/dir/a(10)", "/dir/c(10)"])

    def test_prefix_without_slash(self):
        self.assertEqual(self.s.get_n_largest(10, "/dir", 10),
                         ["/dir2/d(50)", "/dir/b(30)", "/dir/a(10)", "/dir/c(10)"])

    def test_empty_prefix_all(self):
        self.assertEqual(self.s.get_n_largest(10, "", 3), ["/dir2/d(50)", "/dir/b(30)", "/other(30)"])

    def test_no_match(self):
        self.assertEqual(self.s.get_n_largest(10, "/zzz", 5), [])

    def test_after_delete(self):
        self.s.delete_file(10, "/dir2/d")
        self.assertEqual(self.s.get_n_largest(11, "", 1), ["/dir/b(30)"])


class TestLevel3(unittest.TestCase):
    def setUp(self):
        self.s = CloudStorage()

    def test_add_user(self):
        self.assertTrue(self.s.add_user(1, "u1", 100))
        self.assertFalse(self.s.add_user(2, "u1", 50))
        self.assertFalse(self.s.add_user(3, "admin", 50))

    def test_add_file_by_capacity(self):
        self.s.add_user(1, "u1", 100)
        self.assertEqual(self.s.add_file_by(2, "u1", "a", 60), 40)
        self.assertIsNone(self.s.add_file_by(3, "u1", "b", 41))
        self.assertEqual(self.s.add_file_by(4, "u1", "b", 40), 0)
        self.assertIsNone(self.s.add_file_by(5, "u1", "c", 1))

    def test_add_file_by_failures(self):
        self.s.add_user(1, "u1", 100)
        self.s.add_file(2, "taken", 1)
        self.assertIsNone(self.s.add_file_by(3, "ghost", "x", 1))
        self.assertIsNone(self.s.add_file_by(4, "u1", "taken", 1))
        self.assertEqual(self.s.add_file_by(5, "u1", "x", 100), 0)

    def test_delete_frees_capacity(self):
        self.s.add_user(1, "u1", 10)
        self.s.add_file_by(2, "u1", "a", 10)
        self.assertEqual(self.s.delete_file(3, "a"), 10)
        self.assertEqual(self.s.add_file_by(4, "u1", "b", 4), 6)

    def test_admin_add_file_unlimited(self):
        self.assertTrue(self.s.add_file(1, "big", 10**12))
        self.assertTrue(self.s.add_file(2, "big2", 10**12))

    def test_merge(self):
        self.s.add_user(1, "u1", 100)
        self.s.add_user(2, "u2", 50)
        self.s.add_file_by(3, "u1", "a", 70)    # u1 left 30
        self.s.add_file_by(4, "u2", "b", 20)    # u2 left 30
        self.assertEqual(self.s.merge_user(5, "u1", "u2"), 60)   # cap 150, used 90
        self.assertIsNone(self.s.add_file_by(6, "u2", "c", 1))
        self.assertEqual(self.s.add_file_by(7, "u1", "c", 60), 0)
        # b now belongs to u1: deleting it frees u1's capacity
        self.assertEqual(self.s.delete_file(8, "b"), 20)
        self.assertEqual(self.s.add_file_by(9, "u1", "d", 20), 0)

    def test_merge_failures(self):
        self.s.add_user(1, "u1", 10)
        self.assertIsNone(self.s.merge_user(2, "u1", "u1"))
        self.assertIsNone(self.s.merge_user(3, "u1", "ghost"))
        self.assertIsNone(self.s.merge_user(4, "ghost", "u1"))
        self.assertIsNone(self.s.merge_user(5, "admin", "u1"))
        self.assertIsNone(self.s.merge_user(6, "u1", "admin"))
        self.assertEqual(self.s.add_file_by(7, "u1", "a", 10), 0)

    def test_merged_id_recreated(self):
        self.s.add_user(1, "u1", 10)
        self.s.add_user(2, "u2", 10)
        self.s.add_file_by(3, "u2", "a", 5)
        self.s.merge_user(4, "u1", "u2")
        self.assertTrue(self.s.add_user(5, "u2", 3))
        self.assertEqual(self.s.add_file_by(6, "u2", "b", 3), 0)   # fresh: a isn't counted

    def test_largest_includes_user_files(self):
        self.s.add_user(1, "u1", 100)
        self.s.add_file(2, "x", 5)
        self.s.add_file_by(3, "u1", "y", 9)
        self.assertEqual(self.s.get_n_largest(4, "", 5), ["y(9)", "x(5)"])


class TestLevel4(unittest.TestCase):
    def setUp(self):
        self.s = CloudStorage()
        self.s.add_user(1, "u1", 100)
        self.s.add_user(2, "u2", 100)

    def test_backup_missing_user(self):
        self.assertIsNone(self.s.backup_user(3, "ghost"))
        self.assertIsNone(self.s.restore_user(4, "ghost"))

    def test_backup_count(self):
        self.assertEqual(self.s.backup_user(3, "u1"), 0)
        self.s.add_file_by(4, "u1", "a", 10)
        self.s.add_file_by(5, "u1", "b", 10)
        self.s.add_file_by(6, "u2", "c", 10)
        self.assertEqual(self.s.backup_user(7, "u1"), 2)

    def test_restore_no_backup_wipes(self):
        self.s.add_file_by(3, "u1", "a", 10)
        self.assertEqual(self.s.restore_user(4, "u1"), 0)
        self.assertIsNone(self.s.get_file_size(5, "a"))
        self.assertEqual(self.s.add_file_by(6, "u1", "z", 100), 0)

    def test_restore_basic(self):
        self.s.add_file_by(3, "u1", "a", 10)
        self.s.add_file_by(4, "u1", "b", 20)
        self.s.backup_user(5, "u1")
        self.s.delete_file(6, "a")
        self.s.add_file_by(7, "u1", "c", 30)
        self.assertEqual(self.s.restore_user(8, "u1"), 2)
        self.assertEqual(self.s.get_n_largest(9, "", 10), ["b(20)", "a(10)"])
        self.assertEqual(self.s.add_file_by(10, "u1", "d", 70), 0)

    def test_restore_skips_conflicts(self):
        self.s.add_file_by(3, "u1", "a", 10)
        self.s.add_file_by(4, "u1", "b", 20)
        self.s.backup_user(5, "u1")
        self.s.delete_file(6, "a")
        self.s.delete_file(7, "b")
        self.s.add_file_by(8, "u2", "a", 1)   # u2 grabs "a"
        self.s.add_file(9, "b", 2)            # admin grabs "b"
        self.assertEqual(self.s.restore_user(10, "u1"), 0)
        self.assertEqual(self.s.get_file_size(11, "a"), 1)
        self.assertEqual(self.s.get_file_size(12, "b"), 2)

    def test_restore_own_current_name_not_conflict(self):
        self.s.add_file_by(3, "u1", "a", 10)
        self.s.backup_user(4, "u1")
        self.s.delete_file(5, "a")
        self.s.add_file_by(6, "u1", "a", 99)   # u1 itself re-uses the name
        self.assertEqual(self.s.restore_user(7, "u1"), 1)
        self.assertEqual(self.s.get_file_size(8, "a"), 10)
        self.assertEqual(self.s.add_file_by(9, "u1", "x", 90), 0)

    def test_backup_overwrites_and_persists(self):
        self.s.add_file_by(3, "u1", "a", 10)
        self.s.backup_user(4, "u1")
        self.s.add_file_by(5, "u1", "b", 10)
        self.assertEqual(self.s.backup_user(6, "u1"), 2)
        self.s.delete_file(7, "a")
        self.s.delete_file(8, "b")
        self.assertEqual(self.s.restore_user(9, "u1"), 2)
        self.s.delete_file(10, "a")
        self.assertEqual(self.s.restore_user(11, "u1"), 2)   # backup still there

    def test_backup_not_mutated_by_merge_into(self):
        self.s.add_file_by(3, "u1", "a", 10)
        self.s.backup_user(4, "u1")
        self.s.add_file_by(5, "u2", "b", 10)
        self.s.merge_user(6, "u1", "u2")        # u1 now owns a, b; backup has only a
        self.assertEqual(self.s.restore_user(7, "u1"), 1)
        self.assertIsNone(self.s.get_file_size(8, "b"))
        self.assertEqual(self.s.add_file_by(9, "u1", "big", 190), 0)   # cap 200, used 10

    def test_merge_drops_source_backup(self):
        self.s.add_file_by(3, "u2", "b", 10)
        self.s.backup_user(4, "u2")
        self.s.merge_user(5, "u1", "u2")
        self.s.add_user(6, "u2", 50)
        self.assertEqual(self.s.restore_user(7, "u2"), 0)
        self.assertEqual(self.s.get_file_size(8, "b"), 10)   # still u1's file


if __name__ == "__main__":
    unittest.main()
