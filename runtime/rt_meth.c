/* canopy runtime: builtin type methods and dunder dispatch. */
#include "rt_internal.h"
#define rt_enter() rt_nest_enter()
#define rt_leave() rt_nest_leave()
#include "rt_dunder.inc"
#include "rt_meth.inc"
#undef rt_enter
#undef rt_leave
