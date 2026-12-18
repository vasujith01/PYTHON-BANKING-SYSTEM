"""Core classes for the Python Banking System.

OOP concepts demonstrated
-------------------------
* Classes, objects, constructors (__init__) and methods
* Encapsulation  - balance and history are private, exposed via properties
* Abstraction    - Account is an abstract base class
* Inheritance    - SavingsAccount and CurrentAccount extend Account
* Polymorphism   - withdraw(), monthly_update() and describe() behave per account type
"""

import json
from abc import ABC, abstractmethod
from datetime import datetime


# ------------------------------------------------------------------ exceptions
class BankError(Exception):
    """Base class for all banking errors."""


class InvalidAmountError(BankError):
    """Raised when an amount is zero, negative or not a number."""


class InsufficientFundsError(BankError):
    """Raised when a withdrawal would break the account's rules."""


class AccountNotFoundError(BankError):
    """Raised when an account number does not exist."""


# ----------------------------------------------------------------- transaction
class Transaction:
    """A single entry in an account's history."""

    def __init__(self, kind, amount, balance_after, note="", timestamp=None):
        self.kind = kind
        self.amount = amount
        self.balance_after = balance_after
        self.note = note
        self.timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self):
        return dict(self.__dict__)

    def __str__(self):
        note = f" ({self.note})" if self.note else ""
        return (f"{self.timestamp} | {self.kind:<12} | {self.amount:>10.2f} "
                f"| Balance: {self.balance_after:>10.2f}{note}")


# --------------------------------------------------------------------- account
class Account(ABC):
    """Abstract base class for every kind of bank account."""

    def __init__(self, account_number, holder_name, opening_balance=0.0):
        if opening_balance < 0:
            raise InvalidAmountError("Opening balance cannot be negative.")
        self._account_number = account_number
        self._holder_name = holder_name
        self._balance = 0.0                 # private state (encapsulation)
        self._history = []
        if opening_balance > 0:
            self.deposit(opening_balance, note="Opening balance")

    # ---- read-only access to private data
    @property
    def account_number(self):
        return self._account_number

    @property
    def holder_name(self):
        return self._holder_name

    @property
    def balance(self):
        return self._balance

    @property
    def history(self):
        return list(self._history)          # copy, so callers cannot modify it

    # ---- shared behaviour
    @staticmethod
    def _validate(amount):
        if not isinstance(amount, (int, float)) or isinstance(amount, bool) or amount <= 0:
            raise InvalidAmountError("Amount must be a positive number.")

    def _record(self, kind, amount, note=""):
        self._history.append(Transaction(kind, amount, self._balance, note))

    def deposit(self, amount, note=""):
        self._validate(amount)
        self._balance += amount
        self._record("DEPOSIT", amount, note)

    # ---- behaviour each subclass must define (abstraction)
    @property
    @abstractmethod
    def account_type(self):
        ...

    @abstractmethod
    def available_to_withdraw(self):
        """Maximum amount that can be withdrawn right now."""

    @abstractmethod
    def monthly_update(self):
        """Month-end processing (interest, fees...)."""

    def withdraw(self, amount, note=""):
        self._validate(amount)
        if amount > self.available_to_withdraw():
            raise InsufficientFundsError(
                f"Cannot withdraw {amount:.2f}. Available: {self.available_to_withdraw():.2f}")
        self._balance -= amount
        self._record("WITHDRAW", amount, note)

    def print_statement(self):
        print(f"\nStatement for {self._holder_name} ({self.account_type} #{self._account_number})")
        print("-" * 78)
        if not self._history:
            print("No transactions yet.")
        for t in self._history:
            print(t)
        print("-" * 78)
        print(f"Current balance: {self._balance:.2f}")

    def to_dict(self):
        return {
            "type": self.account_type,
            "account_number": self._account_number,
            "holder_name": self._holder_name,
            "balance": self._balance,
            "history": [t.to_dict() for t in self._history],
        }

    def __str__(self):
        return (f"[{self.account_type}] #{self._account_number} "
                f"{self._holder_name} - Balance: {self._balance:.2f}")


class SavingsAccount(Account):
    """Earns interest and must keep a minimum balance."""

    def __init__(self, account_number, holder_name, opening_balance=0.0,
                 interest_rate=0.04, min_balance=500.0):
        self.interest_rate = interest_rate
        self.min_balance = min_balance
        super().__init__(account_number, holder_name, opening_balance)

    @property
    def account_type(self):
        return "Savings"

    def available_to_withdraw(self):
        return max(0.0, self._balance - self.min_balance)

    def monthly_update(self):
        interest = round(self._balance * self.interest_rate / 12, 2)
        if interest > 0:
            self._balance += interest
            self._record("INTEREST", interest, "Monthly interest")
        return interest


class CurrentAccount(Account):
    """Allows an overdraft up to a limit and charges a monthly fee when overdrawn."""

    def __init__(self, account_number, holder_name, opening_balance=0.0,
                 overdraft_limit=5000.0, overdraft_fee=50.0):
        self.overdraft_limit = overdraft_limit
        self.overdraft_fee = overdraft_fee
        super().__init__(account_number, holder_name, opening_balance)

    @property
    def account_type(self):
        return "Current"

    def available_to_withdraw(self):
        return self._balance + self.overdraft_limit

    def monthly_update(self):
        if self._balance < 0:
            self._balance -= self.overdraft_fee
            self._record("FEE", self.overdraft_fee, "Overdraft fee")
            return -self.overdraft_fee
        return 0.0


# ------------------------------------------------------------------------ bank
class Bank:
    """Holds all accounts and handles operations that involve more than one."""

    def __init__(self, name="Codomax Bank"):
        self.name = name
        self._accounts = {}
        self._next_number = 1001

    def create_account(self, kind, holder_name, opening_balance=0.0):
        kind = kind.lower()
        number = self._next_number
        if kind == "savings":
            account = SavingsAccount(number, holder_name, opening_balance)
        elif kind == "current":
            account = CurrentAccount(number, holder_name, opening_balance)
        else:
            raise BankError("Account type must be 'savings' or 'current'.")
        self._accounts[number] = account
        self._next_number += 1
        return account

    def get_account(self, number):
        try:
            return self._accounts[number]
        except KeyError:
            raise AccountNotFoundError(f"Account {number} does not exist.") from None

    def transfer(self, from_number, to_number, amount):
        source, target = self.get_account(from_number), self.get_account(to_number)
        if source is target:
            raise BankError("Cannot transfer to the same account.")
        source.withdraw(amount, note=f"Transfer to #{to_number}")
        target.deposit(amount, note=f"Transfer from #{from_number}")

    def run_month_end(self):
        """Polymorphism: each account type applies its own rules."""
        return {n: a.monthly_update() for n, a in self._accounts.items()}

    def all_accounts(self):
        return list(self._accounts.values())

    # ---- persistence
    def save(self, path="bank_data.json"):
        data = {"next_number": self._next_number,
                "accounts": [a.to_dict() for a in self._accounts.values()]}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def load(self, path="bank_data.json"):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            return
        self._next_number = data["next_number"]
        for item in data["accounts"]:
            cls = SavingsAccount if item["type"] == "Savings" else CurrentAccount
            account = cls(item["account_number"], item["holder_name"])
            account._balance = item["balance"]
            account._history = [Transaction(**t) for t in item["history"]]
            self._accounts[account.account_number] = account
