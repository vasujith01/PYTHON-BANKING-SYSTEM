# Python Banking System

An object-oriented banking application in Python, built for **Module 03 - Object-Oriented Python** of the Codomax Digital Solutions internship.

It supports account creation, deposits, withdrawals, transfers, transaction history, month-end processing and JSON persistence.

## OOP Concepts Applied

| Concept | Implementation |
|---------|----------------|
| **Classes & objects** | `Account`, `SavingsAccount`, `CurrentAccount`, `Transaction`, `Bank` |
| **Constructors** | `__init__` in every class; subclasses call `super().__init__()` |
| **Methods** | `deposit()`, `withdraw()`, `transfer()`, `print_statement()`, `monthly_update()` |
| **Encapsulation** | `_balance` and `_history` are private; read through `@property`, and `history` returns a copy |
| **Abstraction** | `Account` is an abstract base class (`ABC`) with abstract `account_type`, `available_to_withdraw()` and `monthly_update()` |
| **Inheritance** | `SavingsAccount` and `CurrentAccount` extend `Account` and reuse its deposit/history logic |
| **Polymorphism** | `withdraw()` follows each account's own rule, and `Bank.run_month_end()` calls `monthly_update()` on every account without knowing its type |
| **Clean code** | Small single-purpose methods, custom exceptions, docstrings, unit tests |

## Class Diagram

```mermaid
classDiagram
    class Account {
        <<abstract>>
        -account_number
        -holder_name
        -balance
        -history
        +deposit(amount)
        +withdraw(amount)
        +print_statement()
        +account_type*
        +available_to_withdraw()*
        +monthly_update()*
    }
    class SavingsAccount {
        +interest_rate
        +min_balance
        +available_to_withdraw()
        +monthly_update()
    }
    class CurrentAccount {
        +overdraft_limit
        +overdraft_fee
        +available_to_withdraw()
        +monthly_update()
    }
    class Transaction {
        +kind
        +amount
        +balance_after
        +note
        +timestamp
    }
    class Bank {
        -accounts
        +create_account()
        +get_account()
        +transfer()
        +run_month_end()
        +save()
        +load()
    }
    class BankError
    class InvalidAmountError
    class InsufficientFundsError
    class AccountNotFoundError

    Account <|-- SavingsAccount
    Account <|-- CurrentAccount
    Account "1" *-- "many" Transaction : records
    Bank "1" o-- "many" Account : manages
    BankError <|-- InvalidAmountError
    BankError <|-- InsufficientFundsError
    BankError <|-- AccountNotFoundError
```

## Design Notes

- **Why an abstract `Account`?** Every account deposits money the same way, but the rules for withdrawing and month-end differ. The base class holds what is shared and forces subclasses to define what differs.
- **Why private balance?** Money can only change through `deposit()` and `withdraw()`, so every change is validated and recorded in the history.
- **Why custom exceptions?** `InvalidAmountError`, `InsufficientFundsError` and `AccountNotFoundError` all inherit from `BankError`, so the CLI can catch them in one place and show friendly messages.
- **Account rules**
  - Savings: 4% yearly interest paid monthly, minimum balance 500.
  - Current: overdraft up to 5000, fee of 50 charged at month-end while overdrawn.

## Project Structure

```
python-banking-system/
├── bank.py          # all classes and exceptions
├── main.py          # command-line menu
├── test_bank.py     # unit tests
├── README.md
└── .gitignore
```

## How to Run

```bash
git clone https://github.com/<your-username>/python-banking-system.git
cd python-banking-system
python main.py
```

Run the tests:

```bash
python -m unittest -v
```

Requires Python 3.8+ and uses only the standard library.

## Example Session

```
1. Create account   -> Account created -> [Savings] #1001 Asha - Balance: 2000.00
2. Deposit 500      -> Deposit successful. New balance: 2500.00
3. Withdraw 300     -> Withdrawal successful. New balance: 2200.00
6. History

Statement for Asha (Savings #1001)
------------------------------------------------------------------------------
2026-12-28 10:00:00 | DEPOSIT      |    2000.00 | Balance:    2000.00 (Opening balance)
2026-12-28 10:00:05 | DEPOSIT      |     500.00 | Balance:    2500.00
2026-12-28 10:00:12 | WITHDRAW     |     300.00 | Balance:    2200.00
```

## Author

Alukaraju Vasujith - B.Tech (Information Technology)
Codomax Digital Solutions Internship
