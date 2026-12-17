/* canopy runtime: arbitrary-precision integers and Num operations. */
#include "rt_internal.h"

#define NUM_INTS(a, b) ((a).tag != RT_NUM_FLOAT && (b).tag != RT_NUM_FLOAT)
static rt_pint num_p(rt_num a) { return a.tag == RT_NUM_BOOL ? rt_val_int(a.v.i) : a; }
static bool num_neg(rt_num a) { return a.tag == RT_T_BIG ? a.v.bg->neg != 0 : a.v.i < 0; }

rt_num rt_num_add(rt_num a, rt_num b)
{
    if (NUM_INTS(a, b)) return rt_iadd(num_p(a), num_p(b));
    return rt_num_float(rt_num_to_float(a) + rt_num_to_float(b));
}

rt_num rt_num_sub(rt_num a, rt_num b)
{
    if (NUM_INTS(a, b)) return rt_isub(num_p(a), num_p(b));
    return rt_num_float(rt_num_to_float(a) - rt_num_to_float(b));
}

rt_num rt_num_mul(rt_num a, rt_num b)
{
    if (NUM_INTS(a, b)) return rt_imul(num_p(a), num_p(b));
    return rt_num_float(rt_num_to_float(a) * rt_num_to_float(b));
}

rt_num rt_num_floordiv(rt_num a, rt_num b)
{
    if (NUM_INTS(a, b)) return rt_ifloordiv(num_p(a), num_p(b));
    return rt_num_float(rt_floordiv_f(rt_num_to_float(a), rt_num_to_float(b)));
}

rt_num rt_num_mod(rt_num a, rt_num b)
{
    if (NUM_INTS(a, b)) return rt_imod(num_p(a), num_p(b));
    return rt_num_float(rt_mod_f(rt_num_to_float(a), rt_num_to_float(b)));
}

rt_num rt_num_pow(rt_num a, rt_num b)
{
    if (NUM_INTS(a, b) && !num_neg(b)) return rt_ipow(num_p(a), num_p(b));
    return rt_num_float(rt_pow_f(rt_num_to_float(a), rt_num_to_float(b)));
}

rt_float rt_num_truediv(rt_num a, rt_num b)
{
    if (NUM_INTS(a, b)) return rt_itruediv(num_p(a), num_p(b));
    return rt_truediv(rt_num_to_float(a), rt_num_to_float(b));
}

rt_num rt_num_neg(rt_num a) { return a.tag == RT_NUM_FLOAT ? rt_num_float(-a.v.f) : rt_ineg(num_p(a)); }
rt_num rt_num_abs(rt_num a) { return a.tag == RT_NUM_FLOAT ? rt_num_float(fabs(a.v.f)) : rt_iabs(num_p(a)); }

static rt_pint num_bits(rt_num a, const char *op)
{
    if (a.tag == RT_NUM_FLOAT) {
        char msg[80];
        snprintf(msg, sizeof msg, "unsupported operand type(s) for %s: 'float'", op);
        rt_fail("TypeError", msg);
    }
    return num_p(a);
}

rt_num rt_num_and(rt_num a, rt_num b)
{
    rt_pint r = rt_iand(num_bits(a, "&"), num_bits(b, "&"));
    return a.tag == RT_NUM_BOOL && b.tag == RT_NUM_BOOL ? rt_num_bool(r.v.i != 0) : r;
}

rt_num rt_num_or(rt_num a, rt_num b)
{
    rt_pint r = rt_ior(num_bits(a, "|"), num_bits(b, "|"));
    return a.tag == RT_NUM_BOOL && b.tag == RT_NUM_BOOL ? rt_num_bool(r.v.i != 0) : r;
}

rt_num rt_num_xor(rt_num a, rt_num b)
{
    rt_pint r = rt_ixor(num_bits(a, "^"), num_bits(b, "^"));
    return a.tag == RT_NUM_BOOL && b.tag == RT_NUM_BOOL ? rt_num_bool(r.v.i != 0) : r;
}

rt_num rt_num_shl(rt_num a, rt_num b) { return rt_ishl(num_bits(a, "<<"), num_bits(b, "<<")); }
rt_num rt_num_shr(rt_num a, rt_num b) { return rt_ishr(num_bits(a, ">>"), num_bits(b, ">>")); }

int rt_num_cmp(rt_num a, rt_num b)
{
    if (a.tag != RT_NUM_FLOAT) {
        if (b.tag != RT_NUM_FLOAT) {
            if (a.tag != RT_T_BIG && b.tag != RT_T_BIG) return a.v.i < b.v.i ? -1 : a.v.i > b.v.i ? 1 : 0;
            return rt_big_cmp(a, b);
        }
        return a.tag == RT_T_BIG ? rt_big_cmp_f(a, b.v.f) : rt_cmp_if(a.v.i, b.v.f);
    }
    if (b.tag != RT_NUM_FLOAT) {
        if (b.tag == RT_T_BIG) { int c = rt_big_cmp_f(b, a.v.f); return c == 2 ? 2 : -c; }
        return rt_cmp_fi(a.v.f, b.v.i);
    }
    if (isnan(a.v.f) || isnan(b.v.f)) return 2;
    return a.v.f < b.v.f ? -1 : a.v.f > b.v.f ? 1 : 0;
}

rt_str rt_num_to_str(rt_num a)
{
    return a.tag == RT_NUM_FLOAT ? rt_float_to_str(a.v.f) : a.tag == RT_NUM_BOOL ? rt_bool_to_str(a.v.i != 0) : rt_pint_to_str(a);
}

rt_int rt_num_to_int(rt_num a)
{
    if (a.tag == RT_NUM_FLOAT) return rt_float_to_int(a.v.f);
    if (a.tag == RT_T_BIG) rt_big_index_fail(1);
    return a.v.i;
}

#include "rt_big.inc"
