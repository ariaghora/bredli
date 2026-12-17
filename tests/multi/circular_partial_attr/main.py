import ca

print(ca.A_VALUE, ca.cb.B_VALUE, hasattr(ca, "A_VALUE"))
print(ca.cb.f(), getattr(ca, "A_VALUE", "default"))
