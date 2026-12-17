/* canopy runtime: set and frozenset. */
#include "rt_internal.h"
#define rt_enter() rt_nest_enter()
#define rt_leave() rt_nest_leave()
#include "rt_set.inc"
#undef rt_enter
#undef rt_leave
