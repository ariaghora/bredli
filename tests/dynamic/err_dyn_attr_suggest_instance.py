# AttributeError of an instance: python3 adds "Did you mean '.balance' instead of '.balanse'?" to the traceback line
class Account:
    def __init__(self) -> None:
        self.balance = 10
        self.owner = "ann"


acct = Account()
print(getattr(acct, "bal" + "ance"))
print(getattr(acct, "bal" + "anse", "no suggestion in str(e)"))
try:
    getattr(acct, "own" + "re")
except AttributeError as e:
    print(e)
print(getattr(acct, "bal" + "anse"))
print("unreachable")
