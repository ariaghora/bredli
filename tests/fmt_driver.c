/* Driver of tests/fuzz_format.py: runs rt_val_format of the real runtime on cases read from a file, one per line:
 *     <kind> <value> <spec hex>
 * kind i (value decimal), f (C99 hex float, nan, inf, -inf), s (value hex of the UTF-8 bytes), b (0 or 1), n (None), l (empty list),
 * t (empty tuple), d (empty dict); the spec is hex of its UTF-8 bytes (`-` for the empty spec).
 * Output, one line per case: `O <hex of the result>` or `E <hex of "ErrorName: message">`.
 * Build: cc -std=c11 -O1 -Wall -Wextra -Werror tests/fmt_driver.c -lm -o OUT (the runtime is included, one translation unit). */
#include "../runtime/rt.c"
#include <setjmp.h>

static jmp_buf jb;
static char errbuf[4096];

static void hook(const char *name, const char *message)
{
    snprintf(errbuf, sizeof errbuf, "%s: %s", name, message);
    longjmp(jb, 1);
}

static size_t unhex(const char *h, char *out)
{
    size_t n = 0;
    if (h[0] == '-' && (h[1] == 0 || h[1] == '\n')) return 0;
    while (h[0] && h[0] != '\n' && h[1]) {
        unsigned v;
        sscanf((char[3]){ h[0], h[1], 0 }, "%x", &v);
        out[n++] = (char)v;
        h += 2;
    }
    return n;
}

static void puthex(const char *p, size_t n)
{
    for (size_t i = 0; i < n; i++) printf("%02x", (unsigned char)p[i]);
}

int main(int argc, char **argv)
{
    if (argc < 2) return 2;
    FILE *fp = fopen(argv[1], "r");
    if (!fp) return 2;
    rt_init();
    rt_fail_hook = hook;
    size_t cap = (size_t)1 << 22;
    char *line = malloc(cap), *valbuf = malloc(cap), *specbuf = malloc(cap);
    if (!line || !valbuf || !specbuf) return 2;
    while (fgets(line, (int)cap, fp)) {
        char kind = line[0];
        char *val = line + 2, *sp = strchr(val, ' ');
        if (!sp) continue;
        *sp++ = 0;
        size_t sl = unhex(sp, specbuf);
        rt_val v;
        switch (kind) {
        case 'i': v = rt_val_int((rt_int)strtoll(val, NULL, 10)); break;
        case 'f': v = rt_val_float(strtod(val, NULL)); break;
        case 'b': v = rt_val_bool(val[0] == '1'); break;
        case 'n': v = rt_val_none(); break;
        case 'l': v = rt_val_list(rt_list_new()); break;
        case 't': v = rt_val_tuple(rt_tuple_empty()); break;
        case 'd': v = rt_val_dict(rt_dict_new()); break;
        default: {
            size_t n = unhex(val, valbuf);
            v = rt_val_str((rt_str){ valbuf, (int64_t)n });
            break;
        }
        }
        if (setjmp(jb)) {
            g_sb.len = 0;
            printf("E ");
            puthex(errbuf, strlen(errbuf));
            printf("\n");
            continue;
        }
        rt_str r = rt_val_format(v, (rt_str){ specbuf, (int64_t)sl });
        printf("O ");
        puthex(r.p, (size_t)r.len);
        printf("\n");
    }
    return 0;
}
