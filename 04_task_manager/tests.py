"""Run:  python -m unittest tests.TestLevel1 -v"""
import unittest
from solution import TaskManager


class TestLevel1(unittest.TestCase):
    def setUp(self):
        self.t = TaskManager()

    def test_ids_sequential(self):
        self.assertEqual(self.t.add_task(1, "write", 5), "task_id_1")
        self.assertEqual(self.t.add_task(2, "write", 3), "task_id_2")   # duplicate names ok
        self.assertEqual(self.t.add_task(3, "read", 0), "task_id_3")

    def test_get(self):
        self.t.add_task(1, "write", 5)
        self.assertEqual(self.t.get_task(2, "task_id_1"), "write(5)")
        self.assertIsNone(self.t.get_task(3, "task_id_2"))

    def test_update(self):
        self.t.add_task(1, "write", 5)
        self.assertTrue(self.t.update_task(2, "task_id_1", "edit", 9))
        self.assertEqual(self.t.get_task(3, "task_id_1"), "edit(9)")
        self.assertFalse(self.t.update_task(4, "task_id_7", "x", 1))

    def test_zero_priority(self):
        self.t.add_task(1, "a", 0)
        self.assertEqual(self.t.get_task(2, "task_id_1"), "a(0)")


class TestLevel2(unittest.TestCase):
    def setUp(self):
        self.t = TaskManager()
        self.t.add_task(1, "fix bug", 3)      # 1
        self.t.add_task(2, "write docs", 5)   # 2
        self.t.add_task(3, "fix tests", 5)    # 3
        self.t.add_task(4, "deploy", 1)       # 4
        self.t.add_task(5, "Fix CI", 9)       # 5

    def test_list_sorted(self):
        self.assertEqual(self.t.list_tasks_sorted(6, 10),
                         ["task_id_5", "task_id_2", "task_id_3", "task_id_1", "task_id_4"])
        self.assertEqual(self.t.list_tasks_sorted(7, 2), ["task_id_5", "task_id_2"])
        self.assertEqual(self.t.list_tasks_sorted(8, 0), [])

    def test_search_substring_case_sensitive(self):
        self.assertEqual(self.t.search_tasks(6, "fix", 10), ["task_id_3", "task_id_1"])
        self.assertEqual(self.t.search_tasks(7, "Fix", 10), ["task_id_5"])
        self.assertEqual(self.t.search_tasks(8, "s", 10), ["task_id_2", "task_id_3"])

    def test_search_limits(self):
        self.assertEqual(self.t.search_tasks(6, "", 2), ["task_id_5", "task_id_2"])
        self.assertEqual(self.t.search_tasks(7, "fix", 0), [])
        self.assertEqual(self.t.search_tasks(8, "fix", -1), [])
        self.assertEqual(self.t.search_tasks(9, "zzz", 5), [])

    def test_update_changes_order_and_search(self):
        self.t.update_task(6, "task_id_4", "fix deploy", 100)
        self.assertEqual(self.t.list_tasks_sorted(7, 1), ["task_id_4"])
        self.assertEqual(self.t.search_tasks(8, "fix", 10), ["task_id_4", "task_id_3", "task_id_1"])
        self.t.update_task(9, "task_id_1", "chill", 3)
        self.assertEqual(self.t.search_tasks(10, "fix", 10), ["task_id_4", "task_id_3"])


class TestLevel3(unittest.TestCase):
    def setUp(self):
        self.t = TaskManager()
        for i in range(1, 5):
            self.t.add_task(i, f"t{i}", i)
        self.t.add_user(5, "u", 2)

    def test_add_user(self):
        self.assertFalse(self.t.add_user(6, "u", 5))
        self.assertTrue(self.t.add_user(7, "v", 0))
        self.assertFalse(self.t.assign_task(8, "task_id_1", "v", 100))   # quota 0

    def test_assign_failures(self):
        self.assertFalse(self.t.assign_task(6, "task_id_9", "u", 100))
        self.assertFalse(self.t.assign_task(7, "task_id_1", "ghost", 100))
        self.assertFalse(self.t.assign_task(8, "task_id_1", "u", 8))      # finish <= ts
        self.assertFalse(self.t.assign_task(9, "task_id_1", "u", 3))

    def test_quota(self):
        self.assertTrue(self.t.assign_task(10, "task_id_1", "u", 100))
        self.assertTrue(self.t.assign_task(11, "task_id_2", "u", 50))
        self.assertFalse(self.t.assign_task(12, "task_id_3", "u", 60))

    def test_expiry_frees_quota_half_open(self):
        self.t.assign_task(10, "task_id_1", "u", 20)
        self.t.assign_task(11, "task_id_2", "u", 30)
        self.assertFalse(self.t.assign_task(19, "task_id_3", "u", 40))
        self.assertTrue(self.t.assign_task(20, "task_id_3", "u", 40))     # task 1 ended at 20

    def test_same_task_twice(self):
        self.assertTrue(self.t.assign_task(10, "task_id_1", "u", 20))
        self.assertFalse(self.t.assign_task(11, "task_id_1", "u", 30))    # already active
        self.assertTrue(self.t.assign_task(20, "task_id_1", "u", 30))     # expired → ok again

    def test_same_task_multiple_users(self):
        self.t.add_user(6, "v", 1)
        self.assertTrue(self.t.assign_task(10, "task_id_1", "u", 20))
        self.assertTrue(self.t.assign_task(11, "task_id_1", "v", 20))

    def test_get_user_tasks(self):
        self.t.add_user(6, "w", 5)
        self.t.assign_task(10, "task_id_1", "w", 50)
        self.t.assign_task(11, "task_id_2", "w", 30)
        self.t.assign_task(12, "task_id_3", "w", 50)
        self.t.assign_task(13, "task_id_4", "w", 14)
        self.assertEqual(self.t.get_user_tasks(13, "w"), ["task_id_4", "task_id_2", "task_id_1", "task_id_3"])
        self.assertEqual(self.t.get_user_tasks(14, "w"), ["task_id_2", "task_id_1", "task_id_3"])
        self.assertEqual(self.t.get_user_tasks(30, "w"), ["task_id_1", "task_id_3"])
        self.assertEqual(self.t.get_user_tasks(50, "w"), [])
        self.assertEqual(self.t.get_user_tasks(51, "ghost"), [])


class TestLevel4(unittest.TestCase):
    def setUp(self):
        self.t = TaskManager()
        for i in range(1, 5):
            self.t.add_task(i, f"t{i}", i)
        self.t.add_user(5, "u", 2)

    def test_complete_frees_quota(self):
        self.t.assign_task(10, "task_id_1", "u", 100)
        self.t.assign_task(11, "task_id_2", "u", 100)
        self.assertTrue(self.t.complete_task(12, "task_id_1", "u"))
        self.assertEqual(self.t.get_user_tasks(13, "u"), ["task_id_2"])
        self.assertTrue(self.t.assign_task(14, "task_id_3", "u", 100))

    def test_complete_failures(self):
        self.t.assign_task(10, "task_id_1", "u", 20)
        self.assertFalse(self.t.complete_task(11, "task_id_2", "u"))     # not assigned
        self.assertFalse(self.t.complete_task(12, "task_id_1", "ghost"))
        self.assertTrue(self.t.complete_task(13, "task_id_1", "u"))
        self.assertFalse(self.t.complete_task(14, "task_id_1", "u"))     # already completed
        self.t.assign_task(15, "task_id_2", "u", 20)
        self.assertFalse(self.t.complete_task(20, "task_id_2", "u"))     # expired exactly at 20

    def test_overdue(self):
        self.t.add_user(6, "w", 5)
        self.t.assign_task(10, "task_id_1", "w", 30)
        self.t.assign_task(11, "task_id_2", "w", 20)
        self.t.assign_task(12, "task_id_3", "w", 40)
        self.t.complete_task(15, "task_id_2", "w")
        self.assertEqual(self.t.get_overdue_assignments(29, "w"), [])
        self.assertEqual(self.t.get_overdue_assignments(30, "w"), ["task_id_1"])
        self.assertEqual(self.t.get_overdue_assignments(45, "w"), ["task_id_1", "task_id_3"])
        self.assertEqual(self.t.get_overdue_assignments(46, "ghost"), [])

    def test_overdue_repeated_task(self):
        self.t.assign_task(10, "task_id_1", "u", 20)
        self.t.assign_task(20, "task_id_1", "u", 25)    # same task again after expiry
        self.t.assign_task(21, "task_id_2", "u", 25)
        self.assertEqual(self.t.get_overdue_assignments(30, "u"), ["task_id_1", "task_id_1", "task_id_2"])

    def test_complete_only_that_users_assignment(self):
        self.t.add_user(6, "v", 2)
        self.t.assign_task(10, "task_id_1", "u", 20)
        self.t.assign_task(11, "task_id_1", "v", 20)
        self.t.complete_task(12, "task_id_1", "u")
        self.assertEqual(self.t.get_overdue_assignments(25, "u"), [])
        self.assertEqual(self.t.get_overdue_assignments(26, "v"), ["task_id_1"])


if __name__ == "__main__":
    unittest.main()
