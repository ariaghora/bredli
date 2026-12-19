/* Driver of tests/big_check.py: runs the big-int code of the real runtime (runtime/rt_big.inc and the inline rt_i* operations of rt.h) on cases read
 * from a file, one per line, and prints one result line per case: `O <result>` or `E <name of the exception>`. Build with
 *     cc -std=c11 -pedantic-errors -Wall -Wextra -Werror -O1 tests/big_driver.c -lm -o OUT
 * Commands (a and b are decimal ints of any size, f a C99 hex float):
 *     add|sub|mul|floordiv|mod|and|or|xor|cmp a b     divmod a b     pow a e     shl|shr a n     truediv a b (repr of the float)
 *     neg|abs|invert|hash|bitlen|isqrt|float|hex|oct|bin a     gcd a b     factorial n     fromfloat f     cmpf a f */
#include "../runtime/rt.c"
#include <setjmp.h>

static jmp_buf jb;
static char errname[128];
static char *tok[16];
static int ntok;

static void hook(const char *name, const char *message)
{
    (void)message;
    snprintf(errname, sizeof errname, "%s", name);
    longjmp(jb, 1);
}

static rt_pint num(int k) { return rt_str_to_pint((rt_str){ tok[k], (int64_t)strlen(tok[k]) }); }
static void out_val(rt_val v) { rt_str s = rt_pint_to_str(rt_val_to_pint(v)); printf("O %.*s\n", (int)s.len, s.p); }
static void out_str(rt_str s) { printf("O %.*s\n", (int)s.len, s.p); }
static rt_val num_v(int k) { return rt_pint_to_val(num(k)); }
static void out_pint(rt_pint v) { rt_str s = rt_pint_to_str(v); printf("O %.*s\n", (int)s.len, s.p); }

static void exec_line(char *line)
{
    ntok = 0;
    for (char *p = strtok(line, " \n"); p && ntok < 16; p = strtok(NULL, " \n")) tok[ntok++] = p;
    if (ntok == 0) { printf("O\n"); return; }
    const char *c = tok[0];
    if (strcmp(c, "add") == 0) out_pint(rt_iadd(num(1), num(2)));
    else if (strcmp(c, "sub") == 0) out_pint(rt_isub(num(1), num(2)));
    else if (strcmp(c, "mul") == 0) out_pint(rt_imul(num(1), num(2)));
    else if (strcmp(c, "floordiv") == 0) out_pint(rt_ifloordiv(num(1), num(2)));
    else if (strcmp(c, "mod") == 0) out_pint(rt_imod(num(1), num(2)));
    else if (strcmp(c, "divmod") == 0) { rt_val q, r; rt_big_divmod(num_v(1), num_v(2), &q, &r); rt_str a = rt_pint_to_str(rt_val_to_pint(q)), b = rt_pint_to_str(rt_val_to_pint(r)); printf("O %.*s %.*s\n", (int)a.len, a.p, (int)b.len, b.p); }
    else if (strcmp(c, "and") == 0) out_pint(rt_iand(num(1), num(2)));
    else if (strcmp(c, "or") == 0) out_pint(rt_ior(num(1), num(2)));
    else if (strcmp(c, "xor") == 0) out_pint(rt_ixor(num(1), num(2)));
    else if (strcmp(c, "cmp") == 0) printf("O %d\n", rt_icmp(num(1), num(2)));
    else if (strcmp(c, "pow") == 0) out_pint(rt_ipow(num(1), num(2)));
    else if (strcmp(c, "shl") == 0) out_pint(rt_ishl(num(1), num(2)));
    else if (strcmp(c, "shr") == 0) out_pint(rt_ishr(num(1), num(2)));
    else if (strcmp(c, "truediv") == 0) out_str(rt_float_to_str(rt_itruediv(num(1), num(2))));
    else if (strcmp(c, "neg") == 0) out_pint(rt_ineg(num(1)));
    else if (strcmp(c, "abs") == 0) out_pint(rt_iabs(num(1)));
    else if (strcmp(c, "invert") == 0) out_pint(rt_iinvert(num(1)));
    else if (strcmp(c, "hash") == 0) { rt_val v = num_v(1); printf("O %lld\n", (long long)(rt_val_is_big(v) ? rt_big_hash(v) : int_py_hash(rt_val_i48(v)))); }
    else if (strcmp(c, "bitlen") == 0) printf("O %lld\n", (long long)rt_big_bit_length(num_v(1)));
    else if (strcmp(c, "isqrt") == 0) out_val(rt_big_isqrt(num_v(1)));
    else if (strcmp(c, "float") == 0) out_str(rt_float_to_str(rt_ito_float(num(1))));
    else if (strcmp(c, "hex") == 0) { rt_val v = num_v(1); out_str(rt_big_to_pow2(v, 4, false)); }
    else if (strcmp(c, "oct") == 0) { rt_val v = num_v(1); out_str(rt_big_to_pow2(v, 3, false)); }
    else if (strcmp(c, "bin") == 0) { rt_val v = num_v(1); out_str(rt_big_to_pow2(v, 1, false)); }
    else if (strcmp(c, "gcd") == 0) out_val(rt_big_gcd(num_v(1), num_v(2)));
    else if (strcmp(c, "factorial") == 0) out_val(rt_big_factorial((rt_int)strtoll(tok[1], NULL, 10)));
    else if (strcmp(c, "fromfloat") == 0) out_pint(rt_ifrom_float(strtod(tok[1], NULL)));
    else if (strcmp(c, "cmpf") == 0) printf("O %d\n", (int)rt_cmp_pf(num(1), strtod(tok[2], NULL)));
    else { printf("E unknown command %s\n", c); }
}

int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    FILE *f = fopen(argv[1], "r");
    if (!f) return 2;
    rt_init();
    rt_fail_hook = hook;
    static char line[1 << 16];
    while (fgets(line, sizeof line, f)) {
        if (setjmp(jb) == 0) exec_line(line);
        else printf("E %s\n", errname);
    }
    fclose(f);
    fflush(stdout);
    return 0;
}
