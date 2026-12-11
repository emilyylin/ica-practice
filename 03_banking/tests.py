"""Run:  python -m unittest tests.TestLevel1 -v"""
import unittest
from solution import Bank

DAY = 86_400_000


class TestLevel1(unittest.TestCase):
    def setUp(self):
        self.b = Bank()

    def test_create(self):
        self.assertTrue(self.b.create_account(1, "a"))
        self.assertFalse(self.b.create_account(2, "a"))

    def test_deposit(self):
        self.b.create_account(1, "a")
        self.assertEqual(self.b.deposit(2, "a", 100), 100)
        self.assertEqual(self.b.deposit(3, "a", 50), 150)
        self.assertIsNone(self.b.deposit(4, "ghost", 10))

    def test_transfer(self):
        self.b.create_account(1, "a")
        self.b.create_account(2, "b")
        self.b.deposit(3, "a", 100)
        self.assertEqual(self.b.transfer(4, "a", "b", 40), 60)
        self.assertEqual(self.b.deposit(5, "b", 0), 40)

    def test_transfer_failures_change_nothing(self):
        self.b.create_account(1, "a")
        self.b.create_account(2, "b")
        self.b.deposit(3, "a", 100)
        self.assertIsNone(self.b.transfer(4, "a", "b", 101))
        self.assertIsNone(self.b.transfer(5, "a", "a", 10))
        self.assertIsNone(self.b.transfer(6, "a", "ghost", 10))
        self.assertIsNone(self.b.transfer(7, "ghost", "a", 10))
        self.assertEqual(self.b.deposit(8, "a", 0), 100)
        self.assertEqual(self.b.deposit(9, "b", 0), 0)

    def test_transfer_exact_balance(self):
        self.b.create_account(1, "a")
        self.b.create_account(2, "b")
        self.b.deposit(3, "a", 10)
        self.assertEqual(self.b.transfer(4, "a", "b", 10), 0)


class TestLevel2(unittest.TestCase):
    def setUp(self):
        self.b = Bank()
        for i, a in enumerate(["c", "a", "b", "d"]):
            self.b.create_account(i + 1, a)
            self.b.deposit(i + 10, a, 1000)

    def test_top_spenders(self):
        self.b.transfer(20, "a", "b", 100)
        self.b.transfer(21, "b", "c", 300)
        self.b.transfer(22, "c", "a", 100)
        self.assertEqual(self.b.top_spenders(23, 3), ["b(300)", "a(100)", "c(100)"])

    def test_includes_zero_and_n_larger(self):
        self.b.transfer(20, "d", "a", 5)
        self.assertEqual(self.b.top_spenders(21, 10), ["d(5)", "a(0)", "b(0)", "c(0)"])

    def test_failed_transfer_not_counted(self):
        self.b.transfer(20, "a", "b", 5000)
        self.assertEqual(self.b.top_spenders(21, 1), ["a(0)"])

    def test_incoming_and_deposit_not_counted(self):
        self.b.transfer(20, "a", "b", 10)
        self.b.deposit(21, "b", 999)
        self.assertEqual(self.b.top_spenders(22, 2), ["a(10)", "b(0)"])

    def test_cumulative(self):
        self.b.transfer(20, "b", "a", 10)
        self.b.transfer(21, "b", "c", 15)
        self.b.transfer(22, "a", "c", 20)
        self.assertEqual(self.b.top_spenders(23, 2), ["b(25)", "a(20)"])


class TestLevel3(unittest.TestCase):
    def setUp(self):
        self.b = Bank()
        self.b.create_account(1, "a")
        self.b.create_account(2, "b")
        self.b.deposit(3, "a", 1000)

    def test_pay_and_ids(self):
        self.assertEqual(self.b.pay(10, "a", 100), "payment1")
        self.assertIsNone(self.b.pay(11, "a", 10_000))       # fails, no id consumed
        self.assertIsNone(self.b.pay(12, "ghost", 1))
        self.assertEqual(self.b.pay(13, "a", 100), "payment2")
        self.assertEqual(self.b.deposit(14, "a", 0), 800)

    def test_cashback_timing_boundary(self):
        self.b.pay(10, "a", 250)                              # cashback 5 at 10 + DAY
        self.assertEqual(self.b.deposit(10 + DAY - 1, "a", 0), 750)
        self.assertEqual(self.b.get_payment_status(10 + DAY, "a", "payment1"), "CASHBACK_RECEIVED")
        self.assertEqual(self.b.deposit(10 + DAY + 1, "a", 0), 755)

    def test_status_in_progress(self):
        self.b.pay(10, "a", 100)
        self.assertEqual(self.b.get_payment_status(11, "a", "payment1"), "IN_PROGRESS")

    def test_status_failures(self):
        self.b.pay(10, "a", 100)
        self.assertIsNone(self.b.get_payment_status(11, "b", "payment1"))   # wrong owner
        self.assertIsNone(self.b.get_payment_status(12, "a", "payment9"))
        self.assertIsNone(self.b.get_payment_status(13, "ghost", "payment1"))

    def test_cashback_rounds_down(self):
        self.b.pay(10, "a", 49)          # 0.98 → 0
        self.b.pay(11, "a", 151)         # 3.02 → 3
        self.assertEqual(self.b.deposit(12 + DAY, "a", 0), 1000 - 49 - 151 + 0 + 3)

    def test_pay_counts_outgoing_cashback_not(self):
        self.b.pay(10, "a", 500)
        self.b.transfer(11, "a", "b", 100)
        self.assertEqual(self.b.top_spenders(20 + DAY, 2), ["a(600)", "b(0)"])

    def test_cashback_before_operation_enables_it(self):
        self.b.deposit(4, "b", 100)
        self.b.pay(10, "b", 100)                  # b = 0, cashback 2 at 10+DAY
        self.assertIsNone(self.b.transfer(11, "b", "a", 1))
        self.assertEqual(self.b.transfer(10 + DAY, "b", "a", 2), 0)

    def test_many_cashbacks_order(self):
        self.b.pay(10, "a", 100)    # +2 at 10+DAY
        self.b.pay(20, "a", 200)    # +4 at 20+DAY
        self.b.pay(30, "a", 300)    # +6 at 30+DAY
        self.assertEqual(self.b.deposit(25 + DAY, "a", 0), 400 + 2 + 4)
        self.assertEqual(self.b.get_payment_status(26 + DAY, "a", "payment3"), "IN_PROGRESS")
        self.assertEqual(self.b.deposit(40 + DAY, "a", 0), 412)


class TestLevel4(unittest.TestCase):
    def setUp(self):
        self.b = Bank()
        self.b.create_account(1, "a")
        self.b.create_account(2, "b")
        self.b.deposit(3, "a", 100)
        self.b.deposit(4, "b", 50)

    def test_merge_basic(self):
        self.assertTrue(self.b.merge_accounts(5, "a", "b"))
        self.assertEqual(self.b.deposit(6, "a", 0), 150)
        self.assertIsNone(self.b.deposit(7, "b", 1))
        self.assertFalse(self.b.merge_accounts(8, "a", "b"))

    def test_merge_failures(self):
        self.assertFalse(self.b.merge_accounts(5, "a", "a"))
        self.assertFalse(self.b.merge_accounts(6, "a", "ghost"))
        self.assertFalse(self.b.merge_accounts(7, "ghost", "a"))
        self.assertEqual(self.b.deposit(8, "a", 0), 100)

    def test_merge_combines_outgoing(self):
        self.b.create_account(5, "c")
        self.b.transfer(6, "a", "c", 30)
        self.b.transfer(7, "b", "c", 20)
        self.b.merge_accounts(8, "a", "b")
        self.assertEqual(self.b.top_spenders(9, 5), ["a(50)", "c(0)"])

    def test_merge_moves_payments_and_cashback(self):
        self.b.pay(10, "b", 50)                     # payment1, +1 at 10+DAY
        self.b.merge_accounts(11, "a", "b")
        self.assertEqual(self.b.get_payment_status(12, "a", "payment1"), "IN_PROGRESS")
        self.assertIsNone(self.b.get_payment_status(13, "b", "payment1"))
        self.assertEqual(self.b.deposit(10 + DAY, "a", 0), 101)
        self.assertEqual(self.b.get_payment_status(20 + DAY, "a", "payment1"), "CASHBACK_RECEIVED")

    def test_recreate_after_merge(self):
        self.b.pay(10, "b", 50)
        self.b.merge_accounts(11, "a", "b")
        self.assertTrue(self.b.create_account(12, "b"))
        self.assertEqual(self.b.deposit(13, "b", 0), 0)
        self.assertIsNone(self.b.get_payment_status(14, "b", "payment1"))
        self.assertEqual(self.b.top_spenders(15, 5), ["a(50)", "b(0)"])

    def test_get_balance_history(self):
        self.b.transfer(10, "a", "b", 30)      # a 70, b 80
        self.b.deposit(20, "a", 5)             # a 75
        self.assertIsNone(self.b.get_balance(21, "a", 0))
        self.assertEqual(self.b.get_balance(22, "a", 1), 0)
        self.assertEqual(self.b.get_balance(23, "a", 3), 100)
        self.assertEqual(self.b.get_balance(24, "a", 9), 100)
        self.assertEqual(self.b.get_balance(25, "a", 10), 70)
        self.assertEqual(self.b.get_balance(26, "b", 15), 80)
        self.assertEqual(self.b.get_balance(27, "a", 27), 75)
        self.assertIsNone(self.b.get_balance(28, "ghost", 5))

    def test_get_balance_merge(self):
        self.b.merge_accounts(10, "a", "b")
        self.assertEqual(self.b.get_balance(11, "b", 9), 50)
        self.assertIsNone(self.b.get_balance(12, "b", 10))
        self.assertEqual(self.b.get_balance(13, "a", 9), 100)
        self.assertEqual(self.b.get_balance(14, "a", 10), 150)

    def test_get_balance_cashback_at_due_time(self):
        self.b.pay(10, "a", 100)              # a 0, +2 at 10+DAY
        # nothing happens until much later, but history must show cashback at its due time
        self.assertEqual(self.b.get_balance(5 * DAY, "a", 10 + DAY - 1), 0)
        self.assertEqual(self.b.get_balance(5 * DAY + 1, "a", 10 + DAY), 2)

    def test_get_balance_recreated_account_lives(self):
        self.b.merge_accounts(10, "a", "b")    # b's first life ends at 10 with 50
        self.b.create_account(20, "b")
        self.b.deposit(30, "b", 7)
        self.assertEqual(self.b.get_balance(31, "b", 5), 50)
        self.assertIsNone(self.b.get_balance(32, "b", 15))
        self.assertEqual(self.b.get_balance(33, "b", 25), 0)
        self.assertEqual(self.b.get_balance(34, "b", 30), 7)

    def test_get_balance_merged_cashback_goes_to_target(self):
        self.b.pay(10, "b", 50)                # b 0, +1 at 10+DAY
        self.b.merge_accounts(20, "a", "b")    # a 100
        self.assertEqual(self.b.get_balance(2 * DAY, "a", 10 + DAY), 101)
        self.assertIsNone(self.b.get_balance(2 * DAY + 1, "b", 10 + DAY))


if __name__ == "__main__":
    unittest.main()
