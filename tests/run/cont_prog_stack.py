# a stack as a list: balanced brackets and a postfix evaluator over a list of tokens
def balanced(s: str) -> bool:
    stack: list[str] = []
    pairs: dict[str, str] = {")": "(", "]": "[", "}": "{"}
    for ch in s:
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs:
            if not stack:
                return False
            if stack[-1] != pairs[ch]:
                return False
            del stack[-1]
    return not stack


def postfix(tokens: list[str]) -> int:
    st: list[int] = []
    for tok in tokens:
        if tok == "+" or tok == "-" or tok == "*":
            b = st[-1]
            a = st[-2]
            del st[-1]
            del st[-1]
            if tok == "+":
                st.append(a + b)
            elif tok == "-":
                st.append(a - b)
            else:
                st.append(a * b)
        else:
            st.append(ord(tok) - ord("0"))
    return st[0]


for t in ["()", "([]{})", "(]", "((", ")(", "", "a(b[c]{d})e"]:
    print(repr(t), balanced(t))
print(postfix(["2", "3", "+", "4", "*"]), postfix(["9", "2", "3", "*", "-"]))
