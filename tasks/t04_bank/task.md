Create a Python module `bank.py` containing:
- an exception class `InsufficientFundsError(Exception)`
- a class `Account` created as `Account(owner: str, balance: float = 0.0)`. Raise `ValueError` if `owner` is empty/blank or `balance` is negative.
- `deposit(amount)` adds money; `amount` must be > 0 else `ValueError`.
- `withdraw(amount)` removes money; `amount` must be > 0 else `ValueError`; raise `InsufficientFundsError` if it exceeds the balance (the balance must stay unchanged).
- `transfer(other: Account, amount)` moves money to another account using the same rules as withdraw/deposit; it must be atomic (if it fails nothing changes). Transferring to the same account raises `ValueError`.
- `balance` is a read-only property.
- `history` is a property returning a NEW list of tuples `(kind, amount)` in order, where kind is "deposit", "withdraw", "transfer_out" or "transfer_in". Failed operations are not recorded. Modifying the returned list must not affect the account.
