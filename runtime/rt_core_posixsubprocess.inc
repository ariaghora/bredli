/* canopy runtime: native core `_posixsubprocess` (CPython 3.15.3 Modules/_posixsubprocess.c).
 * Included by rt_core_posixsubprocess.c (and rt.c amalgamation). Decoupled via rt_reg_mod__posixsubprocess()
 * so programs that never import _posixsubprocess / subprocess link zero bytes of this unit.
 * Plain ISO C11 + POSIX guards. */

#if defined(__unix__) || defined(__APPLE__)

static _Noreturn void psub_raise_oserror(int e)
{
    rt_val args[2] = { rt_val_int(e), sys_cstr(strerror(e)) };
    rt_raise_val(exc_new_instance(&rt_exc_OSError, args, 2));
}

static char *psub_extract_cstr(rt_val v, const char *what)
{
    rt_val s = v;
    if (rt_val_is_obj(s)) {
        rt_val f = rt_val_getattr_default(s, rt_name_c("__fspath__"), rt_val_none());
        if (!rt_val_is_none(f)) s = rt_val_call(f, NULL, 0);
    }
    const char *src = NULL;
    int64_t len = 0;
    if (rt_val_is_str(s)) {
        src = rt_val_str_ptr(s)->p ? rt_val_str_ptr(s)->p : "";
        len = rt_val_str_ptr(s)->len;
    } else if (RT_BYTES_P(s)) {
        src = (const char *)rt_val_bytes_ptr(s)->p;
        len = rt_val_bytes_ptr(s)->len;
    } else {
        rt_fail_fmt("TypeError", "%s must be str, bytes, or os.PathLike, not %s", what, tag_name(v));
    }
    if (len > 0 && memchr(src, 0, (size_t)len)) {
        rt_fail("ValueError", "embedded null byte");
    }
    char *buf = (char *)rt_alloc_atomic((size_t)len + 1);
    if (len > 0) memcpy(buf, src, (size_t)len);
    buf[len] = '\0';
    return buf;
}

static char **psub_extract_str_seq(rt_val seq, const char *what, int64_t *out_len)
{
    rt_list *tmp = rt_list_new();
    rt_iter it = rt_val_iter(seq);
    rt_val item;
    while (rt_iter_next(&it, &item)) rt_list_append(tmp, item);
    int64_t n = tmp->len;
    char **arr = (char **)rt_alloc((size_t)(n + 1) * sizeof(char *));
    for (int64_t i = 0; i < n; i++) {
        arr[i] = psub_extract_cstr(rt_list_get(tmp, i), what);
    }
    arr[n] = NULL;
    if (out_len) *out_len = n;
    return arr;
}

static int psub_set_cloexec(int fd, int cloexec)
{
    int flags = fcntl(fd, F_GETFD);
    if (flags < 0) return -1;
    if (cloexec) flags |= FD_CLOEXEC;
    else flags &= ~FD_CLOEXEC;
    return fcntl(fd, F_SETFD, flags);
}

static void psub_write_all(int fd, const char *p, size_t n)
{
    while (n > 0) {
        ssize_t w = write(fd, p, n);
        if (w < 0) {
            if (errno == EINTR) continue;
            return;
        }
        p += (size_t)w;
        n -= (size_t)w;
    }
}

static void psub_send_err(int errpipe_write, const char *exc_name, int err_num, const char *msg)
{
    char buf[512];
    int l = snprintf(buf, sizeof buf, "%s:%x:%s", exc_name, (unsigned int)err_num, msg ? msg : "");
    if (l > 0) {
        if ((size_t)l >= sizeof buf) l = (int)(sizeof buf - 1);
        psub_write_all(errpipe_write, buf, (size_t)l);
    }
}

static int psub_fd_in_keep(int fd, const int *keep, int64_t nkeep)
{
    for (int64_t i = 0; i < nkeep; i++) {
        if (keep[i] == fd) return 1;
    }
    return 0;
}

static void psub_close_fds(const int *keep, int64_t nkeep, int errpipe_write)
{
#if defined(__APPLE__)
    const char *fd_dir = "/dev/fd";
#else
    const char *fd_dir = "/proc/self/fd";
#endif
    DIR *d = opendir(fd_dir);
    if (d) {
        int dfd = dirfd(d);
        struct dirent *ent;
        /* Collect fds first or close inline skipping dirfd */
        int to_close[4096];
        int nclose = 0;
        while ((ent = readdir(d)) != NULL) {
            const char *nm = ent->d_name;
            if (nm[0] < '0' || nm[0] > '9') continue;
            char *endp = NULL;
            long v = strtol(nm, &endp, 10);
            if (!endp || *endp != '\0' || v < 3 || v > INT_MAX) continue;
            int fd = (int)v;
            if (fd == dfd || fd == errpipe_write) continue;
            if (psub_fd_in_keep(fd, keep, nkeep)) continue;
            if (nclose < 4096) to_close[nclose++] = fd;
        }
        closedir(d);
        for (int i = 0; i < nclose; i++) {
            (void)close(to_close[i]);
        }
        return;
    }
    long maxfd = sysconf(_SC_OPEN_MAX);
    if (maxfd < 0 || maxfd > 4096) maxfd = 4096;
    for (int fd = 3; fd < (int)maxfd; fd++) {
        if (fd == errpipe_write) continue;
        if (psub_fd_in_keep(fd, keep, nkeep)) continue;
        (void)close(fd);
    }
}

static int psub_dup_keep_fd(int fd)
{
    int nfd = dup(fd);
    if (nfd >= 0) (void)psub_set_cloexec(nfd, 1);
    return nfd;
}

/* fork_exec(args, executable_list, close_fds, pass_fds, cwd, env,
 *           p2cread, p2cwrite, c2pread, c2pwrite, errread, errwrite,
 *           errpipe_read, errpipe_write, restore_signals, call_setsid,
 *           pgid_to_set, gid, extra_groups, uid, child_umask, preexec_fn[, allow_vfork]) */
static rt_val psub_fork_exec(rt_val *a, int64_t n)
{
    if (n < 22 || n > 23) {
        rt_fail_fmt("TypeError", "fork_exec() takes 22 or 23 arguments (%lld given)", (long long)n);
    }

    char **argv = NULL;
    if (!rt_val_is_none(a[0])) {
        argv = psub_extract_str_seq(a[0], "args", NULL);
    } else {
        argv = (char **)rt_alloc(sizeof(char *));
        argv[0] = NULL;
    }

    int64_t nexec = 0;
    char **exec_list = psub_extract_str_seq(a[1], "executable_list", &nexec);
    if (nexec == 0) rt_fail("ValueError", "executable_list must not be empty");

    int close_fds = rt_val_truthy(a[2]);

    /* pass_fds (fds_to_keep) */
    rt_list *keep_tmp = rt_list_new();
    rt_iter kit = rt_val_iter(a[3]);
    rt_val kitem;
    while (rt_iter_next(&kit, &kitem)) rt_list_append(keep_tmp, kitem);
    int64_t nkeep = keep_tmp->len;
    int *fds_to_keep = nkeep > 0 ? (int *)rt_alloc_atomic((size_t)nkeep * sizeof(int)) : NULL;
    for (int64_t i = 0; i < nkeep; i++) {
        int64_t fd = tm_int_arg(rt_list_get(keep_tmp, i));
        if (fd < 0 || fd > INT_MAX) rt_fail("ValueError", "bad value(s) in fds_to_keep");
        fds_to_keep[i] = (int)fd;
    }

    char *cwd = (!rt_val_is_none(a[4])) ? psub_extract_cstr(a[4], "cwd") : NULL;
    char **envp = (!rt_val_is_none(a[5])) ? psub_extract_str_seq(a[5], "env", NULL) : NULL;

    int p2cread       = (int)tm_int_arg(a[6]);
    int p2cwrite      = (int)tm_int_arg(a[7]);
    int c2pread       = (int)tm_int_arg(a[8]);
    int c2pwrite      = (int)tm_int_arg(a[9]);
    int errread       = (int)tm_int_arg(a[10]);
    int errwrite      = (int)tm_int_arg(a[11]);
    int errpipe_read  = (int)tm_int_arg(a[12]);
    int errpipe_write = (int)tm_int_arg(a[13]);
    int restore_sigs  = rt_val_truthy(a[14]);
    int call_setsid   = rt_val_truthy(a[15]);
    int pgid_to_set   = (int)tm_int_arg(a[16]);

    int has_gid = (!rt_val_is_none(a[17]));
    gid_t gid_val = has_gid ? (gid_t)tm_int_arg(a[17]) : 0;

    int has_uid = (!rt_val_is_none(a[19]));
    uid_t uid_val = has_uid ? (uid_t)tm_int_arg(a[19]) : 0;

    int child_umask = (int)tm_int_arg(a[20]);
    rt_val preexec_fn = a[21];

    if (errpipe_write < 0) rt_fail("ValueError", "errpipe_write must be >= 0");

    /* Flush parent stdio before fork so buffered stdout isn't duplicated in child */
    if (rt_io_flush_std_hook) rt_io_flush_std_hook();
    fflush(stdout);
    fflush(stderr);

    pid_t pid = fork();
    if (pid < 0) {
        psub_raise_oserror(errno);
    }
    if (pid > 0) {
        return rt_val_int((int64_t)pid);
    }

    /* -------- child process -------- */
    (void)psub_set_cloexec(errpipe_write, 1);

    if (p2cwrite != -1) (void)close(p2cwrite);
    if (c2pread  != -1) (void)close(c2pread);
    if (errread  != -1) (void)close(errread);
    if (errpipe_read != -1) (void)close(errpipe_read);

    if (c2pwrite == 0) {
        c2pwrite = psub_dup_keep_fd(c2pwrite);
        if (c2pwrite < 0) { psub_send_err(errpipe_write, "OSError", errno, "noexec"); _exit(255); }
    }
    while (errwrite == 0 || errwrite == 1) {
        errwrite = psub_dup_keep_fd(errwrite);
        if (errwrite < 0) { psub_send_err(errpipe_write, "OSError", errno, "noexec"); _exit(255); }
    }

    if (p2cread == 0) {
        (void)psub_set_cloexec(0, 0);
    } else if (p2cread != -1) {
        if (dup2(p2cread, 0) < 0) { psub_send_err(errpipe_write, "OSError", errno, "noexec"); _exit(255); }
    }
    if (c2pwrite == 1) {
        (void)psub_set_cloexec(1, 0);
    } else if (c2pwrite != -1) {
        if (dup2(c2pwrite, 1) < 0) { psub_send_err(errpipe_write, "OSError", errno, "noexec"); _exit(255); }
    }
    if (errwrite == 2) {
        (void)psub_set_cloexec(2, 0);
    } else if (errwrite != -1) {
        if (dup2(errwrite, 2) < 0) { psub_send_err(errpipe_write, "OSError", errno, "noexec"); _exit(255); }
    }

    if (cwd) {
        if (chdir(cwd) != 0) {
            psub_send_err(errpipe_write, "OSError", errno, "noexec:chdir");
            _exit(255);
        }
    }

    if (child_umask >= 0) {
        (void)umask((mode_t)child_umask);
    }

    if (restore_sigs) {
        (void)signal(SIGPIPE, SIG_DFL);
#ifdef SIGXFZ
        (void)signal(SIGXFZ, SIG_DFL);
#endif
#ifdef SIGXFSZ
        (void)signal(SIGXFSZ, SIG_DFL);
#endif
#ifdef SIGXCPU
        (void)signal(SIGXCPU, SIG_DFL);
#endif
    }

    if (call_setsid) {
        if (setsid() < 0) {
            psub_send_err(errpipe_write, "OSError", errno, "noexec");
            _exit(255);
        }
    }

    if (pgid_to_set >= 0) {
        if (setpgid(0, (pid_t)pgid_to_set) < 0) {
            psub_send_err(errpipe_write, "OSError", errno, "noexec");
            _exit(255);
        }
    }

    if (has_gid) {
        if (setgid(gid_val) != 0) {
            psub_send_err(errpipe_write, "OSError", errno, "noexec");
            _exit(255);
        }
    }

    if (has_uid) {
        if (setuid(uid_val) != 0) {
            psub_send_err(errpipe_write, "OSError", errno, "noexec");
            _exit(255);
        }
    }

    if (!rt_val_is_none(preexec_fn)) {
        rt_try t;
        rt_try_push(&t);
        if (RT_SETJMP(t.jb) == 0) {
            (void)rt_val_call(preexec_fn, NULL, 0);
            rt_try_pop(&t);
        } else {
            rt_val exc = rt_try_caught(&t);
            rt_str emsg = rt_val_to_str(exc);
            char mbuf[256];
            size_t ml = (size_t)(emsg.len < 250 ? emsg.len : 250);
            if (ml > 0 && emsg.p) memcpy(mbuf, emsg.p, ml);
            mbuf[ml] = '\0';
            psub_send_err(errpipe_write, "SubprocessError", 0, mbuf);
            _exit(255);
        }
    }

    if (close_fds) {
        psub_close_fds(fds_to_keep, nkeep, errpipe_write);
    } else {
        if (p2cread > 2 && p2cread != errpipe_write && !psub_fd_in_keep(p2cread, fds_to_keep, nkeep)) (void)close(p2cread);
        if (c2pwrite > 2 && c2pwrite != errpipe_write && !psub_fd_in_keep(c2pwrite, fds_to_keep, nkeep)) (void)close(c2pwrite);
        if (errwrite > 2 && errwrite != errpipe_write && !psub_fd_in_keep(errwrite, fds_to_keep, nkeep)) (void)close(errwrite);
    }

    int saved_errno = 0;
    for (int64_t i = 0; i < nexec; i++) {
        if (envp) {
            (void)execve(exec_list[i], argv, envp);
        } else {
            (void)execv(exec_list[i], argv);
        }
        int e = errno;
        if (e != ENOENT && e != ENOTDIR && saved_errno == 0) {
            saved_errno = e;
        }
    }
    if (saved_errno == 0) saved_errno = errno ? errno : ENOENT;
    psub_send_err(errpipe_write, "OSError", saved_errno, "");
    _exit(255);
}

#else

static rt_val psub_fork_exec(rt_val *a, int64_t n)
{
    (void)a; (void)n;
    rt_fail("NotImplementedError", "_posixsubprocess.fork_exec is not supported on this platform");
}

#endif

SYS_FUNC(psubf_fork_exec, psub_fork_exec, "fork_exec");

static void nm_build__posixsubprocess(rt_obj *m)
{
    nm_set(m, "fork_exec", sys_func_val(&psubf_fork_exec));
}

void rt_reg_mod__posixsubprocess(void) { rt_native_register("_posixsubprocess", nm_build__posixsubprocess); }
