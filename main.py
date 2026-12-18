"""Command-line interface for the Python Banking System."""

from bank import Bank, BankError

MENU = """
========== Codomax Bank ==========
1. Create account
2. Deposit
3. Withdraw
4. Transfer
5. Check balance
6. Transaction history
7. List all accounts
8. Run month-end processing
9. Exit
"""


def ask_number(prompt, cast=int):
    while True:
        try:
            return cast(input(prompt))
        except ValueError:
            print("Please enter a valid number.")


def main():
    bank = Bank()
    bank.load()

    while True:
        print(MENU)
        choice = input("Choose an option (1-9): ").strip()
        try:
            if choice == "1":
                kind = input("Account type (savings/current): ").strip()
                name = input("Holder name: ").strip()
                opening = ask_number("Opening balance: ", float)
                account = bank.create_account(kind, name, opening)
                print(f"Account created -> {account}")

            elif choice == "2":
                account = bank.get_account(ask_number("Account number: "))
                account.deposit(ask_number("Amount: ", float))
                print(f"Deposit successful. New balance: {account.balance:.2f}")

            elif choice == "3":
                account = bank.get_account(ask_number("Account number: "))
                account.withdraw(ask_number("Amount: ", float))
                print(f"Withdrawal successful. New balance: {account.balance:.2f}")

            elif choice == "4":
                src = ask_number("From account: ")
                dst = ask_number("To account: ")
                bank.transfer(src, dst, ask_number("Amount: ", float))
                print("Transfer successful.")

            elif choice == "5":
                print(bank.get_account(ask_number("Account number: ")))

            elif choice == "6":
                bank.get_account(ask_number("Account number: ")).print_statement()

            elif choice == "7":
                accounts = bank.all_accounts()
                if not accounts:
                    print("No accounts yet.")
                for account in accounts:
                    print(account)

            elif choice == "8":
                for number, change in bank.run_month_end().items():
                    print(f"Account #{number}: {change:+.2f}")

            elif choice == "9":
                bank.save()
                print("Data saved. Goodbye!")
                break

            else:
                print("Invalid option.")
        except BankError as err:
            print(f"Error: {err}")
        except (KeyboardInterrupt, EOFError):
            bank.save()
            print("\nExiting. Data saved.")
            break


if __name__ == "__main__":
    main()
