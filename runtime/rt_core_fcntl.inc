/* canopy runtime: native core `fcntl` (CPython 3.15.3 Modules/fcntlmodule.c).
 * Included by rt_core_fcntl.c (and rt.c amalgamation). Decoupled via rt_reg_mod_fcntl() so
 * programs that never import fcntl link zero bytes of this unit.
 * Plain ISO C11 + POSIX guards. */

static _Noreturn void fcn_raise_oserror(int e)
{
    rt_val args[2] = { rt_val_int(e), sys_cstr(strerror(e)) };
    rt_raise_val(exc_new_instance(&rt_exc_OSError, args, 2));
}

static int fcn_extract_fd(rt_val v)
{
    int64_t fd = -1;
    if (v.tag == RT_T_INT || v.tag == RT_T_BOOL) {
        fd = v.v.i;
    } else if (v.tag == RT_T_BIG) {
        rt_fail("OverflowError", "Python int too large to convert to C int");
    } else {
        rt_val fn = rt_val_getattr_default(v, rt_name_c("fileno"), rt_val_none());
        if (fn.tag == RT_T_NONE) {
            rt_fail("TypeError", "argument must be an int, or have a fileno() method.");
        }
        rt_val r = rt_val_call(fn, NULL, 0);
        if (r.tag == RT_T_INT || r.tag == RT_T_BOOL) {
            fd = r.v.i;
        } else if (r.tag == RT_T_BIG) {
            rt_fail("OverflowError", "Python int too large to convert to C int");
        } else {
            rt_fail("TypeError", "fileno() returned a non-integer");
        }
    }
    if (fd < 0) {
        rt_fail_fmt("ValueError", "file descriptor cannot be a negative integer (%lld)", (long long)fd);
    }
    if (fd > INT_MAX) {
        rt_fail("OverflowError", "Python int too large to convert to C int");
    }
    return (int)fd;
}

static int fcn_is_intlike(rt_val v, int64_t *out)
{
    if (v.tag == RT_T_INT || v.tag == RT_T_BOOL) {
        *out = v.v.i;
        return 1;
    }
    if (v.tag == RT_T_BIG) {
        rt_fail("OverflowError", "Python int too large to convert to C long");
    }
    if (v.tag == RT_T_OBJ) {
        rt_val idx;
        if (rt_obj_special(v, "__index__", NULL, 0, &idx)) {
            if (idx.tag == RT_T_INT || idx.tag == RT_T_BOOL) {
                *out = idx.v.i;
                return 1;
            }
            if (idx.tag == RT_T_BIG) {
                rt_fail("OverflowError", "Python int too large to convert to C long");
            }
        }
    }
    return 0;
}

static int64_t fcn_int_arg(rt_val v)
{
    int64_t out = 0;
    if (fcn_is_intlike(v, &out)) return out;
    rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(v));
}

static unsigned long fcn_ulong_arg(rt_val v)
{
    if (v.tag == RT_T_INT || v.tag == RT_T_BOOL) {
        return (unsigned long)v.v.i;
    }
    if (v.tag == RT_T_BIG) {
        bview bv;
        bv_set(&bv, v);
        uint64_t u = 0;
        if (bv.n > 0) u |= (uint64_t)bv.d[0];
        if (bv.n > 1) u |= ((uint64_t)bv.d[1]) << 32;
        if (bv.neg) u = (uint64_t)(0 - u);
        return (unsigned long)u;
    }
    if (v.tag == RT_T_OBJ) {
        rt_val idx;
        if (rt_obj_special(v, "__index__", NULL, 0, &idx)) {
            return fcn_ulong_arg(idx);
        }
    }
    rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(v));
}

static int fcn_get_writable_buf(rt_val v, unsigned char **ptr, int64_t *len)
{
    if (v.tag == RT_T_BYTEARRAY) {
        *ptr = v.v.by->p;
        *len = v.v.by->len;
        return 1;
    }
    if (v.tag == RT_T_MEMVIEW) {
        if (!v.v.by->ro) {
            if (by_strided(v)) by_not_contiguous();
            *ptr = v.v.by->p;
            *len = v.v.by->len;
            return 1;
        }
        return 0;
    }
    if (rt_ctypes_get_buf) {
        unsigned char *cp = NULL;
        int64_t clen = 0;
        int cro = 0;
        if (rt_ctypes_get_buf(v, &cp, &clen, &cro) && !cro) {
            *ptr = cp;
            *len = clen;
            return 1;
        }
    }
    return 0;
}

static int fcn_get_readonly_buf(rt_val v, const unsigned char **ptr, int64_t *len)
{
    if (v.tag == RT_T_STR) {
        *ptr = (const unsigned char *)v.v.s->p;
        *len = v.v.s->len;
        return 1;
    }
    if (by_flat(v, ptr, len)) return 1;
    return 0;
}

#if defined(__unix__) || defined(__APPLE__)

#define FCN_IOCTL_BUFSZ 1024

static rt_val fcn_fcntl(rt_val *a, int64_t n)
{
    if (n < 2 || n > 3) rt_fail_fmt("TypeError", "fcntl expected 2 to 3 arguments, got %lld", (long long)n);
    int fd = fcn_extract_fd(a[0]);
    int cmd = (int)fcn_int_arg(a[1]);

    int64_t iv = 0;
    if (n == 2 || fcn_is_intlike(a[2], &iv)) {
        int ret;
        do {
            ret = fcntl(fd, cmd, (int)iv);
        } while (ret == -1 && errno == EINTR);
        if (ret == -1) fcn_raise_oserror(errno);
        return rt_val_int((int64_t)ret);
    }

    const unsigned char *src = NULL;
    int64_t len = 0;
    if (!fcn_get_readonly_buf(a[2], &src, &len)) {
        rt_fail_fmt("TypeError", "fcntl() argument 3 must be int or bytes-like, not %s", tag_name(a[2]));
    }
    if (len > FCN_IOCTL_BUFSZ) {
        rt_fail("ValueError", "fcntl string arg too long");
    }
    unsigned char buf[FCN_IOCTL_BUFSZ + 1];
    memset(buf, 0, sizeof buf);
    if (len > 0) memcpy(buf, src, (size_t)len);

    int ret;
    do {
        ret = fcntl(fd, cmd, (void *)buf);
    } while (ret == -1 && errno == EINTR);
    if (ret == -1) fcn_raise_oserror(errno);
    return rt_bytes_from(buf, len);
}

static rt_val fcn_ioctl(rt_val *a, int64_t n)
{
    if (n < 2 || n > 4) rt_fail_fmt("TypeError", "ioctl expected 2 to 4 arguments, got %lld", (long long)n);
    int fd = fcn_extract_fd(a[0]);
    unsigned long req = fcn_ulong_arg(a[1]);
    int mutate = (n >= 4) ? rt_val_truthy(a[3]) : 1;

    int64_t iv = 0;
    if (n == 2 || fcn_is_intlike(a[2], &iv)) {
        int ret;
        do {
            ret = ioctl(fd, req, (int)iv);
        } while (ret == -1 && errno == EINTR);
        if (ret == -1) fcn_raise_oserror(errno);
        return rt_val_int((int64_t)ret);
    }

    unsigned char *wptr = NULL;
    int64_t wlen = 0;
    if (mutate && fcn_get_writable_buf(a[2], &wptr, &wlen)) {
        int ret;
        if (wlen <= FCN_IOCTL_BUFSZ) {
            unsigned char buf[FCN_IOCTL_BUFSZ + 1];
            memset(buf, 0, sizeof buf);
            if (wlen > 0) memcpy(buf, wptr, (size_t)wlen);
            do {
                ret = ioctl(fd, req, (void *)buf);
            } while (ret == -1 && errno == EINTR);
            if (ret == -1) fcn_raise_oserror(errno);
            if (wlen > 0) memcpy(wptr, buf, (size_t)wlen);
            return rt_val_int((int64_t)ret);
        } else {
            do {
                ret = ioctl(fd, req, (void *)wptr);
            } while (ret == -1 && errno == EINTR);
            if (ret == -1) fcn_raise_oserror(errno);
            return rt_val_int((int64_t)ret);
        }
    }

    const unsigned char *rptr = NULL;
    int64_t rlen = 0;
    if (!fcn_get_readonly_buf(a[2], &rptr, &rlen)) {
        rt_fail_fmt("TypeError", "ioctl() argument 3 must be int or bytes-like, not %s", tag_name(a[2]));
    }
    if (rlen > FCN_IOCTL_BUFSZ) {
        rt_fail("ValueError", "ioctl string arg too long");
    }
    unsigned char buf[FCN_IOCTL_BUFSZ + 1];
    memset(buf, 0, sizeof buf);
    if (rlen > 0) memcpy(buf, rptr, (size_t)rlen);
    int ret;
    do {
        ret = ioctl(fd, req, (void *)buf);
    } while (ret == -1 && errno == EINTR);
    if (ret == -1) fcn_raise_oserror(errno);
    return rt_bytes_from(buf, rlen);
}

static rt_val fcn_flock(rt_val *a, int64_t n)
{
    if (n != 2) rt_fail_fmt("TypeError", "flock() takes exactly 2 arguments (%lld given)", (long long)n);
    int fd = fcn_extract_fd(a[0]);
    int op = (int)fcn_int_arg(a[1]);
    int ret;
    do {
        ret = flock(fd, op);
    } while (ret == -1 && errno == EINTR);
    if (ret == -1) fcn_raise_oserror(errno);
    return rt_val_none();
}

static rt_val fcn_lockf(rt_val *a, int64_t n)
{
    if (n < 2 || n > 5) rt_fail_fmt("TypeError", "lockf expected 2 to 5 arguments, got %lld", (long long)n);
    int fd = fcn_extract_fd(a[0]);
    int cmd = (int)fcn_int_arg(a[1]);
    int64_t len = (n >= 3) ? fcn_int_arg(a[2]) : 0;
    int64_t start = (n >= 4) ? fcn_int_arg(a[3]) : 0;
    int whence = (n >= 5) ? (int)fcn_int_arg(a[4]) : 0;

    struct flock l;
    memset(&l, 0, sizeof l);
    if (cmd == LOCK_UN) {
        l.l_type = F_UNLCK;
    } else if (cmd & LOCK_SH) {
        l.l_type = F_RDLCK;
    } else if (cmd & LOCK_EX) {
        l.l_type = F_WRLCK;
    } else {
        rt_fail("ValueError", "unrecognized lockf argument");
    }
    l.l_start = (off_t)start;
    l.l_len = (off_t)len;
    l.l_whence = (short)whence;

    int op = (cmd & LOCK_NB) ? F_SETLK : F_SETLKW;
    int ret;
    do {
        ret = fcntl(fd, op, &l);
    } while (ret == -1 && errno == EINTR);
    if (ret == -1) fcn_raise_oserror(errno);
    return rt_val_none();
}

#else

static rt_val fcn_fcntl(rt_val *a, int64_t n) { (void)a; (void)n; fcn_raise_oserror(ENOSYS); }
static rt_val fcn_ioctl(rt_val *a, int64_t n) { (void)a; (void)n; fcn_raise_oserror(ENOSYS); }
static rt_val fcn_flock(rt_val *a, int64_t n) { (void)a; (void)n; fcn_raise_oserror(ENOSYS); }
static rt_val fcn_lockf(rt_val *a, int64_t n) { (void)a; (void)n; fcn_raise_oserror(ENOSYS); }

#endif

static rt_val fcn_fcntl_defs[1] = { { RT_T_INT, { .i = 0 } } };
static const char *const fcn_fcntl_pnames[3] = { "fd", "cmd", "arg" };
static rt_func fcnf_fcntl = { .fn = fcn_fcntl, .name = "fcntl", .nparams = 3, .ndefaults = 1, .defaults = fcn_fcntl_defs, .pnames = fcn_fcntl_pnames };

static rt_val fcn_ioctl_defs[2] = { { RT_T_INT, { .i = 0 } }, { RT_T_BOOL, { .i = 1 } } };
static const char *const fcn_ioctl_pnames[4] = { "fd", "request", "arg", "mutate_flag" };
static rt_func fcnf_ioctl = { .fn = fcn_ioctl, .name = "ioctl", .nparams = 4, .ndefaults = 2, .defaults = fcn_ioctl_defs, .pnames = fcn_ioctl_pnames };

SYS_FUNC(fcnf_flock, fcn_flock, "flock");

static rt_val fcn_lockf_defs[3] = { { RT_T_INT, { .i = 0 } }, { RT_T_INT, { .i = 0 } }, { RT_T_INT, { .i = 0 } } };
static const char *const fcn_lockf_pnames[5] = { "fd", "cmd", "len", "start", "whence" };
static rt_func fcnf_lockf = { .fn = fcn_lockf, .name = "lockf", .nparams = 5, .ndefaults = 3, .defaults = fcn_lockf_defs, .pnames = fcn_lockf_pnames };

#define FCN_ADD_I(m, c) nm_set((m), #c, rt_val_int((int64_t)(c)))

static void nm_build_fcntl(rt_obj *m)
{
    nm_set(m, "fcntl", sys_func_val(&fcnf_fcntl));
    nm_set(m, "ioctl", sys_func_val(&fcnf_ioctl));
    nm_set(m, "flock", sys_func_val(&fcnf_flock));
    nm_set(m, "lockf", sys_func_val(&fcnf_lockf));

#if defined(__unix__) || defined(__APPLE__)
#ifdef F_DUPFD
    FCN_ADD_I(m, F_DUPFD);
#endif
#ifdef F_DUPFD_CLOEXEC
    FCN_ADD_I(m, F_DUPFD_CLOEXEC);
#endif
#ifdef F_GETFD
    FCN_ADD_I(m, F_GETFD);
#endif
#ifdef F_SETFD
    FCN_ADD_I(m, F_SETFD);
#endif
#ifdef F_GETFL
    FCN_ADD_I(m, F_GETFL);
#endif
#ifdef F_SETFL
    FCN_ADD_I(m, F_SETFL);
#endif
#ifdef F_GETOWN
    FCN_ADD_I(m, F_GETOWN);
#endif
#ifdef F_SETOWN
    FCN_ADD_I(m, F_SETOWN);
#endif
#ifdef F_GETLK
    FCN_ADD_I(m, F_GETLK);
#endif
#ifdef F_SETLK
    FCN_ADD_I(m, F_SETLK);
#endif
#ifdef F_SETLKW
    FCN_ADD_I(m, F_SETLKW);
#endif
#ifdef F_RDLCK
    FCN_ADD_I(m, F_RDLCK);
#endif
#ifdef F_WRLCK
    FCN_ADD_I(m, F_WRLCK);
#endif
#ifdef F_UNLCK
    FCN_ADD_I(m, F_UNLCK);
#endif
#ifdef FD_CLOEXEC
    FCN_ADD_I(m, FD_CLOEXEC);
#endif
#ifdef FASYNC
    FCN_ADD_I(m, FASYNC);
#endif
#ifdef F_FULLFSYNC
    FCN_ADD_I(m, F_FULLFSYNC);
#endif
#ifdef F_GETPATH
    FCN_ADD_I(m, F_GETPATH);
#endif
#ifdef F_NOCACHE
    FCN_ADD_I(m, F_NOCACHE);
#endif
#ifdef F_RDAHEAD
    FCN_ADD_I(m, F_RDAHEAD);
#endif
#ifdef F_GETNOSIGPIPE
    FCN_ADD_I(m, F_GETNOSIGPIPE);
#endif
#ifdef F_SETNOSIGPIPE
    FCN_ADD_I(m, F_SETNOSIGPIPE);
#endif
#ifdef F_GETLEASE
    FCN_ADD_I(m, F_GETLEASE);
#endif
#ifdef F_SETLEASE
    FCN_ADD_I(m, F_SETLEASE);
#endif
#ifdef F_OFD_GETLK
    FCN_ADD_I(m, F_OFD_GETLK);
#endif
#ifdef F_OFD_SETLK
    FCN_ADD_I(m, F_OFD_SETLK);
#endif
#ifdef F_OFD_SETLKW
    FCN_ADD_I(m, F_OFD_SETLKW);
#endif
#ifdef F_GETPIPE_SZ
    FCN_ADD_I(m, F_GETPIPE_SZ);
#endif
#ifdef F_SETPIPE_SZ
    FCN_ADD_I(m, F_SETPIPE_SZ);
#endif
#ifdef F_ADD_SEALS
    FCN_ADD_I(m, F_ADD_SEALS);
#endif
#ifdef F_GET_SEALS
    FCN_ADD_I(m, F_GET_SEALS);
#endif
#ifdef F_SEAL_SEAL
    FCN_ADD_I(m, F_SEAL_SEAL);
#endif
#ifdef F_SEAL_SHRINK
    FCN_ADD_I(m, F_SEAL_SHRINK);
#endif
#ifdef F_SEAL_GROW
    FCN_ADD_I(m, F_SEAL_GROW);
#endif
#ifdef F_SEAL_WRITE
    FCN_ADD_I(m, F_SEAL_WRITE);
#endif
#ifdef LOCK_SH
    FCN_ADD_I(m, LOCK_SH);
#endif
#ifdef LOCK_EX
    FCN_ADD_I(m, LOCK_EX);
#endif
#ifdef LOCK_NB
    FCN_ADD_I(m, LOCK_NB);
#endif
#ifdef LOCK_UN
    FCN_ADD_I(m, LOCK_UN);
#endif
#endif
}

void rt_reg_mod_fcntl(void) { rt_native_register("fcntl", nm_build_fcntl); }
