/* canopy runtime: native core select (CPython Modules/selectmodule.c). */
#include "rt_internal.h"
#if defined(__unix__) || defined(__APPLE__)
#include <limits.h>
#include <poll.h>
#include <sys/select.h>
#include <sys/time.h>
#include <time.h>
#include <unistd.h>
#endif
#include "rt_core_select.inc"
