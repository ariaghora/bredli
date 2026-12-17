class Account:
    def __init__(self, balance):
        self.balance = balance


def deposit(self, amount):
    self.balance = self.balance + amount
    return self.balance


def report(self):
    return 'balance=' + str(self.balance)


Account.deposit = deposit
Account.report = report
a = Account(10)
print(a.deposit(5), a.report())
b = Account(0.5)
print(b.deposit(1), b.report())
