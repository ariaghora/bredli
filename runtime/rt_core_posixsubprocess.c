/* canopy runtime: native core _posixsubprocess (CPython Modules/_posixsubprocess.c). */
#include "rt_internal.h"
#if defined(__unix__) || defined(__APPLE__)
#include <dirent.h>
#include <fcntl.h>
#include <limits.h>
#include <signal.h>
#include <sys/stat.h>
#include <unistd.h>
#endif
#include "rt_core_posixsubprocess.inc"
