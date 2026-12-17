/* Driver of tests/edge_check.py: runs the 64-bit edge arithmetic of the real runtime on cases read from a file, one per line, and prints one
 * result line per case: `O <result>` or `E <name of the exception>`. The runtime is included (one translation unit): build with
 *     cc -std=c11 -pedantic-errors -Wall -Wextra -Werror -O1 tests/edge_driver.c -lm -o OUT
 * Commands (numbers are decimal int64, `N` is None, a sum item is i<int> or f<C99 hex float>):
 *     add|sub|mul|floordiv|mod|truediv|shl|shr|pow a b      neg|abs a
 *     slice start stop step a b c      in start stop step v      sum item...      comb|perm|lcm n k      isqrt|factorial n
 *     listrep|tuplerep|strrep len n    (the length of the repeated container, or its error) */
#include "../runtime/rt.c"
#include <setjmp.h>

static jmp_buf jb;
static char errname[128];
static char *tok[64];
static int ntok;

static void hook(const char *name, const char *message)
{
    (void)message;
    snprintf(errname, sizeof errname, "%s", name);
    longjmp(jb, 1);
}

static rt_int arg(int k) { return (rt_int)strtoll(tok[k], NULL, 10); }
static rt_val bound(int k) { return strcmp(tok[k], "N") == 0 ? rt_val_none() : rt_val_int(arg(k)); }
static void out_str(rt_str s) { printf("O %.*s\n", (int)s.len, s.p); }
static void out_int(rt_int v) { out_str(rt_int_to_str(v)); }
static void out_pint(rt_pint v) { out_str(rt_pint_to_str(v)); }

static void exec_line(char *line)
{
    ntok = 0;
    for (char *p = strtok(line, " \n"); p && ntok < 64; p = strtok(NULL, " \n")) tok[ntok++] = p;
    if (ntok == 0) { printf("O\n"); return; }
    const char *c = tok[0];
    if (strcmp(c, "add") == 0) out_pint(rt_iadd(rt_pi(arg(1)), rt_pi(arg(2))));
    else if (strcmp(c, "sub") == 0) out_pint(rt_isub(rt_pi(arg(1)), rt_pi(arg(2))));
    else if (strcmp(c, "mul") == 0) out_pint(rt_imul(rt_pi(arg(1)), rt_pi(arg(2))));
    else if (strcmp(c, "floordiv") == 0) out_pint(rt_ifloordiv(rt_pi(arg(1)), rt_pi(arg(2))));
    else if (strcmp(c, "mod") == 0) out_pint(rt_imod(rt_pi(arg(1)), rt_pi(arg(2))));
    else if (strcmp(c, "truediv") == 0) out_str(rt_float_to_str(rt_itruediv(rt_pi(arg(1)), rt_pi(arg(2)))));
    else if (strcmp(c, "shl") == 0) out_pint(rt_ishl(rt_pi(arg(1)), rt_pi(arg(2))));
    else if (strcmp(c, "shr") == 0) out_pint(rt_ishr(rt_pi(arg(1)), rt_pi(arg(2))));
    else if (strcmp(c, "pow") == 0) out_pint(rt_ipow(rt_pi(arg(1)), rt_pi(arg(2))));
    else if (strcmp(c, "neg") == 0) out_pint(rt_ineg(rt_pi(arg(1))));
    else if (strcmp(c, "abs") == 0) out_pint(rt_iabs(rt_pi(arg(1))));
    else if (strcmp(c, "slice") == 0) out_str(rt_val_repr(rt_val_slice(rt_val_range(arg(1), arg(2), arg(3)), bound(4), bound(5), bound(6))));
    else if (strcmp(c, "in") == 0) printf("O %s\n", rt_val_contains(rt_val_range(arg(1), arg(2), arg(3)), rt_val_int(arg(4))) ? "True" : "False");
    else if (strcmp(c, "sum") == 0) {
        rt_sum_acc a;
        rt_sum_init(&a);
        for (int k = 1; k < ntok; k++) {
            if (tok[k][0] == 'f') rt_sum_step(&a, rt_val_float(strtod(tok[k] + 1, NULL)));
            else if (k % 2) rt_sum_step_int(&a, rt_pi((rt_int)strtoll(tok[k] + 1, NULL, 10)));
            else rt_sum_step(&a, rt_val_int((rt_int)strtoll(tok[k] + 1, NULL, 10)));
        }
        out_str(rt_val_repr(rt_sum_done(&a)));
    }
    else if (strcmp(c, "comb") == 0) out_pint(rt_math_comb(rt_val_int(arg(1)), rt_val_int(arg(2))));
    else if (strcmp(c, "perm") == 0) out_pint(rt_math_perm(rt_val_int(arg(1)), 1, rt_val_int(arg(2))));
    else if (strcmp(c, "lcm") == 0) {
        rt_val v[2];
        v[0] = rt_val_int(arg(1));
        v[1] = rt_val_int(arg(2));
        out_pint(rt_math_lcm(ntok == 2 ? 1 : 2, v));
    }
    else if (strcmp(c, "isqrt") == 0) out_pint(rt_math_isqrt(rt_val_int(arg(1))));
    else if (strcmp(c, "factorial") == 0) out_pint(rt_math_factorial(rt_val_int(arg(1))));
    else if (strcmp(c, "listrep") == 0) {
        rt_list *l = rt_list_new();
        for (rt_int i = 0; i < arg(1); i++) rt_list_append(l, rt_val_int(i));
        out_int(rt_list_repeat(l, arg(2))->len);
    }
    else if (strcmp(c, "tuplerep") == 0) {
        rt_tuple *t = rt_tuple_new(arg(1));
        for (rt_int i = 0; i < arg(1); i++) t->items[i] = rt_val_int(i);
        out_int(rt_tuple_repeat(t, arg(2))->len);
    }
    else if (strcmp(c, "strrep") == 0) {
        static char buf[16] = "aaaaaaaaaaaaaaa";
        out_int(rt_str_repeat((rt_str){ buf, arg(1) }, arg(2)).len);
    }
    else { printf("O unknown command\n"); }
}

int main(int argc, char **argv)
{
    if (argc < 2) return 2;
    FILE *fp = fopen(argv[1], "r");
    if (!fp) return 2;
    rt_init();
    rt_fail_hook = hook;
    static char line[4096];
    while (fgets(line, (int)sizeof line, fp)) {
        if (setjmp(jb)) {
            g_sb.len = 0;
            printf("E %s\n", errname);
            continue;
        }
        exec_line(line);
    }
    return 0;
}
