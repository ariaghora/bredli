# multi-file: __name__ is __main__ only in the main file
import mod
print(__name__, mod.__name__, mod.name_of())
if __name__ == "__main__":
    print("main branch")
mod.run_main_check()
