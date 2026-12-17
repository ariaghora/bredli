# instances stored in a dict, looked up by key and updated through it
class Account:
    def __init__(self, owner: str, balance: int) -> None:
        self.owner = owner
        self.balance = balance

    def deposit(self, amount: int) -> None:
        self.balance = self.balance + amount

    def withdraw(self, amount: int) -> bool:
        if amount > self.balance:
            return False
        self.balance = self.balance - amount
        return True


accounts: dict[str, Account] = {"ann": Account("ann", 100), "bob": Account("bob", 50)}
accounts["ann"].deposit(25)
print(accounts["ann"].balance)
print(accounts["bob"].withdraw(80), accounts["bob"].balance)
print(accounts["bob"].withdraw(20), accounts["bob"].balance)
accounts["cy"] = Account("cy", 0)
for name in accounts:
    print(name, accounts[name].owner, accounts[name].balance)
print(len(accounts), "bob" in accounts, "dee" in accounts)
