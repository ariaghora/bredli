print("mod init", __name__)
def name_of() -> str:
    return __name__
def run_main_check() -> None:
    if __name__ == "__main__":
        print("mod wrong branch")
    else:
        print("mod else branch", __name__)
