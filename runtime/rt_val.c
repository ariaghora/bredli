/* canopy runtime: dynamic tagged-value operations (rt_val_*). */
#include "rt_internal.h"
#define rt_enter() rt_nest_enter()
#define rt_leave() rt_nest_leave()
#include "rt_val.inc"
#undef rt_enter
#undef rt_leave
