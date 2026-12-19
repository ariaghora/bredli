/* Native cores `errno` and `posix` (C in CPython: Modules/errnomodule.c, Modules/posixmodule.c). Included by rt.c after rt_core_sys.inc.
 * errno: every name of python3 3.15.3 on macOS (arm64), values as that interpreter prints them, plus errorcode (value -> the first name).
 * posix: _exit, _have_functions, urandom, register_at_fork (the callbacks are only checked and kept: canopy has no fork), strerror,
 * environ, _create_environ, putenv, unsetenv (CPython 3.15 on macOS has posix.environ as a bytes->bytes snapshot, and _create_environ() reads
 * the C environment again), cpu_count (sysconf(_SC_NPROCESSORS_ONLN), as CPython's posixmodule.c does), and the posixpath hooks
 * _path_normpath / _path_splitroot_ex (CPython's os.path.normpath / splitroot in C).
 * Not in posix (docs/GAPS.md): getcwd, getpid, stat, listdir, fspath, ... */

#include <limits.h>
#if defined(__APPLE__)
#include <crt_externs.h>
#endif
#if defined(__unix__) || defined(__APPLE__)
#include <unistd.h>
#endif

static const struct { const char *name; int value; } errno_table[] = {
    {"EPERM", 1}, {"ENOENT", 2}, {"ESRCH", 3}, {"EINTR", 4}, {"EIO", 5}, {"ENXIO", 6}, {"E2BIG", 7}, {"ENOEXEC", 8}, {"EBADF", 9}, {"ECHILD", 10},
    {"EDEADLK", 11}, {"ENOMEM", 12}, {"EACCES", 13}, {"EFAULT", 14}, {"ENOTBLK", 15}, {"EBUSY", 16}, {"EEXIST", 17}, {"EXDEV", 18}, {"ENODEV", 19},
    {"ENOTDIR", 20}, {"EISDIR", 21}, {"EINVAL", 22}, {"ENFILE", 23}, {"EMFILE", 24}, {"ENOTTY", 25}, {"ETXTBSY", 26}, {"EFBIG", 27},
    {"ENOSPC", 28}, {"ESPIPE", 29}, {"EROFS", 30}, {"EMLINK", 31}, {"EPIPE", 32}, {"EDOM", 33}, {"ERANGE", 34}, {"EAGAIN", 35},
    {"EWOULDBLOCK", 35}, {"EINPROGRESS", 36}, {"EALREADY", 37}, {"ENOTSOCK", 38}, {"EDESTADDRREQ", 39}, {"EMSGSIZE", 40}, {"EPROTOTYPE", 41},
    {"ENOPROTOOPT", 42}, {"EPROTONOSUPPORT", 43}, {"ESOCKTNOSUPPORT", 44}, {"ENOTSUP", 45}, {"EPFNOSUPPORT", 46}, {"EAFNOSUPPORT", 47},
    {"EADDRINUSE", 48}, {"EADDRNOTAVAIL", 49}, {"ENETDOWN", 50}, {"ENETUNREACH", 51}, {"ENETRESET", 52}, {"ECONNABORTED", 53},
    {"ECONNRESET", 54}, {"ENOBUFS", 55}, {"EISCONN", 56}, {"ENOTCONN", 57}, {"ESHUTDOWN", 58}, {"ETOOMANYREFS", 59}, {"ETIMEDOUT", 60},
    {"ECONNREFUSED", 61}, {"ELOOP", 62}, {"ENAMETOOLONG", 63}, {"EHOSTDOWN", 64}, {"EHOSTUNREACH", 65}, {"ENOTEMPTY", 66}, {"EPROCLIM", 67},
    {"EUSERS", 68}, {"EDQUOT", 69}, {"ESTALE", 70}, {"EREMOTE", 71}, {"EBADRPC", 72}, {"ERPCMISMATCH", 73}, {"EPROGUNAVAIL", 74},
    {"EPROGMISMATCH", 75}, {"EPROCUNAVAIL", 76}, {"ENOLCK", 77}, {"ENOSYS", 78}, {"EFTYPE", 79}, {"EAUTH", 80}, {"ENEEDAUTH", 81},
    {"EPWROFF", 82}, {"EDEVERR", 83}, {"EOVERFLOW", 84}, {"EBADEXEC", 85}, {"EBADARCH", 86}, {"ESHLIBVERS", 87}, {"EBADMACHO", 88},
    {"ECANCELED", 89}, {"EIDRM", 90}, {"ENOMSG", 91}, {"EILSEQ", 92}, {"ENOATTR", 93}, {"EBADMSG", 94}, {"EMULTIHOP", 95}, {"ENODATA", 96},
    {"ENOLINK", 97}, {"ENOSR", 98}, {"ENOSTR", 99}, {"EPROTO", 100}, {"ETIME", 101}, {"EOPNOTSUPP", 102}, {"ENOPOLICY", 103},
    {"ENOTRECOVERABLE", 104}, {"EOWNERDEAD", 105}, {"EQFULL", 106}, {"ENOTCAPABLE", 107},
};

static void nm_build_errno(rt_obj *m)
{
    rt_dict *codes = rt_dict_new();
    size_t n = sizeof errno_table / sizeof errno_table[0];
    for (size_t i = 0; i < n; i++) {
        nm_set(m, errno_table[i].name, rt_val_int(errno_table[i].value));
        bool seen = false;
        for (size_t j = 0; j < i; j++) if (errno_table[j].value == errno_table[i].value) seen = true;
        if (!seen) rt_dict_set(codes, rt_val_int(errno_table[i].value), sys_cstr(errno_table[i].name));
    }
    nm_set(m, "errorcode", rt_val_dict(codes));
}

static rt_val posix_exit(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "_exit() takes exactly one argument (%lld given)", (long long)n);
    if (!rt_val_is_int(a[0]) && !rt_val_is_bool(a[0])) {
        rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(a[0]));
    }
    _Exit((int)rt_val_i48(a[0]));
}

static rt_val posix_urandom(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "urandom() takes exactly 1 argument (%lld given)", (long long)n);
    if (!rt_val_is_int(a[0]) && !rt_val_is_bool(a[0])) {
        rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(a[0]));
    }
    if (rt_val_i48(a[0]) < 0) rt_fail("ValueError", "size cannot be negative");
    size_t len = (size_t)rt_val_i48(a[0]);
    unsigned char *buf = rt_alloc(len ? len : 1);
    FILE *f = fopen("/dev/urandom", "rb");
    if (!f || (len && fread(buf, 1, len, f) != len)) {
        if (f) fclose(f);
        rt_fail("OSError", "urandom failed");
    }
    fclose(f);
    return rt_bytes_from(buf, (int64_t)len);
}

static rt_val posix_strerror(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "strerror() takes exactly 1 argument (%lld given)", (long long)n);
    if (!rt_val_is_int(a[0]) && !rt_val_is_bool(a[0])) {
        rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(a[0]));
    }
    if (rt_val_i48(a[0]) < INT_MIN || rt_val_i48(a[0]) > INT_MAX) rt_fail("OverflowError", "Python int too large to convert to C int");
    return sys_cstr(strerror((int)rt_val_i48(a[0])));
}

static bool posix_callable(rt_val v) { return rt_val_is_func(v) || rt_val_is_bound(v) || rt_val_is_class(v) || rt_val_is_obj(v); }

static char **posix_environ_raw(void)
{
#if defined(__APPLE__)
    return *_NSGetEnviron();
#elif defined(__unix__)
    extern char **environ;
    return environ;
#else
    return NULL;
#endif
}

static rt_dict *posix_environ_dict(void)
{
    rt_dict *d = rt_dict_new();
    char **e = posix_environ_raw();
    if (e) {
        for (; *e; e++) {
            const char *s = *e, *eq = strchr(s, '=');
            if (!eq) continue;
            rt_val k = rt_bytes_from(s, (int64_t)(eq - s));
            rt_val v = rt_bytes_from(eq + 1, (int64_t)strlen(eq + 1));
            rt_dict_set(d, k, v);
        }
    }
    return d;
}

static rt_str posix_fsbytes(rt_str s)   /* UTF-8 with surrogateescape, NUL terminated */
{
    char *out = rt_alloc((size_t)s.len + 1);
    int64_t k = 0;
    for (int64_t i = 0; i < s.len; ) {
        int step = 1;
        uint32_t cp = u8_decode((const unsigned char *)s.p + i, &step);
        if (cp >= 0xDC80 && cp <= 0xDCFF) out[k++] = (char)(cp - 0xDC00);
        else { memcpy(out + k, s.p + i, (size_t)step); k += step; }
        i += step;
    }
    out[k] = 0;
    return (rt_str){ out, k };
}

static rt_str posix_arg_fsbytes(rt_val v, const char *what)
{
    if (rt_val_is_bytes(v)) return (rt_str){ (const char *)rt_val_bytes_ptr(v)->p, rt_val_bytes_ptr(v)->len };
    if (rt_val_is_str(v)) return posix_fsbytes(*rt_val_str_ptr(v));
    rt_fail_fmt("TypeError", "%s, not %s", what, tag_name(v));
}

static void posix_check_nul(rt_str s)
{
    if (memchr(s.p, 0, (size_t)s.len)) rt_fail("ValueError", "embedded null byte");
}

static rt_val posix_putenv(rt_val *a, int64_t n)
{
    if (n != 2) rt_fail_fmt("TypeError", "putenv expected 2 arguments, got %lld", (long long)n);
    rt_str k = posix_arg_fsbytes(a[0], "expected str, bytes or os.PathLike object");
    rt_str v = posix_arg_fsbytes(a[1], "expected str, bytes or os.PathLike object");
    posix_check_nul(k);
    posix_check_nul(v);
    if (memchr(k.p, '=', (size_t)k.len)) rt_fail("ValueError", "illegal environment variable name");
    if (setenv(k.p, v.p, 1) != 0) {
        int e = errno;
        rt_fail_fmt("OSError", "[Errno %d] %s", e, strerror(e));
    }
    return rt_val_none();
}

static rt_val posix_unsetenv(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "posix.unsetenv() takes exactly one argument (%lld given)", (long long)n);
    rt_str k = posix_arg_fsbytes(a[0], "expected str, bytes or os.PathLike object");
    posix_check_nul(k);
    if (unsetenv(k.p) != 0) {
        int e = errno;
        rt_fail_fmt("OSError", "[Errno %d] %s", e, strerror(e));
    }
    return rt_val_none();
}

static rt_val posix_create_environ(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "posix._create_environ() takes no arguments (%lld given)", (long long)n);
    return rt_val_dict(posix_environ_dict());
}

static rt_val posix_cpu_count(rt_val *a, int64_t n)
{
    (void)a;
    if (n != 0) rt_fail_fmt("TypeError", "posix.cpu_count() takes no arguments (%lld given)", (long long)n);
#if defined(__unix__) || defined(__APPLE__)
    long ncpu = sysconf(_SC_NPROCESSORS_ONLN);
    if (ncpu >= 1) return rt_val_int((rt_int)ncpu);
#endif
    return rt_val_none();
}

static const struct { const char *name; int value; } posix_sysconf_table[] = {
#ifdef _SC_2_CHAR_TERM
    {"SC_2_CHAR_TERM", _SC_2_CHAR_TERM},
#endif
#ifdef _SC_2_C_BIND
    {"SC_2_C_BIND", _SC_2_C_BIND},
#endif
#ifdef _SC_2_C_DEV
    {"SC_2_C_DEV", _SC_2_C_DEV},
#endif
#ifdef _SC_2_FORT_DEV
    {"SC_2_FORT_DEV", _SC_2_FORT_DEV},
#endif
#ifdef _SC_2_FORT_RUN
    {"SC_2_FORT_RUN", _SC_2_FORT_RUN},
#endif
#ifdef _SC_2_LOCALEDEF
    {"SC_2_LOCALEDEF", _SC_2_LOCALEDEF},
#endif
#ifdef _SC_2_SW_DEV
    {"SC_2_SW_DEV", _SC_2_SW_DEV},
#endif
#ifdef _SC_2_UPE
    {"SC_2_UPE", _SC_2_UPE},
#endif
#ifdef _SC_2_VERSION
    {"SC_2_VERSION", _SC_2_VERSION},
#endif
#ifdef _SC_AIO_LISTIO_MAX
    {"SC_AIO_LISTIO_MAX", _SC_AIO_LISTIO_MAX},
#endif
#ifdef _SC_AIO_MAX
    {"SC_AIO_MAX", _SC_AIO_MAX},
#endif
#ifdef _SC_AIO_PRIO_DELTA_MAX
    {"SC_AIO_PRIO_DELTA_MAX", _SC_AIO_PRIO_DELTA_MAX},
#endif
#ifdef _SC_ARG_MAX
    {"SC_ARG_MAX", _SC_ARG_MAX},
#endif
#ifdef _SC_ASYNCHRONOUS_IO
    {"SC_ASYNCHRONOUS_IO", _SC_ASYNCHRONOUS_IO},
#endif
#ifdef _SC_ATEXIT_MAX
    {"SC_ATEXIT_MAX", _SC_ATEXIT_MAX},
#endif
#ifdef _SC_AVPHYS_PAGES
    {"SC_AVPHYS_PAGES", _SC_AVPHYS_PAGES},
#endif
#ifdef _SC_BC_BASE_MAX
    {"SC_BC_BASE_MAX", _SC_BC_BASE_MAX},
#endif
#ifdef _SC_BC_DIM_MAX
    {"SC_BC_DIM_MAX", _SC_BC_DIM_MAX},
#endif
#ifdef _SC_BC_SCALE_MAX
    {"SC_BC_SCALE_MAX", _SC_BC_SCALE_MAX},
#endif
#ifdef _SC_BC_STRING_MAX
    {"SC_BC_STRING_MAX", _SC_BC_STRING_MAX},
#endif
#ifdef _SC_CHILD_MAX
    {"SC_CHILD_MAX", _SC_CHILD_MAX},
#endif
#ifdef _SC_CLK_TCK
    {"SC_CLK_TCK", _SC_CLK_TCK},
#endif
#ifdef _SC_COLL_WEIGHTS_MAX
    {"SC_COLL_WEIGHTS_MAX", _SC_COLL_WEIGHTS_MAX},
#endif
#ifdef _SC_DELAYTIMER_MAX
    {"SC_DELAYTIMER_MAX", _SC_DELAYTIMER_MAX},
#endif
#ifdef _SC_EXPR_NEST_MAX
    {"SC_EXPR_NEST_MAX", _SC_EXPR_NEST_MAX},
#endif
#ifdef _SC_FSYNC
    {"SC_FSYNC", _SC_FSYNC},
#endif
#ifdef _SC_GETGR_R_SIZE_MAX
    {"SC_GETGR_R_SIZE_MAX", _SC_GETGR_R_SIZE_MAX},
#endif
#ifdef _SC_GETPW_R_SIZE_MAX
    {"SC_GETPW_R_SIZE_MAX", _SC_GETPW_R_SIZE_MAX},
#endif
#ifdef _SC_HOST_NAME_MAX
    {"SC_HOST_NAME_MAX", _SC_HOST_NAME_MAX},
#endif
#ifdef _SC_IOV_MAX
    {"SC_IOV_MAX", _SC_IOV_MAX},
#endif
#ifdef _SC_JOB_CONTROL
    {"SC_JOB_CONTROL", _SC_JOB_CONTROL},
#endif
#ifdef _SC_LINE_MAX
    {"SC_LINE_MAX", _SC_LINE_MAX},
#endif
#ifdef _SC_LOGIN_NAME_MAX
    {"SC_LOGIN_NAME_MAX", _SC_LOGIN_NAME_MAX},
#endif
#ifdef _SC_MAPPED_FILES
    {"SC_MAPPED_FILES", _SC_MAPPED_FILES},
#endif
#ifdef _SC_MEMLOCK
    {"SC_MEMLOCK", _SC_MEMLOCK},
#endif
#ifdef _SC_MEMLOCK_RANGE
    {"SC_MEMLOCK_RANGE", _SC_MEMLOCK_RANGE},
#endif
#ifdef _SC_MEMORY_PROTECTION
    {"SC_MEMORY_PROTECTION", _SC_MEMORY_PROTECTION},
#endif
#ifdef _SC_MESSAGE_PASSING
    {"SC_MESSAGE_PASSING", _SC_MESSAGE_PASSING},
#endif
#ifdef _SC_MQ_OPEN_MAX
    {"SC_MQ_OPEN_MAX", _SC_MQ_OPEN_MAX},
#endif
#ifdef _SC_MQ_PRIO_MAX
    {"SC_MQ_PRIO_MAX", _SC_MQ_PRIO_MAX},
#endif
#ifdef _SC_NGROUPS_MAX
    {"SC_NGROUPS_MAX", _SC_NGROUPS_MAX},
#endif
#ifdef _SC_NPROCESSORS_CONF
    {"SC_NPROCESSORS_CONF", _SC_NPROCESSORS_CONF},
#endif
#ifdef _SC_NPROCESSORS_ONLN
    {"SC_NPROCESSORS_ONLN", _SC_NPROCESSORS_ONLN},
#endif
#ifdef _SC_OPEN_MAX
    {"SC_OPEN_MAX", _SC_OPEN_MAX},
#endif
#ifdef _SC_PAGESIZE
    {"SC_PAGESIZE", _SC_PAGESIZE},
#endif
#ifdef _SC_PAGE_SIZE
    {"SC_PAGE_SIZE", _SC_PAGE_SIZE},
#endif
#ifdef _SC_PASS_MAX
    {"SC_PASS_MAX", _SC_PASS_MAX},
#endif
#ifdef _SC_PHYS_PAGES
    {"SC_PHYS_PAGES", _SC_PHYS_PAGES},
#endif
#ifdef _SC_PRIORITIZED_IO
    {"SC_PRIORITIZED_IO", _SC_PRIORITIZED_IO},
#endif
#ifdef _SC_PRIORITY_SCHEDULING
    {"SC_PRIORITY_SCHEDULING", _SC_PRIORITY_SCHEDULING},
#endif
#ifdef _SC_REALTIME_SIGNALS
    {"SC_REALTIME_SIGNALS", _SC_REALTIME_SIGNALS},
#endif
#ifdef _SC_RE_DUP_MAX
    {"SC_RE_DUP_MAX", _SC_RE_DUP_MAX},
#endif
#ifdef _SC_RTSIG_MAX
    {"SC_RTSIG_MAX", _SC_RTSIG_MAX},
#endif
#ifdef _SC_SAVED_IDS
    {"SC_SAVED_IDS", _SC_SAVED_IDS},
#endif
#ifdef _SC_SEMAPHORES
    {"SC_SEMAPHORES", _SC_SEMAPHORES},
#endif
#ifdef _SC_SEM_NSEMS_MAX
    {"SC_SEM_NSEMS_MAX", _SC_SEM_NSEMS_MAX},
#endif
#ifdef _SC_SEM_VALUE_MAX
    {"SC_SEM_VALUE_MAX", _SC_SEM_VALUE_MAX},
#endif
#ifdef _SC_SHARED_MEMORY_OBJECTS
    {"SC_SHARED_MEMORY_OBJECTS", _SC_SHARED_MEMORY_OBJECTS},
#endif
#ifdef _SC_SIGQUEUE_MAX
    {"SC_SIGQUEUE_MAX", _SC_SIGQUEUE_MAX},
#endif
#ifdef _SC_STREAM_MAX
    {"SC_STREAM_MAX", _SC_STREAM_MAX},
#endif
#ifdef _SC_SYMLOOP_MAX
    {"SC_SYMLOOP_MAX", _SC_SYMLOOP_MAX},
#endif
#ifdef _SC_SYNCHRONIZED_IO
    {"SC_SYNCHRONIZED_IO", _SC_SYNCHRONIZED_IO},
#endif
#ifdef _SC_THREADS
    {"SC_THREADS", _SC_THREADS},
#endif
#ifdef _SC_THREAD_ATTR_STACKADDR
    {"SC_THREAD_ATTR_STACKADDR", _SC_THREAD_ATTR_STACKADDR},
#endif
#ifdef _SC_THREAD_ATTR_STACKSIZE
    {"SC_THREAD_ATTR_STACKSIZE", _SC_THREAD_ATTR_STACKSIZE},
#endif
#ifdef _SC_THREAD_DESTRUCTOR_ITERATIONS
    {"SC_THREAD_DESTRUCTOR_ITERATIONS", _SC_THREAD_DESTRUCTOR_ITERATIONS},
#endif
#ifdef _SC_THREAD_KEYS_MAX
    {"SC_THREAD_KEYS_MAX", _SC_THREAD_KEYS_MAX},
#endif
#ifdef _SC_THREAD_PRIORITY_SCHEDULING
    {"SC_THREAD_PRIORITY_SCHEDULING", _SC_THREAD_PRIORITY_SCHEDULING},
#endif
#ifdef _SC_THREAD_PRIO_INHERIT
    {"SC_THREAD_PRIO_INHERIT", _SC_THREAD_PRIO_INHERIT},
#endif
#ifdef _SC_THREAD_PRIO_PROTECT
    {"SC_THREAD_PRIO_PROTECT", _SC_THREAD_PRIO_PROTECT},
#endif
#ifdef _SC_THREAD_PROCESS_SHARED
    {"SC_THREAD_PROCESS_SHARED", _SC_THREAD_PROCESS_SHARED},
#endif
#ifdef _SC_THREAD_SAFE_FUNCTIONS
    {"SC_THREAD_SAFE_FUNCTIONS", _SC_THREAD_SAFE_FUNCTIONS},
#endif
#ifdef _SC_THREAD_STACK_MIN
    {"SC_THREAD_STACK_MIN", _SC_THREAD_STACK_MIN},
#endif
#ifdef _SC_THREAD_THREADS_MAX
    {"SC_THREAD_THREADS_MAX", _SC_THREAD_THREADS_MAX},
#endif
#ifdef _SC_TIMERS
    {"SC_TIMERS", _SC_TIMERS},
#endif
#ifdef _SC_TIMER_MAX
    {"SC_TIMER_MAX", _SC_TIMER_MAX},
#endif
#ifdef _SC_TTY_NAME_MAX
    {"SC_TTY_NAME_MAX", _SC_TTY_NAME_MAX},
#endif
#ifdef _SC_TZNAME_MAX
    {"SC_TZNAME_MAX", _SC_TZNAME_MAX},
#endif
#ifdef _SC_VERSION
    {"SC_VERSION", _SC_VERSION},
#endif
#ifdef _SC_XBS5_ILP32_OFF32
    {"SC_XBS5_ILP32_OFF32", _SC_XBS5_ILP32_OFF32},
#endif
#ifdef _SC_XBS5_ILP32_OFFBIG
    {"SC_XBS5_ILP32_OFFBIG", _SC_XBS5_ILP32_OFFBIG},
#endif
#ifdef _SC_XBS5_LP64_OFF64
    {"SC_XBS5_LP64_OFF64", _SC_XBS5_LP64_OFF64},
#endif
#ifdef _SC_XBS5_LPBIG_OFFBIG
    {"SC_XBS5_LPBIG_OFFBIG", _SC_XBS5_LPBIG_OFFBIG},
#endif
#ifdef _SC_XOPEN_CRYPT
    {"SC_XOPEN_CRYPT", _SC_XOPEN_CRYPT},
#endif
#ifdef _SC_XOPEN_ENH_I18N
    {"SC_XOPEN_ENH_I18N", _SC_XOPEN_ENH_I18N},
#endif
#ifdef _SC_XOPEN_LEGACY
    {"SC_XOPEN_LEGACY", _SC_XOPEN_LEGACY},
#endif
#ifdef _SC_XOPEN_REALTIME
    {"SC_XOPEN_REALTIME", _SC_XOPEN_REALTIME},
#endif
#ifdef _SC_XOPEN_REALTIME_THREADS
    {"SC_XOPEN_REALTIME_THREADS", _SC_XOPEN_REALTIME_THREADS},
#endif
#ifdef _SC_XOPEN_SHM
    {"SC_XOPEN_SHM", _SC_XOPEN_SHM},
#endif
#ifdef _SC_XOPEN_UNIX
    {"SC_XOPEN_UNIX", _SC_XOPEN_UNIX},
#endif
#ifdef _SC_XOPEN_VERSION
    {"SC_XOPEN_VERSION", _SC_XOPEN_VERSION},
#endif
#ifdef _SC_XOPEN_XCU_VERSION
    {"SC_XOPEN_XCU_VERSION", _SC_XOPEN_XCU_VERSION},
#endif
    {NULL, 0}
};

static rt_val posix_sysconf(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "sysconf() takes exactly one argument (%lld given)", (long long)n);
    int name = 0;
    if (rt_val_is_str(a[0])) {
        bool found = false;
        for (size_t i = 0; posix_sysconf_table[i].name != NULL; i++) {
            if ((size_t)rt_val_str_ptr(a[0])->len == strlen(posix_sysconf_table[i].name) &&
                memcmp(rt_val_str_ptr(a[0])->p, posix_sysconf_table[i].name, (size_t)rt_val_str_ptr(a[0])->len) == 0) {
                name = posix_sysconf_table[i].value;
                found = true;
                break;
            }
        }
        if (!found) rt_fail("ValueError", "unrecognized configuration name");
    } else if (rt_val_is_int(a[0]) || rt_val_is_bool(a[0])) {
        int64_t v = rt_val_is_bool(a[0]) ? (rt_val_bval(a[0]) ? 1 : 0) : rt_val_i48(a[0]);
        if (v < INT_MIN || v > INT_MAX) rt_fail("OverflowError", "Python int too large to convert to C int");
        name = (int)v;
    } else {
        rt_fail("TypeError", "configuration names must be strings or integers");
    }
#if defined(__unix__) || defined(__APPLE__)
    errno = 0;
    long res = sysconf(name);
    if (res == -1 && errno != 0) pfs_error(errno, rt_val_none(), rt_val_none());
    return rt_val_int((rt_int)res);
#else
    (void)name;
    return rt_val_int(-1);
#endif
}

static bool posix_path_arg(rt_val v, const char **p, int64_t *n, int *is_bytes)
{
    if (rt_val_is_str(v)) { *p = rt_val_str_ptr(v)->p; *n = rt_val_str_ptr(v)->len; *is_bytes = 0; return true; }
    if (rt_val_is_bytes(v)) { *p = (const char *)rt_val_bytes_ptr(v)->p; *n = rt_val_bytes_ptr(v)->len; *is_bytes = 1; return true; }
    return false;
}

static void posix_path_type_fail(const char *fn, rt_val v)
{
    rt_fail_fmt("TypeError", "%s: path should be string, bytes or os.PathLike, not %s", fn, tag_name(v));
}

static rt_val posix_path_val(const char *p, int64_t n, int is_bytes)
{
    if (is_bytes) return rt_bytes_from(p, n);
    return rt_val_str(make_str(p, (size_t)n));
}

static int64_t posix_root_len(const char *p, int64_t len)
{
    if (len >= 1 && p[0] == '/') {
        if (len >= 2 && p[1] == '/') return (len >= 3 && p[2] == '/') ? 1 : 2;
        return 1;
    }
    return 0;
}

static rt_val posix_splitroot_ex(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "posix._path_splitroot_ex() takes exactly one argument (%lld given)", (long long)n);
    const char *p; int64_t len; int is_bytes;
    if (!posix_path_arg(a[0], &p, &len, &is_bytes)) posix_path_type_fail("_path_splitroot_ex", a[0]);
    int64_t root_len = posix_root_len(p, len);
    rt_tuple *t = rt_tuple_new(3);
    t->items[0] = posix_path_val("", 0, is_bytes);
    t->items[1] = posix_path_val(p, root_len, is_bytes);
    t->items[2] = posix_path_val(p + root_len, len - root_len, is_bytes);
    return rt_val_tuple(t);
}

static rt_val posix_normpath(rt_val *a, int64_t n)
{
    if (n != 1) {
        if (n == 0) rt_fail("TypeError", "_path_normpath() missing required argument 'path' (pos 1)");
        rt_fail_fmt("TypeError", "_path_normpath() takes at most 1 argument (%lld given)", (long long)n);
    }
    const char *p; int64_t len; int is_bytes;
    if (!posix_path_arg(a[0], &p, &len, &is_bytes)) posix_path_type_fail("_path_normpath", a[0]);
    int64_t root_len = posix_root_len(p, len);
    int has_initial = root_len > 0;
    int64_t cap = (len - root_len) / 2 + 2;
    const char **cp = rt_alloc(sizeof *cp * (size_t)cap);
    int64_t *cl = rt_alloc(sizeof *cl * (size_t)cap);
    int64_t nc = 0;
    for (int64_t i = root_len; i <= len; ) {
        int64_t j = i;
        while (j < len && p[j] != '/') j++;
        int64_t l = j - i;
        if (l > 0 && !(l == 1 && p[i] == '.')) {
            if (l == 2 && p[i] == '.' && p[i + 1] == '.') {
                if (!has_initial && nc == 0) { cp[nc] = p + i; cl[nc] = l; nc++; }
                else if (nc > 0 && cl[nc - 1] == 2 && cp[nc - 1][0] == '.' && cp[nc - 1][1] == '.') { cp[nc] = p + i; cl[nc] = l; nc++; }
                else if (nc > 0) nc--;
            } else {
                cp[nc] = p + i; cl[nc] = l; nc++;
            }
        }
        if (j >= len) break;
        i = j + 1;
    }
    char *out = rt_alloc((size_t)len + 2);
    int64_t ol = 0;
    if (root_len > 0) { memcpy(out, p, (size_t)root_len); ol = root_len; }
    for (int64_t k = 0; k < nc; k++) {
        if (k > 0) out[ol++] = '/';
        memcpy(out + ol, cp[k], (size_t)cl[k]);
        ol += cl[k];
    }
    if (ol == 0) { out[0] = '.'; ol = 1; }
    return posix_path_val(out, ol, is_bytes);
}

static rt_val posix_register_at_fork(rt_val *a, int64_t n)
{
    static const char *const names[3] = { "before", "after_in_child", "after_in_parent" };
    (void)n;
    bool any = false;
    for (int i = 0; i < 3; i++) {
        if (rt_val_is_dummy(a[i]) || rt_val_is_none(a[i])) continue;
        any = true;
        if (!posix_callable(a[i])) rt_fail_fmt("TypeError", "'%s' must be callable, not %s", names[i], tag_name(a[i]));
    }
    if (!any) rt_fail("TypeError", "At least one argument is required.");
    if (!rt_val_is_dummy(a[0]) && !rt_val_is_none(a[0])) {              /* kept for posix.fork: `before` runs in reverse order of registration */
        if (!pfs_fork_before) { pfs_fork_before = rt_list_new(); rt_gc_add_root(&pfs_fork_before, sizeof pfs_fork_before); }
        rt_list_append(pfs_fork_before, a[0]);
    }
    if (!rt_val_is_dummy(a[1]) && !rt_val_is_none(a[1])) {
        if (!pfs_fork_child) { pfs_fork_child = rt_list_new(); rt_gc_add_root(&pfs_fork_child, sizeof pfs_fork_child); }
        rt_list_append(pfs_fork_child, a[1]);
    }
    if (!rt_val_is_dummy(a[2]) && !rt_val_is_none(a[2])) {
        if (!pfs_fork_parent) { pfs_fork_parent = rt_list_new(); rt_gc_add_root(&pfs_fork_parent, sizeof pfs_fork_parent); }
        rt_list_append(pfs_fork_parent, a[2]);
    }
    return rt_val_none();
}

SYS_FUNC(posixf_exit, posix_exit, "_exit");
SYS_FUNC(posixf_urandom, posix_urandom, "urandom");
SYS_FUNC(posixf_strerror, posix_strerror, "strerror");
SYS_FUNC(posixf_putenv, posix_putenv, "putenv");
SYS_FUNC(posixf_unsetenv, posix_unsetenv, "unsetenv");
SYS_FUNC(posixf_create_environ, posix_create_environ, "_create_environ");
SYS_FUNC(posixf_cpu_count, posix_cpu_count, "cpu_count");
SYS_FUNC(posixf_sysconf, posix_sysconf, "sysconf");
SYS_FUNC(posixf_normpath, posix_normpath, "_path_normpath");
SYS_FUNC(posixf_splitroot_ex, posix_splitroot_ex, "_path_splitroot_ex");
static const char *const posix_fork_names[] = { "before", "after_in_child", "after_in_parent" };
static const uint8_t posix_fork_kwdef[3] = { 1, 1, 1 };
static const rt_sig posix_fork_sig = { .nposonly = 0, .nkwonly = 3, .varargs = 0, .varkw = 0, .kwhasdef = posix_fork_kwdef };
static rt_func posixf_register_at_fork = { .fn = posix_register_at_fork, .name = "register_at_fork", .nparams = 0, .pnames = posix_fork_names,
                                           .sig = &posix_fork_sig };

static void nm_build_posix(rt_obj *m)
{
    static const char *const have[] = {
        "HAVE_FACCESSAT", "HAVE_FCHDIR", "HAVE_FCHMOD", "HAVE_FCHMODAT", "HAVE_FCHOWN", "HAVE_FCHOWNAT", "HAVE_FDOPENDIR", "HAVE_FPATHCONF",
        "HAVE_FSTATAT", "HAVE_FSTATVFS", "HAVE_FTRUNCATE", "HAVE_FUTIMENS", "HAVE_FUTIMES", "HAVE_LINKAT", "HAVE_LCHFLAGS", "HAVE_LCHMOD",
        "HAVE_LCHOWN", "HAVE_LSTAT", "HAVE_LUTIMES", "HAVE_MKDIRAT", "HAVE_MKFIFOAT", "HAVE_MKNODAT", "HAVE_OPENAT", "HAVE_READLINKAT",
        "HAVE_RENAMEAT", "HAVE_SYMLINKAT", "HAVE_UNLINKAT", "HAVE_UTIMENSAT", "HAVE_PTSNAME_R",
    };
    rt_list *fns = rt_list_new();
    for (size_t i = 0; i < sizeof have / sizeof have[0]; i++) rt_list_append(fns, sys_cstr(have[i]));
    nm_set(m, "_have_functions", rt_val_list(fns));
    nm_set(m, "_exit", sys_func_val(&posixf_exit));
    nm_set(m, "urandom", sys_func_val(&posixf_urandom));
    nm_set(m, "strerror", sys_func_val(&posixf_strerror));
    nm_set(m, "register_at_fork", sys_func_val(&posixf_register_at_fork));
    nm_set(m, "environ", rt_val_dict(posix_environ_dict()));
    nm_set(m, "putenv", sys_func_val(&posixf_putenv));
    nm_set(m, "unsetenv", sys_func_val(&posixf_unsetenv));
    nm_set(m, "_create_environ", sys_func_val(&posixf_create_environ));
    nm_set(m, "cpu_count", sys_func_val(&posixf_cpu_count));
    nm_set(m, "sysconf", sys_func_val(&posixf_sysconf));
    rt_dict *sc_names = rt_dict_new();
    for (size_t i = 0; posix_sysconf_table[i].name != NULL; i++) {
        rt_dict_set(sc_names, sys_cstr(posix_sysconf_table[i].name), rt_val_int(posix_sysconf_table[i].value));
    }
    nm_set(m, "sysconf_names", rt_val_dict(sc_names));
    nm_set(m, "_path_normpath", sys_func_val(&posixf_normpath));
    nm_set(m, "_path_splitroot_ex", sys_func_val(&posixf_splitroot_ex));
    posix_fs_build(m);
}

void rt_reg_mod_posix(void) { rt_native_register("posix", nm_build_posix); }
void rt_reg_mod_errno(void) { rt_native_register("errno", nm_build_errno); }
