import os
import tempfile
import unittest

from bank import (AccountNotFoundError, Account, Bank, BankError, CurrentAccount,
                  InsufficientFundsError, InvalidAmountError, SavingsAccount)


class AccountTests(unittest.TestCase):
    def test_deposit_and_withdraw(self):
        acc = SavingsAccount(1, "Asha", 1000)
        acc.deposit(500)
        acc.withdraw(300)
        self.assertEqual(acc.balance, 1200)
        self.assertEqual(len(acc.history), 3)

    def test_invalid_amounts(self):
        acc = CurrentAccount(1, "Ravi")
        for bad in (0, -5, "abc", True):
            with self.assertRaises(InvalidAmountError):
                acc.deposit(bad)

    def test_savings_minimum_balance(self):
        acc = SavingsAccount(1, "Asha", 1000, min_balance=500)
        with self.assertRaises(InsufficientFundsError):
            acc.withdraw(600)
        acc.withdraw(500)
        self.assertEqual(acc.balance, 500)

    def test_current_overdraft(self):
        acc = CurrentAccount(1, "Ravi", 100, overdraft_limit=1000)
        acc.withdraw(1100)
        self.assertEqual(acc.balance, -1000)
        with self.assertRaises(InsufficientFundsError):
            acc.withdraw(1)

    def test_abstract_class_cannot_be_created(self):
        with self.assertRaises(TypeError):
            Account(1, "x")

    def test_history_is_a_copy(self):
        acc = SavingsAccount(1, "Asha", 100)
        acc.history.clear()
        self.assertEqual(len(acc.history), 1)

    def test_polymorphic_month_end(self):
        savings = SavingsAccount(1, "A", 12000, interest_rate=0.12)
        current = CurrentAccount(2, "B", 0, overdraft_fee=50)
        current.withdraw(200)
        self.assertEqual(savings.monthly_update(), 120.0)
        self.assertEqual(current.monthly_update(), -50)


class BankTests(unittest.TestCase):
    def test_create_and_transfer(self):
        bank = Bank()
        a = bank.create_account("savings", "Asha", 2000)
        b = bank.create_account("current", "Ravi", 100)
        bank.transfer(a.account_number, b.account_number, 1000)
        self.assertEqual(a.balance, 1000)
        self.assertEqual(b.balance, 1100)

    def test_unknown_account_and_type(self):
        bank = Bank()
        with self.assertRaises(AccountNotFoundError):
            bank.get_account(999)
        with self.assertRaises(BankError):
            bank.create_account("gold", "X")

    def test_save_and_load(self):
        bank = Bank()
        acc = bank.create_account("savings", "Asha", 1500)
        acc.withdraw(200)
        path = os.path.join(tempfile.mkdtemp(), "bank.json")
        bank.save(path)
        fresh = Bank()
        fresh.load(path)
        loaded = fresh.get_account(acc.account_number)
        self.assertEqual(loaded.balance, 1300)
        self.assertEqual(len(loaded.history), 2)
        self.assertIsInstance(loaded, SavingsAccount)


if __name__ == "__main__":
    unittest.main()
