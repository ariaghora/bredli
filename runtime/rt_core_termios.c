/* canopy runtime: native core termios (CPython Modules/termios.c). */
#include "rt_internal.h"
#if defined(__unix__) || defined(__APPLE__)
#include <limits.h>
#include <sys/ioctl.h>
#include <termios.h>
#include <unistd.h>
#endif
#include "rt_core_termios.inc"
