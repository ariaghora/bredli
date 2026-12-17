# was tests/reject/bm_user_method_title_call.py: a class of the program defines title, and a value of unknown type may be a str.
class Book:
    def title(self) -> str:
        return 'x'


items = [Book(), 'a b', 'hello wORLD', 'ǆx']
for it in items:
    print(it.title())
