import automod
from automod import DYNAMIC_THING, PUBLIC_VAL
from lazypkg import Widget

print("automod:", PUBLIC_VAL, DYNAMIC_THING, hasattr(automod, "newmod"))
w = Widget(label="btn", count=7)
print("lazy_widget:", w.summary())
