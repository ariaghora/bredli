# a small program: accounts, a bank holding them in a list, transfers
class Account:
    def __init__(self, owner: str, balance: int) -> None:
        self.owner = owner
        self.balance = balance
        self.history = [balance]

    def change(self, delta: int) -> bool:
        if self.balance + delta < 0:
            return False
        self.balance = self.balance + delta
        self.history.append(self.balance)
        return True


class Bank:
    def __init__(self) -> None:
        self.accounts = [Account("root", 0)]

    def open(self, owner: str, balance: int) -> Account:
        acct = Account(owner, balance)
        self.accounts.append(acct)
        return acct

    def transfer(self, src: Account, dst: Account, amount: int) -> bool:
        if not src.change(-amount):
            return False
        dst.change(amount)
        return True

    def total(self) -> int:
        t = 0
        for a in self.accounts:
            t += a.balance
        return t


bank = Bank()
ann = bank.open("ann", 100)
bob = bank.open("bob", 20)
print(bank.transfer(ann, bob, 30), ann.balance, bob.balance)
print(bank.transfer(bob, ann, 500), ann.balance, bob.balance)
print(bank.total(), len(bank.accounts))
print(ann.history, bob.history)
