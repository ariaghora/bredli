/* canopy runtime: native core `termios` (CPython 3.15.3 Modules/termios.c).
 * Included by rt_core_termios.c (and rt.c amalgamation). Decoupled via rt_reg_mod_termios() so
 * programs that never import termios / tty / pty link zero bytes of this unit.
 * Plain ISO C11 + POSIX guards. */

static rt_class *term_err_bases[1] = { &rt_exc_Exception };

static rt_class term_error_class = {
    .name = "error",
    .size = sizeof(struct rt_exc),
    .bases = term_err_bases,
    .nbases = 1,
    .is_exc = 1,
};

static int term_classes_ready = 0;

static void term_init_classes(void)
{
    if (term_classes_ready) return;
    term_classes_ready = 1;
    rt_cls_enable();
    rt_class_init(&term_error_class);
    ntab_put((ntab **)&term_error_class.extra, rt_name_c("__module__"), sys_cstr("termios"));
}

static _Noreturn void term_raise_error(int e)
{
    term_init_classes();
    rt_val args[2] = { rt_val_int(e), sys_cstr(strerror(e)) };
    rt_raise_val(exc_new_instance(&term_error_class, args, 2));
}

static int term_extract_fd(rt_val v)
{
    int64_t fd = -1;
    if (rt_val_is_int(v) || rt_val_is_bool(v)) {
        fd = rt_val_i48(v);
    } else if (rt_val_is_big(v)) {
        rt_fail("OverflowError", "Python int too large to convert to C int");
    } else {
        rt_val fn = rt_val_getattr_default(v, rt_name_c("fileno"), rt_val_none());
        if (rt_val_is_none(fn)) {
            rt_fail("TypeError", "argument must be an int, or have a fileno() method.");
        }
        rt_val r = rt_val_call(fn, NULL, 0);
        if (rt_val_is_int(r) || rt_val_is_bool(r)) {
            fd = rt_val_i48(r);
        } else if (rt_val_is_big(r)) {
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

static uint64_t term_uint_arg(rt_val v)
{
    if (rt_val_is_int(v) || rt_val_is_bool(v)) {
        return (uint64_t)rt_val_i48(v);
    }
    if (rt_val_is_big(v)) {
        bview bv;
        bv_set(&bv, v);
        uint64_t u = 0;
        if (bv.n > 0) u |= (uint64_t)bv.d[0];
        if (bv.n > 1) u |= ((uint64_t)bv.d[1]) << 32;
        if (bv.neg) u = (uint64_t)(0 - u);
        return u;
    }
    if (rt_val_is_obj(v)) {
        rt_val idx;
        if (rt_obj_special(v, "__index__", NULL, 0, &idx)) {
            if (rt_val_is_int(idx) || rt_val_is_bool(idx)) return (uint64_t)rt_val_i48(idx);
            if (rt_val_is_big(idx)) return term_uint_arg(idx);
        }
    }
    rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(v));
}

static int64_t term_int_arg(rt_val v)
{
    { rt_int _i; if (rt_big_to_i64(v, &_i)) return _i; }
    if (rt_val_is_big(v)) rt_fail("OverflowError", "Python int too large to convert to C int");
    if (rt_val_is_obj(v)) {
        rt_val idx;
        if (rt_obj_special(v, "__index__", NULL, 0, &idx)) {
            rt_int _i;
            if (rt_big_to_i64(idx, &_i)) return _i;
            if (rt_val_is_big(idx)) rt_fail("OverflowError", "Python int too large to convert to C int");
        }
    }
    rt_fail_fmt("TypeError", "'%s' object cannot be interpreted as an integer", tag_name(v));
}

static rt_val term_seq_item(rt_val seq, int64_t idx)
{
    if (rt_val_is_list(seq)) return rt_list_get(rt_val_list_ptr(seq), idx);
    if (rt_val_is_tuple(seq)) return rt_val_tuple_ptr(seq)->items[idx];
    return rt_val_none();
}

static int64_t term_seq_len(rt_val seq, int *ok)
{
    if (rt_val_is_list(seq)) { *ok = 1; return rt_val_list_ptr(seq)->len; }
    if (rt_val_is_tuple(seq)) { *ok = 1; return rt_val_tuple_ptr(seq)->len; }
    *ok = 0;
    return 0;
}

#if defined(__unix__) || defined(__APPLE__)

static rt_val term_tcgetattr(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "tcgetattr() takes exactly one argument (%lld given)", (long long)n);
    int fd = term_extract_fd(a[0]);
    struct termios mode;
    int rc;
    do {
        rc = tcgetattr(fd, &mode);
    } while (rc == -1 && errno == EINTR);
    if (rc == -1) term_raise_error(errno);

    speed_t ispeed = cfgetispeed(&mode);
    speed_t ospeed = cfgetospeed(&mode);

    rt_list *cc = rt_list_new();
    for (int i = 0; i < NCCS; i++) {
        int as_int = 0;
        if ((mode.c_lflag & ICANON) == 0) {
#ifdef VMIN
            if (i == VMIN) as_int = 1;
#endif
#ifdef VTIME
            if (i == VTIME) as_int = 1;
#endif
        }
        if (as_int) {
            rt_list_append(cc, rt_val_int((int64_t)(unsigned char)mode.c_cc[i]));
        } else {
            unsigned char ch = (unsigned char)mode.c_cc[i];
            rt_list_append(cc, rt_bytes_from(&ch, 1));
        }
    }

    rt_list *res = rt_list_new();
    rt_list_append(res, rt_val_int((int64_t)(unsigned long)mode.c_iflag));
    rt_list_append(res, rt_val_int((int64_t)(unsigned long)mode.c_oflag));
    rt_list_append(res, rt_val_int((int64_t)(unsigned long)mode.c_cflag));
    rt_list_append(res, rt_val_int((int64_t)(unsigned long)mode.c_lflag));
    rt_list_append(res, rt_val_int((int64_t)(unsigned long)ispeed));
    rt_list_append(res, rt_val_int((int64_t)(unsigned long)ospeed));
    rt_list_append(res, rt_val_list(cc));
    return rt_val_list(res);
}

static rt_val term_tcsetattr(rt_val *a, int64_t n)
{
    if (n != 3) rt_fail_fmt("TypeError", "tcsetattr() takes exactly 3 arguments (%lld given)", (long long)n);
    int fd = term_extract_fd(a[0]);
    int when = (int)term_int_arg(a[1]);
    int ok = 0;
    int64_t alen = term_seq_len(a[2], &ok);
    if (!ok || alen != 7) {
        rt_fail("TypeError", "tcsetattr, arg 3 must be a 7-element list");
    }

    struct termios mode;
    int rc;
    do {
        rc = tcgetattr(fd, &mode);
    } while (rc == -1 && errno == EINTR);
    if (rc == -1) term_raise_error(errno);

    mode.c_iflag = (tcflag_t)term_uint_arg(term_seq_item(a[2], 0));
    mode.c_oflag = (tcflag_t)term_uint_arg(term_seq_item(a[2], 1));
    mode.c_cflag = (tcflag_t)term_uint_arg(term_seq_item(a[2], 2));
    mode.c_lflag = (tcflag_t)term_uint_arg(term_seq_item(a[2], 3));
    speed_t ispeed = (speed_t)term_uint_arg(term_seq_item(a[2], 4));
    speed_t ospeed = (speed_t)term_uint_arg(term_seq_item(a[2], 5));
    rt_val cc_val = term_seq_item(a[2], 6);

    int cc_ok = 0;
    int64_t cc_len = term_seq_len(cc_val, &cc_ok);
    if (!cc_ok || cc_len != NCCS) {
        rt_fail_fmt("TypeError", "tcsetattr: attributes[6] must be a list of length %d", (int)NCCS);
    }

    for (int i = 0; i < NCCS; i++) {
        rt_val item = term_seq_item(cc_val, i);
        if (rt_val_is_bytes(item) && rt_val_bytes_ptr(item)->len == 1) {
            mode.c_cc[i] = (cc_t)rt_val_bytes_ptr(item)->p[0];
        } else if (rt_val_is_int(item) || rt_val_is_bool(item)) {
            mode.c_cc[i] = (cc_t)(rt_val_i48(item) & 0xff);
        } else {
            rt_fail("TypeError", "tcsetattr: elements of attributes must be characters or integers");
        }
    }

    if (cfsetispeed(&mode, ispeed) == -1) term_raise_error(errno);
    if (cfsetospeed(&mode, ospeed) == -1) term_raise_error(errno);

    do {
        rc = tcsetattr(fd, when, &mode);
    } while (rc == -1 && errno == EINTR);
    if (rc == -1) term_raise_error(errno);
    return rt_val_none();
}

static rt_val term_tcsendbreak(rt_val *a, int64_t n)
{
    if (n != 2) rt_fail_fmt("TypeError", "tcsendbreak() takes exactly 2 arguments (%lld given)", (long long)n);
    int fd = term_extract_fd(a[0]);
    int duration = (int)term_int_arg(a[1]);
    int rc;
    do {
        rc = tcsendbreak(fd, duration);
    } while (rc == -1 && errno == EINTR);
    if (rc == -1) term_raise_error(errno);
    return rt_val_none();
}

static rt_val term_tcdrain(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "tcdrain() takes exactly one argument (%lld given)", (long long)n);
    int fd = term_extract_fd(a[0]);
    int rc;
    do {
        rc = tcdrain(fd);
    } while (rc == -1 && errno == EINTR);
    if (rc == -1) term_raise_error(errno);
    return rt_val_none();
}

static rt_val term_tcflush(rt_val *a, int64_t n)
{
    if (n != 2) rt_fail_fmt("TypeError", "tcflush() takes exactly 2 arguments (%lld given)", (long long)n);
    int fd = term_extract_fd(a[0]);
    int queue = (int)term_int_arg(a[1]);
    int rc;
    do {
        rc = tcflush(fd, queue);
    } while (rc == -1 && errno == EINTR);
    if (rc == -1) term_raise_error(errno);
    return rt_val_none();
}

static rt_val term_tcflow(rt_val *a, int64_t n)
{
    if (n != 2) rt_fail_fmt("TypeError", "tcflow() takes exactly 2 arguments (%lld given)", (long long)n);
    int fd = term_extract_fd(a[0]);
    int action = (int)term_int_arg(a[1]);
    int rc;
    do {
        rc = tcflow(fd, action);
    } while (rc == -1 && errno == EINTR);
    if (rc == -1) term_raise_error(errno);
    return rt_val_none();
}

static rt_val term_tcgetwinsize(rt_val *a, int64_t n)
{
    if (n != 1) rt_fail_fmt("TypeError", "tcgetwinsize() takes exactly one argument (%lld given)", (long long)n);
    int fd = term_extract_fd(a[0]);
#ifdef TIOCGWINSZ
    struct winsize w;
    int rc;
    do {
        rc = ioctl(fd, TIOCGWINSZ, &w);
    } while (rc == -1 && errno == EINTR);
    if (rc == -1) term_raise_error(errno);
    rt_val pair[2] = { rt_val_int((int64_t)w.ws_row), rt_val_int((int64_t)w.ws_col) };
    return rt_val_tuple(rt_tuple_from(2, pair));
#else
    (void)fd;
    term_raise_error(ENOSYS);
#endif
}

static rt_val term_tcsetwinsize(rt_val *a, int64_t n)
{
    if (n != 2) rt_fail_fmt("TypeError", "tcsetwinsize() takes exactly 2 arguments (%lld given)", (long long)n);
    int fd = term_extract_fd(a[0]);
    int ok = 0;
    int64_t wlen = term_seq_len(a[1], &ok);
    if (!ok || wlen != 2) {
        rt_fail("TypeError", "tcsetwinsize, arg 2 must be a 2-tuple (winsize)");
    }
    int64_t row = term_int_arg(term_seq_item(a[1], 0));
    int64_t col = term_int_arg(term_seq_item(a[1], 1));
    if (row < 0 || row > USHRT_MAX || col < 0 || col > USHRT_MAX) {
        rt_fail("OverflowError", "winsize value out of range");
    }
#ifdef TIOCSWINSZ
    struct winsize w;
    memset(&w, 0, sizeof w);
#ifdef TIOCGWINSZ
    int grc;
    do {
        grc = ioctl(fd, TIOCGWINSZ, &w);
    } while (grc == -1 && errno == EINTR);
    if (grc == -1) term_raise_error(errno);
#endif
    w.ws_row = (unsigned short)row;
    w.ws_col = (unsigned short)col;
    int rc;
    do {
        rc = ioctl(fd, TIOCSWINSZ, &w);
    } while (rc == -1 && errno == EINTR);
    if (rc == -1) term_raise_error(errno);
    return rt_val_none();
#else
    (void)fd;
    term_raise_error(ENOSYS);
#endif
}

#else

static rt_val term_tcgetattr(rt_val *a, int64_t n) { (void)a; (void)n; term_raise_error(ENOSYS); }
static rt_val term_tcsetattr(rt_val *a, int64_t n) { (void)a; (void)n; term_raise_error(ENOSYS); }
static rt_val term_tcsendbreak(rt_val *a, int64_t n) { (void)a; (void)n; term_raise_error(ENOSYS); }
static rt_val term_tcdrain(rt_val *a, int64_t n) { (void)a; (void)n; term_raise_error(ENOSYS); }
static rt_val term_tcflush(rt_val *a, int64_t n) { (void)a; (void)n; term_raise_error(ENOSYS); }
static rt_val term_tcflow(rt_val *a, int64_t n) { (void)a; (void)n; term_raise_error(ENOSYS); }
static rt_val term_tcgetwinsize(rt_val *a, int64_t n) { (void)a; (void)n; term_raise_error(ENOSYS); }
static rt_val term_tcsetwinsize(rt_val *a, int64_t n) { (void)a; (void)n; term_raise_error(ENOSYS); }

#endif

SYS_FUNC(termf_tcgetattr, term_tcgetattr, "tcgetattr");
SYS_FUNC(termf_tcsetattr, term_tcsetattr, "tcsetattr");
SYS_FUNC(termf_tcsendbreak, term_tcsendbreak, "tcsendbreak");
SYS_FUNC(termf_tcdrain, term_tcdrain, "tcdrain");
SYS_FUNC(termf_tcflush, term_tcflush, "tcflush");
SYS_FUNC(termf_tcflow, term_tcflow, "tcflow");
SYS_FUNC(termf_tcgetwinsize, term_tcgetwinsize, "tcgetwinsize");
SYS_FUNC(termf_tcsetwinsize, term_tcsetwinsize, "tcsetwinsize");

#define TERM_ADD_U(m, c) nm_set((m), #c, rt_val_int((int64_t)(unsigned long)(c)))
#define TERM_ADD_I(m, c) nm_set((m), #c, rt_val_int((int64_t)(c)))

static void nm_build_termios(rt_obj *m)
{
    term_init_classes();
    nm_set(m, "error", rt_val_class(&term_error_class));
    nm_set(m, "tcgetattr", sys_func_val(&termf_tcgetattr));
    nm_set(m, "tcsetattr", sys_func_val(&termf_tcsetattr));
    nm_set(m, "tcsendbreak", sys_func_val(&termf_tcsendbreak));
    nm_set(m, "tcdrain", sys_func_val(&termf_tcdrain));
    nm_set(m, "tcflush", sys_func_val(&termf_tcflush));
    nm_set(m, "tcflow", sys_func_val(&termf_tcflow));
    nm_set(m, "tcgetwinsize", sys_func_val(&termf_tcgetwinsize));
    nm_set(m, "tcsetwinsize", sys_func_val(&termf_tcsetwinsize));

#if defined(__unix__) || defined(__APPLE__)
    /* c_iflag */
#ifdef IGNBRK
    TERM_ADD_U(m, IGNBRK);
#endif
#ifdef BRKINT
    TERM_ADD_U(m, BRKINT);
#endif
#ifdef IGNPAR
    TERM_ADD_U(m, IGNPAR);
#endif
#ifdef PARMRK
    TERM_ADD_U(m, PARMRK);
#endif
#ifdef INPCK
    TERM_ADD_U(m, INPCK);
#endif
#ifdef ISTRIP
    TERM_ADD_U(m, ISTRIP);
#endif
#ifdef INLCR
    TERM_ADD_U(m, INLCR);
#endif
#ifdef IGNCR
    TERM_ADD_U(m, IGNCR);
#endif
#ifdef ICRNL
    TERM_ADD_U(m, ICRNL);
#endif
#ifdef IUCLC
    TERM_ADD_U(m, IUCLC);
#endif
#ifdef IXON
    TERM_ADD_U(m, IXON);
#endif
#ifdef IXANY
    TERM_ADD_U(m, IXANY);
#endif
#ifdef IXOFF
    TERM_ADD_U(m, IXOFF);
#endif
#ifdef IMAXBEL
    TERM_ADD_U(m, IMAXBEL);
#endif
#ifdef IUTF8
    TERM_ADD_U(m, IUTF8);
#endif

    /* c_oflag */
#ifdef OPOST
    TERM_ADD_U(m, OPOST);
#endif
#ifdef OLCUC
    TERM_ADD_U(m, OLCUC);
#endif
#ifdef ONLCR
    TERM_ADD_U(m, ONLCR);
#endif
#ifdef OCRNL
    TERM_ADD_U(m, OCRNL);
#endif
#ifdef ONOCR
    TERM_ADD_U(m, ONOCR);
#endif
#ifdef ONLRET
    TERM_ADD_U(m, ONLRET);
#endif
#ifdef OFILL
    TERM_ADD_U(m, OFILL);
#endif
#ifdef OFDEL
    TERM_ADD_U(m, OFDEL);
#endif
#ifdef ONOEOT
    TERM_ADD_U(m, ONOEOT);
#endif
#ifdef OXTABS
    TERM_ADD_U(m, OXTABS);
#endif
#ifdef NLDLY
    TERM_ADD_U(m, NLDLY);
#endif
#ifdef NL0
    TERM_ADD_U(m, NL0);
#endif
#ifdef NL1
    TERM_ADD_U(m, NL1);
#endif
#ifdef NL2
    TERM_ADD_U(m, NL2);
#endif
#ifdef NL3
    TERM_ADD_U(m, NL3);
#endif
#ifdef CRDLY
    TERM_ADD_U(m, CRDLY);
#endif
#ifdef CR0
    TERM_ADD_U(m, CR0);
#endif
#ifdef CR1
    TERM_ADD_U(m, CR1);
#endif
#ifdef CR2
    TERM_ADD_U(m, CR2);
#endif
#ifdef CR3
    TERM_ADD_U(m, CR3);
#endif
#ifdef TABDLY
    TERM_ADD_U(m, TABDLY);
#endif
#ifdef TAB0
    TERM_ADD_U(m, TAB0);
#endif
#ifdef TAB1
    TERM_ADD_U(m, TAB1);
#endif
#ifdef TAB2
    TERM_ADD_U(m, TAB2);
#endif
#ifdef TAB3
    TERM_ADD_U(m, TAB3);
#endif
#ifdef XTABS
    TERM_ADD_U(m, XTABS);
#endif
#ifdef BSDLY
    TERM_ADD_U(m, BSDLY);
#endif
#ifdef BS0
    TERM_ADD_U(m, BS0);
#endif
#ifdef BS1
    TERM_ADD_U(m, BS1);
#endif
#ifdef VTDLY
    TERM_ADD_U(m, VTDLY);
#endif
#ifdef VT0
    TERM_ADD_U(m, VT0);
#endif
#ifdef VT1
    TERM_ADD_U(m, VT1);
#endif
#ifdef FFDLY
    TERM_ADD_U(m, FFDLY);
#endif
#ifdef FF0
    TERM_ADD_U(m, FF0);
#endif
#ifdef FF1
    TERM_ADD_U(m, FF1);
#endif

    /* c_cflag */
#ifdef CIGNORE
    TERM_ADD_U(m, CIGNORE);
#endif
#ifdef CSIZE
    TERM_ADD_U(m, CSIZE);
#endif
#ifdef CS5
    TERM_ADD_U(m, CS5);
#endif
#ifdef CS6
    TERM_ADD_U(m, CS6);
#endif
#ifdef CS7
    TERM_ADD_U(m, CS7);
#endif
#ifdef CS8
    TERM_ADD_U(m, CS8);
#endif
#ifdef CSTOPB
    TERM_ADD_U(m, CSTOPB);
#endif
#ifdef CREAD
    TERM_ADD_U(m, CREAD);
#endif
#ifdef PARENB
    TERM_ADD_U(m, PARENB);
#endif
#ifdef PARODD
    TERM_ADD_U(m, PARODD);
#endif
#ifdef HUPCL
    TERM_ADD_U(m, HUPCL);
#endif
#ifdef CLOCAL
    TERM_ADD_U(m, CLOCAL);
#endif
#ifdef CCTS_OFLOW
    TERM_ADD_U(m, CCTS_OFLOW);
#endif
#ifdef CRTS_IFLOW
    TERM_ADD_U(m, CRTS_IFLOW);
#endif
#ifdef CDTR_IFLOW
    TERM_ADD_U(m, CDTR_IFLOW);
#endif
#ifdef CDSR_OFLOW
    TERM_ADD_U(m, CDSR_OFLOW);
#endif
#ifdef CCAR_OFLOW
    TERM_ADD_U(m, CCAR_OFLOW);
#endif
#ifdef CRTSCTS
    TERM_ADD_U(m, CRTSCTS);
#endif
#ifdef MDMBUF
    TERM_ADD_U(m, MDMBUF);
#endif
#ifdef CBAUD
    TERM_ADD_U(m, CBAUD);
#endif
#ifdef CBAUDEX
    TERM_ADD_U(m, CBAUDEX);
#endif
#ifdef CIBAUD
    TERM_ADD_U(m, CIBAUD);
#endif
#ifdef CMSPAR
    TERM_ADD_U(m, CMSPAR);
#endif

    /* c_lflag */
#ifdef ISIG
    TERM_ADD_U(m, ISIG);
#endif
#ifdef ICANON
    TERM_ADD_U(m, ICANON);
#endif
#ifdef XCASE
    TERM_ADD_U(m, XCASE);
#endif
#ifdef ECHO
    TERM_ADD_U(m, ECHO);
#endif
#ifdef ECHOE
    TERM_ADD_U(m, ECHOE);
#endif
#ifdef ECHOK
    TERM_ADD_U(m, ECHOK);
#endif
#ifdef ECHONL
    TERM_ADD_U(m, ECHONL);
#endif
#ifdef ECHOCTL
    TERM_ADD_U(m, ECHOCTL);
#endif
#ifdef ECHOPRT
    TERM_ADD_U(m, ECHOPRT);
#endif
#ifdef ECHOKE
    TERM_ADD_U(m, ECHOKE);
#endif
#ifdef FLUSHO
    TERM_ADD_U(m, FLUSHO);
#endif
#ifdef NOFLSH
    TERM_ADD_U(m, NOFLSH);
#endif
#ifdef TOSTOP
    TERM_ADD_U(m, TOSTOP);
#endif
#ifdef PENDIN
    TERM_ADD_U(m, PENDIN);
#endif
#ifdef IEXTEN
    TERM_ADD_U(m, IEXTEN);
#endif
#ifdef ALTWERASE
    TERM_ADD_U(m, ALTWERASE);
#endif
#ifdef EXTPROC
    TERM_ADD_U(m, EXTPROC);
#endif
#ifdef NOKERNINFO
    TERM_ADD_U(m, NOKERNINFO);
#endif

    /* c_cc indices and defaults */
#ifdef NCCS
    TERM_ADD_I(m, NCCS);
#endif
#ifdef VINTR
    TERM_ADD_I(m, VINTR);
#endif
#ifdef VQUIT
    TERM_ADD_I(m, VQUIT);
#endif
#ifdef VERASE
    TERM_ADD_I(m, VERASE);
#endif
#ifdef VKILL
    TERM_ADD_I(m, VKILL);
#endif
#ifdef VEOF
    TERM_ADD_I(m, VEOF);
#endif
#ifdef VTIME
    TERM_ADD_I(m, VTIME);
#endif
#ifdef VMIN
    TERM_ADD_I(m, VMIN);
#endif
#ifdef VSWTC
    TERM_ADD_I(m, VSWTC);
#endif
#ifdef VSTART
    TERM_ADD_I(m, VSTART);
#endif
#ifdef VSTOP
    TERM_ADD_I(m, VSTOP);
#endif
#ifdef VSUSP
    TERM_ADD_I(m, VSUSP);
#endif
#ifdef VDSUSP
    TERM_ADD_I(m, VDSUSP);
#endif
#ifdef VEOL
    TERM_ADD_I(m, VEOL);
#endif
#ifdef VREPRINT
    TERM_ADD_I(m, VREPRINT);
#endif
#ifdef VDISCARD
    TERM_ADD_I(m, VDISCARD);
#endif
#ifdef VWERASE
    TERM_ADD_I(m, VWERASE);
#endif
#ifdef VLNEXT
    TERM_ADD_I(m, VLNEXT);
#endif
#ifdef VEOL2
    TERM_ADD_I(m, VEOL2);
#endif
#ifdef VSTATUS
    TERM_ADD_I(m, VSTATUS);
#endif
#ifdef _POSIX_VDISABLE
    TERM_ADD_I(m, _POSIX_VDISABLE);
#endif
#ifdef CEOF
    TERM_ADD_U(m, CEOF);
#endif
#ifdef CEOL
    TERM_ADD_U(m, CEOL);
#endif
#ifdef CEOT
    TERM_ADD_U(m, CEOT);
#endif
#ifdef CERASE
    TERM_ADD_U(m, CERASE);
#endif
#ifdef CFLUSH
    TERM_ADD_U(m, CFLUSH);
#endif
#ifdef CINTR
    TERM_ADD_U(m, CINTR);
#endif
#ifdef CKILL
    TERM_ADD_U(m, CKILL);
#endif
#ifdef CLNEXT
    TERM_ADD_U(m, CLNEXT);
#endif
#ifdef CQUIT
    TERM_ADD_U(m, CQUIT);
#endif
#ifdef CRPRNT
    TERM_ADD_U(m, CRPRNT);
#endif
#ifdef CSTART
    TERM_ADD_U(m, CSTART);
#endif
#ifdef CSTOP
    TERM_ADD_U(m, CSTOP);
#endif
#ifdef CSUSP
    TERM_ADD_U(m, CSUSP);
#endif
#ifdef CDSUSP
    TERM_ADD_U(m, CDSUSP);
#endif
#ifdef CWERASE
    TERM_ADD_U(m, CWERASE);
#endif

    /* Baud rates */
#ifdef B0
    TERM_ADD_U(m, B0);
#endif
#ifdef B50
    TERM_ADD_U(m, B50);
#endif
#ifdef B75
    TERM_ADD_U(m, B75);
#endif
#ifdef B110
    TERM_ADD_U(m, B110);
#endif
#ifdef B134
    TERM_ADD_U(m, B134);
#endif
#ifdef B150
    TERM_ADD_U(m, B150);
#endif
#ifdef B200
    TERM_ADD_U(m, B200);
#endif
#ifdef B300
    TERM_ADD_U(m, B300);
#endif
#ifdef B600
    TERM_ADD_U(m, B600);
#endif
#ifdef B1200
    TERM_ADD_U(m, B1200);
#endif
#ifdef B1800
    TERM_ADD_U(m, B1800);
#endif
#ifdef B2400
    TERM_ADD_U(m, B2400);
#endif
#ifdef B4800
    TERM_ADD_U(m, B4800);
#endif
#ifdef B7200
    TERM_ADD_U(m, B7200);
#endif
#ifdef B9600
    TERM_ADD_U(m, B9600);
#endif
#ifdef B14400
    TERM_ADD_U(m, B14400);
#endif
#ifdef B19200
    TERM_ADD_U(m, B19200);
#endif
#ifdef B28800
    TERM_ADD_U(m, B28800);
#endif
#ifdef B38400
    TERM_ADD_U(m, B38400);
#endif
#ifdef B57600
    TERM_ADD_U(m, B57600);
#endif
#ifdef B76800
    TERM_ADD_U(m, B76800);
#endif
#ifdef B115200
    TERM_ADD_U(m, B115200);
#endif
#ifdef B230400
    TERM_ADD_U(m, B230400);
#endif
#ifdef B460800
    TERM_ADD_U(m, B460800);
#endif
#ifdef B500000
    TERM_ADD_U(m, B500000);
#endif
#ifdef B576000
    TERM_ADD_U(m, B576000);
#endif
#ifdef B921600
    TERM_ADD_U(m, B921600);
#endif
#ifdef B1000000
    TERM_ADD_U(m, B1000000);
#endif
#ifdef B1152000
    TERM_ADD_U(m, B1152000);
#endif
#ifdef B1500000
    TERM_ADD_U(m, B1500000);
#endif
#ifdef B2000000
    TERM_ADD_U(m, B2000000);
#endif
#ifdef B2500000
    TERM_ADD_U(m, B2500000);
#endif
#ifdef B3000000
    TERM_ADD_U(m, B3000000);
#endif
#ifdef B3500000
    TERM_ADD_U(m, B3500000);
#endif
#ifdef B4000000
    TERM_ADD_U(m, B4000000);
#endif
#ifdef EXTA
    TERM_ADD_U(m, EXTA);
#endif
#ifdef EXTB
    TERM_ADD_U(m, EXTB);
#endif

    /* tcsetattr when / tcflush / tcflow */
#ifdef TCSANOW
    TERM_ADD_I(m, TCSANOW);
#endif
#ifdef TCSADRAIN
    TERM_ADD_I(m, TCSADRAIN);
#endif
#ifdef TCSAFLUSH
    TERM_ADD_I(m, TCSAFLUSH);
#endif
#ifdef TCSASOFT
    TERM_ADD_I(m, TCSASOFT);
#endif
#ifdef TCIFLUSH
    TERM_ADD_I(m, TCIFLUSH);
#endif
#ifdef TCOFLUSH
    TERM_ADD_I(m, TCOFLUSH);
#endif
#ifdef TCIOFLUSH
    TERM_ADD_I(m, TCIOFLUSH);
#endif
#ifdef TCOOFF
    TERM_ADD_I(m, TCOOFF);
#endif
#ifdef TCOON
    TERM_ADD_I(m, TCOON);
#endif
#ifdef TCIOFF
    TERM_ADD_I(m, TCIOFF);
#endif
#ifdef TCION
    TERM_ADD_I(m, TCION);
#endif

    /* ioctl constants exported by termios */
#ifdef FIOASYNC
    TERM_ADD_U(m, FIOASYNC);
#endif
#ifdef FIOCLEX
    TERM_ADD_U(m, FIOCLEX);
#endif
#ifdef FIONBIO
    TERM_ADD_U(m, FIONBIO);
#endif
#ifdef FIONCLEX
    TERM_ADD_U(m, FIONCLEX);
#endif
#ifdef FIONREAD
    TERM_ADD_U(m, FIONREAD);
#endif
#ifdef TIOCCONS
    TERM_ADD_U(m, TIOCCONS);
#endif
#ifdef TIOCEXCL
    TERM_ADD_U(m, TIOCEXCL);
#endif
#ifdef TIOCGETD
    TERM_ADD_U(m, TIOCGETD);
#endif
#ifdef TIOCGPGRP
    TERM_ADD_U(m, TIOCGPGRP);
#endif
#ifdef TIOCGSIZE
    TERM_ADD_U(m, TIOCGSIZE);
#endif
#ifdef TIOCGWINSZ
    TERM_ADD_U(m, TIOCGWINSZ);
#endif
#ifdef TIOCMBIC
    TERM_ADD_U(m, TIOCMBIC);
#endif
#ifdef TIOCMBIS
    TERM_ADD_U(m, TIOCMBIS);
#endif
#ifdef TIOCMGET
    TERM_ADD_U(m, TIOCMGET);
#endif
#ifdef TIOCMSET
    TERM_ADD_U(m, TIOCMSET);
#endif
#ifdef TIOCM_CAR
    TERM_ADD_U(m, TIOCM_CAR);
#endif
#ifdef TIOCM_CD
    TERM_ADD_U(m, TIOCM_CD);
#endif
#ifdef TIOCM_CTS
    TERM_ADD_U(m, TIOCM_CTS);
#endif
#ifdef TIOCM_DSR
    TERM_ADD_U(m, TIOCM_DSR);
#endif
#ifdef TIOCM_DTR
    TERM_ADD_U(m, TIOCM_DTR);
#endif
#ifdef TIOCM_LE
    TERM_ADD_U(m, TIOCM_LE);
#endif
#ifdef TIOCM_RI
    TERM_ADD_U(m, TIOCM_RI);
#endif
#ifdef TIOCM_RNG
    TERM_ADD_U(m, TIOCM_RNG);
#endif
#ifdef TIOCM_RTS
    TERM_ADD_U(m, TIOCM_RTS);
#endif
#ifdef TIOCM_SR
    TERM_ADD_U(m, TIOCM_SR);
#endif
#ifdef TIOCM_ST
    TERM_ADD_U(m, TIOCM_ST);
#endif
#ifdef TIOCNOTTY
    TERM_ADD_U(m, TIOCNOTTY);
#endif
#ifdef TIOCNXCL
    TERM_ADD_U(m, TIOCNXCL);
#endif
#ifdef TIOCOUTQ
    TERM_ADD_U(m, TIOCOUTQ);
#endif
#ifdef TIOCPKT
    TERM_ADD_U(m, TIOCPKT);
#endif
#ifdef TIOCPKT_DATA
    TERM_ADD_U(m, TIOCPKT_DATA);
#endif
#ifdef TIOCPKT_DOSTOP
    TERM_ADD_U(m, TIOCPKT_DOSTOP);
#endif
#ifdef TIOCPKT_FLUSHREAD
    TERM_ADD_U(m, TIOCPKT_FLUSHREAD);
#endif
#ifdef TIOCPKT_FLUSHWRITE
    TERM_ADD_U(m, TIOCPKT_FLUSHWRITE);
#endif
#ifdef TIOCPKT_NOSTOP
    TERM_ADD_U(m, TIOCPKT_NOSTOP);
#endif
#ifdef TIOCPKT_START
    TERM_ADD_U(m, TIOCPKT_START);
#endif
#ifdef TIOCPKT_STOP
    TERM_ADD_U(m, TIOCPKT_STOP);
#endif
#ifdef TIOCSCTTY
    TERM_ADD_U(m, TIOCSCTTY);
#endif
#ifdef TIOCSETD
    TERM_ADD_U(m, TIOCSETD);
#endif
#ifdef TIOCSPGRP
    TERM_ADD_U(m, TIOCSPGRP);
#endif
#ifdef TIOCSSIZE
    TERM_ADD_U(m, TIOCSSIZE);
#endif
#ifdef TIOCSTI
    TERM_ADD_U(m, TIOCSTI);
#endif
#ifdef TIOCSWINSZ
    TERM_ADD_U(m, TIOCSWINSZ);
#endif
#endif
}

void rt_reg_mod_termios(void) { rt_native_register("termios", nm_build_termios); }
