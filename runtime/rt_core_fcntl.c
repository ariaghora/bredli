/* canopy runtime: native core fcntl (CPython Modules/fcntlmodule.c). */
#include "rt_internal.h"
#if defined(__unix__) || defined(__APPLE__)
#include <fcntl.h>
#include <limits.h>
#include <sys/file.h>
#include <sys/ioctl.h>
#include <unistd.h>
#endif
#include "rt_core_fcntl.inc"
