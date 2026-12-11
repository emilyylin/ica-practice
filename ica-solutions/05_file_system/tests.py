"""Run:  python -m unittest tests.TestLevel1 -v"""
import unittest
from solution import FileSystem


class TestLevel1(unittest.TestCase):
    def setUp(self):
        self.fs = FileSystem()

    def test_create_read(self):
        self.assertTrue(self.fs.create_file(1, "/a.txt", "hello"))
        self.assertEqual(self.fs.read_file(2, "/a.txt"), "hello")
        self.assertIsNone(self.fs.read_file(3, "/b.txt"))

    def test_invalid_paths(self):
        self.assertFalse(self.fs.create_file(1, "a.txt", "x"))
        self.assertFalse(self.fs.create_file(2, "/dir/", "x"))
        self.assertFalse(self.fs.create_file(3, "/a//b", "x"))
        self.assertFalse(self.fs.create_file(4, "/", "x"))

    def test_duplicate(self):
        self.fs.create_file(1, "/a", "1")
        self.assertFalse(self.fs.create_file(2, "/a", "2"))
        self.assertEqual(self.fs.read_file(3, "/a"), "1")

    def test_file_vs_dir_conflicts(self):
        self.assertTrue(self.fs.create_file(1, "/docs/a.txt", "x"))
        self.assertFalse(self.fs.create_file(2, "/docs", "x"))          # /docs is a directory
        self.assertTrue(self.fs.create_file(3, "/f", "x"))
        self.assertFalse(self.fs.create_file(4, "/f/inner.txt", "y"))   # /f is a file
        self.assertFalse(self.fs.create_file(5, "/f/deep/inner.txt", "y"))
        self.assertTrue(self.fs.create_file(6, "/docsx", "ok"))         # not under /docs/

    def test_write(self):
        self.assertFalse(self.fs.write_file(1, "/a", "x"))
        self.fs.create_file(2, "/a", "1")
        self.assertTrue(self.fs.write_file(3, "/a", "22"))
        self.assertEqual(self.fs.read_file(4, "/a"), "22")

    def test_delete(self):
        self.fs.create_file(1, "/d/a", "1")
        self.assertTrue(self.fs.delete_file(2, "/d/a"))
        self.assertFalse(self.fs.delete_file(3, "/d/a"))
        self.assertTrue(self.fs.create_file(4, "/d", "now a file"))     # /d no longer a dir

    def test_empty_content(self):
        self.assertTrue(self.fs.create_file(1, "/e", ""))
        self.assertEqual(self.fs.read_file(2, "/e"), "")


class TestLevel2(unittest.TestCase):
    def setUp(self):
        self.fs = FileSystem()
        self.fs.create_file(1, "/a.txt", "12345")
        self.fs.create_file(2, "/docs/b.txt", "123")
        self.fs.create_file(3, "/docs/c.md", "1234567")
        self.fs.create_file(4, "/docs/img/d.png", "1234567")
        self.fs.create_file(5, "/docs/img/raw/e.txt", "1")
        self.fs.create_file(6, "/docsx/f.txt", "123")

    def test_list_root(self):
        self.assertEqual(self.fs.list_dir(7, "/"), ["a.txt", "docs/", "docsx/"])

    def test_list_dir(self):
        self.assertEqual(self.fs.list_dir(7, "/docs"), ["b.txt", "c.md", "img/"])
        self.assertEqual(self.fs.list_dir(8, "/docs/"), ["b.txt", "c.md", "img/"])
        self.assertEqual(self.fs.list_dir(9, "/docs/img"), ["d.png", "raw/"])

    def test_list_missing_or_file(self):
        self.assertEqual(self.fs.list_dir(7, "/nope"), [])
        self.assertEqual(self.fs.list_dir(8, "/a.txt"), [])

    def test_find(self):
        self.assertEqual(self.fs.find_files(7, "/docs", ".txt"), ["/docs/b.txt(3)", "/docs/img/raw/e.txt(1)"])

    def test_find_ties_and_root(self):
        self.assertEqual(self.fs.find_files(7, "/", ""),
                         ["/docs/c.md(7)", "/docs/img/d.png(7)", "/a.txt(5)", "/docs/b.txt(3)",
                          "/docsx/f.txt(3)", "/docs/img/raw/e.txt(1)"])

    def test_find_does_not_leak_sibling_prefix(self):
        self.assertEqual(self.fs.find_files(7, "/docs", "f.txt"), [])

    def test_list_after_delete(self):
        self.fs.delete_file(7, "/docs/img/raw/e.txt")
        self.assertEqual(self.fs.list_dir(8, "/docs/img"), ["d.png"])
        self.assertEqual(self.fs.list_dir(9, "/docs/img/raw"), [])


class TestLevel3(unittest.TestCase):
    def setUp(self):
        self.fs = FileSystem()
        self.fs.create_file(1, "/a", "A")
        self.fs.create_file(2, "/d/x", "XX")
        self.fs.create_file(3, "/d/y", "YYY")
        self.fs.create_file(4, "/d/sub/z", "Z")

    def test_copy(self):
        self.assertTrue(self.fs.copy_file(5, "/a", "/b"))
        self.assertEqual(self.fs.read_file(6, "/b"), "A")
        self.fs.write_file(7, "/a", "changed")
        self.assertEqual(self.fs.read_file(8, "/b"), "A")

    def test_copy_failures(self):
        self.assertFalse(self.fs.copy_file(5, "/nope", "/b"))
        self.assertFalse(self.fs.copy_file(6, "/a", "/a"))
        self.assertFalse(self.fs.copy_file(7, "/a", "/d/x"))     # exists
        self.assertFalse(self.fs.copy_file(8, "/a", "/d"))       # is a dir
        self.assertFalse(self.fs.copy_file(9, "/a", "/a/inner"))  # ancestor is file
        self.assertFalse(self.fs.copy_file(10, "/a", "bad"))

    def test_move(self):
        self.assertTrue(self.fs.move_file(5, "/d/x", "/e/x"))
        self.assertIsNone(self.fs.read_file(6, "/d/x"))
        self.assertEqual(self.fs.read_file(7, "/e/x"), "XX")
        self.assertEqual(self.fs.list_dir(8, "/"), ["a", "d/", "e/"])

    def test_failed_move_changes_nothing(self):
        self.assertFalse(self.fs.move_file(5, "/a", "/d/y"))
        self.assertEqual(self.fs.read_file(6, "/a"), "A")
        self.assertEqual(self.fs.read_file(7, "/d/y"), "YYY")
        self.assertFalse(self.fs.move_file(8, "/a", "/a"))
        self.assertEqual(self.fs.read_file(9, "/a"), "A")

    def test_move_into_own_former_path(self):
        self.assertTrue(self.fs.move_file(5, "/a", "/a/b"))
        self.assertEqual(self.fs.list_dir(6, "/a"), ["b"])

    def test_delete_dir(self):
        self.assertEqual(self.fs.delete_dir(5, "/d"), 3)
        self.assertEqual(self.fs.list_dir(6, "/"), ["a"])
        self.assertEqual(self.fs.delete_dir(7, "/d"), 0)

    def test_delete_dir_prefix_safety(self):
        self.fs.create_file(5, "/dd/q", "Q")
        self.assertEqual(self.fs.delete_dir(6, "/d"), 3)
        self.assertEqual(self.fs.read_file(7, "/dd/q"), "Q")

    def test_delete_root(self):
        self.assertEqual(self.fs.delete_dir(5, "/"), 4)
        self.assertEqual(self.fs.list_dir(6, "/"), [])


class TestLevel4(unittest.TestCase):
    def setUp(self):
        self.fs = FileSystem()

    def test_history_basic(self):
        self.fs.create_file(1, "/a", "v1")
        self.fs.write_file(5, "/a", "v2")
        self.fs.delete_file(9, "/a")
        self.assertIsNone(self.fs.get_file_at(10, "/a", 0))
        self.assertEqual(self.fs.get_file_at(11, "/a", 1), "v1")
        self.assertEqual(self.fs.get_file_at(12, "/a", 4), "v1")
        self.assertEqual(self.fs.get_file_at(13, "/a", 5), "v2")
        self.assertIsNone(self.fs.get_file_at(14, "/a", 9))
        self.assertIsNone(self.fs.get_file_at(15, "/never", 5))

    def test_history_move_copy(self):
        self.fs.create_file(1, "/a", "A")
        self.fs.copy_file(2, "/a", "/c")
        self.fs.move_file(3, "/a", "/b")
        self.assertEqual(self.fs.get_file_at(4, "/a", 2), "A")
        self.assertIsNone(self.fs.get_file_at(5, "/a", 3))
        self.assertIsNone(self.fs.get_file_at(6, "/b", 2))
        self.assertEqual(self.fs.get_file_at(7, "/b", 3), "A")
        self.assertIsNone(self.fs.get_file_at(8, "/c", 1))
        self.assertEqual(self.fs.get_file_at(9, "/c", 2), "A")

    def test_failed_move_keeps_history(self):
        self.fs.create_file(1, "/a", "A")
        self.fs.create_file(2, "/b", "B")
        self.fs.move_file(3, "/a", "/b")
        self.assertEqual(self.fs.get_file_at(4, "/a", 3), "A")
        self.assertEqual(self.fs.get_file_at(5, "/b", 3), "B")

    def test_history_delete_dir(self):
        self.fs.create_file(1, "/d/x", "X")
        self.fs.delete_dir(2, "/d")
        self.assertEqual(self.fs.get_file_at(3, "/d/x", 1), "X")
        self.assertIsNone(self.fs.get_file_at(4, "/d/x", 2))

    def test_rollback_existing(self):
        self.fs.create_file(1, "/a", "v1")
        self.fs.write_file(2, "/a", "v2")
        self.fs.write_file(3, "/a", "v3")
        self.assertTrue(self.fs.rollback(4, "/a", 2))
        self.assertEqual(self.fs.read_file(5, "/a"), "v2")
        self.assertEqual(self.fs.get_file_at(6, "/a", 3), "v3")   # history keeps v3
        self.assertEqual(self.fs.get_file_at(7, "/a", 4), "v2")

    def test_rollback_deleted_recreates(self):
        self.fs.create_file(1, "/a", "v1")
        self.fs.delete_file(2, "/a")
        self.assertTrue(self.fs.rollback(3, "/a", 1))
        self.assertEqual(self.fs.read_file(4, "/a"), "v1")

    def test_rollback_failures(self):
        self.fs.create_file(5, "/a", "v1")
        self.assertFalse(self.fs.rollback(6, "/a", 4))            # didn't exist yet
        self.fs.delete_file(7, "/a")
        self.assertFalse(self.fs.rollback(8, "/a", 7))            # deleted at 7
        self.assertFalse(self.fs.rollback(9, "/ghost", 1))
        self.assertIsNone(self.fs.read_file(10, "/a"))

    def test_rollback_blocked_by_directory(self):
        self.fs.create_file(1, "/a", "v1")
        self.fs.delete_file(2, "/a")
        self.fs.create_file(3, "/a/child", "c")                   # /a is now a dir
        self.assertFalse(self.fs.rollback(4, "/a", 1))
        self.assertEqual(self.fs.list_dir(5, "/a"), ["child"])

    def test_rollback_chain(self):
        self.fs.create_file(1, "/a", "v1")
        self.fs.write_file(2, "/a", "v2")
        self.fs.rollback(3, "/a", 1)       # v1
        self.fs.write_file(4, "/a", "v4")
        self.fs.rollback(5, "/a", 3)       # back to v1 (the rollback's own state)
        self.assertEqual(self.fs.read_file(6, "/a"), "v1")
        self.assertEqual(self.fs.get_file_at(7, "/a", 2), "v2")


if __name__ == "__main__":
    unittest.main()
