# multi-file: module globals are read and written through the module; from-import copies
import state
from state import x, getx
print(state.x, getx(), x)
state.x = 5
print(state.x, getx(), x)
state.set_bump(7)
print(state.x, state.getx(), x)
from state import x as y
state.x = 9
print(y, state.x, getx())
