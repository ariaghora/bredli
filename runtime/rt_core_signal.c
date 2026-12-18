/* canopy runtime: native core _signal (CPython Modules/signalmodule.c). */
#include "rt_internal.h"
#include <signal.h>
#if defined(__unix__) || defined(__APPLE__)
#include <unistd.h>
#include <sys/time.h>
#endif
#include "rt_core_signal.inc"
