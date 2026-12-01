#include <limits.h>
#include <stdlib.h>
#include "rational_dyn.h"


static int checked_add(long long a, long long b, long long *r)
{
    if (b > 0 && a > LLONG_MAX - b) return 1;
    if (b < 0 && a < LLONG_MIN - b) return 1;
    *r = a + b;
    return 0;
}


static int checked_sub(long long a, long long b, long long *r)
{
    if (b > 0 && a < LLONG_MIN + b) return 1;
    if (b < 0 && a > LLONG_MAX + b) return 1;
    *r = a - b;
    return 0;
}


static int checked_mul(long long a, long long b, long long *r)
{
    if (a > 0) {
        if (b > 0) { if (a > LLONG_MAX / b) return 1; }
        else { if (b < LLONG_MIN / a) return 1; }
    } else {
        if (b > 0) { if (a < LLONG_MIN / b) return 1; }
        else { if (a != 0 && b < LLONG_MAX / a) return 1; }
    }
    *r = a * b;
    return 0;
}


RationalStatus rational_gcd(long long a, long long b, long long *result)
{
    if (a == LLONG_MIN || b == LLONG_MIN)
        return RATIONAL_OVERFLOW;
    if (a < 0) a = -a;
    if (b < 0) b = -b;
    while (b != 0) {
        long long t = a % b;
        a = b;
        b = t;
    }
    *result = a;
    return RATIONAL_OK;
}


static RationalStatus reduce(long long a, long long b, long long *num, long long *den)
{
    long long g;
    RationalStatus status;


    if (b == 0) return RATIONAL_ZERO_DENOMINATOR;
    if (a == 0) {
        *num = 0;
        *den = 1;
        return RATIONAL_OK;
    }
    if (a == LLONG_MIN || b == LLONG_MIN) return RATIONAL_OVERFLOW;
    if (b < 0) { a = -a; b = -b; }


    status = rational_gcd(a, b, &g);
    if (status != RATIONAL_OK) return status;


    *num = a / g;
    *den = b / g;
    return RATIONAL_OK;
}


static Rational *fail(RationalStatus code, RationalStatus *status)
{
    *status = code;
    return NULL;
}


static Rational *allocate(long long numerator, long long denominator, RationalStatus *status)
{
    Rational *value = malloc(sizeof(Rational));


    if (value == NULL) return fail(RATIONAL_ALLOC_ERROR, status);
    value->numerator = numerator;
    value->denominator = denominator;
    *status = RATIONAL_OK;
    return value;
}


static Rational *make_reduced(long long a, long long b, RationalStatus *status)
{
    long long num, den;
    RationalStatus code = reduce(a, b, &num, &den);


    if (code != RATIONAL_OK) return fail(code, status);
    return allocate(num, den, status);
}


static RationalStatus reduce_pair(const Rational *left, const Rational *right,
                                  long long *xn, long long *xd, long long *yn, long long *yd)
{
    RationalStatus status = reduce(left->numerator, left->denominator, xn, xd);


    if (status != RATIONAL_OK) return status;
    return reduce(right->numerator, right->denominator, yn, yd);
}


Rational *rational_create(long long numerator, long long denominator, RationalStatus *status)
{
    return make_reduced(numerator, denominator, status);
}


Rational *rational_normalize(const Rational *value, RationalStatus *status)
{
    return make_reduced(value->numerator, value->denominator, status);
}


static Rational *add_or_subtract(const Rational *left, const Rational *right,
                                 int subtract, RationalStatus *status)
{
    long long xn, xd, yn, yd, g, kx, ky, t1, t2, rn, rd;
    RationalStatus code;


    code = reduce_pair(left, right, &xn, &xd, &yn, &yd);
    if (code != RATIONAL_OK) return fail(code, status);


    code = rational_gcd(xd, yd, &g);
    if (code != RATIONAL_OK) return fail(code, status);
    kx = xd / g;
    ky = yd / g;


    if (checked_mul(xn, ky, &t1)) return fail(RATIONAL_OVERFLOW, status);
    if (checked_mul(yn, kx, &t2)) return fail(RATIONAL_OVERFLOW, status);
    if (subtract) {
        if (checked_sub(t1, t2, &rn)) return fail(RATIONAL_OVERFLOW, status);
    } else {
        if (checked_add(t1, t2, &rn)) return fail(RATIONAL_OVERFLOW, status);
    }
    if (checked_mul(xd, ky, &rd)) return fail(RATIONAL_OVERFLOW, status);


    return make_reduced(rn, rd, status);
}


Rational *rational_add(const Rational *left, const Rational *right, RationalStatus *status)
{
    return add_or_subtract(left, right, 0, status);
}


Rational *rational_subtract(const Rational *left, const Rational *right, RationalStatus *status)
{
    return add_or_subtract(left, right, 1, status);
}


Rational *rational_multiply(const Rational *left, const Rational *right, RationalStatus *status)
{
    long long xn, xd, yn, yd, rn, rd;
    RationalStatus code;


    code = reduce_pair(left, right, &xn, &xd, &yn, &yd);
    if (code != RATIONAL_OK) return fail(code, status);


    if (checked_mul(xn, yn, &rn)) return fail(RATIONAL_OVERFLOW, status);
    if (checked_mul(xd, yd, &rd)) return fail(RATIONAL_OVERFLOW, status);
    return make_reduced(rn, rd, status);
}


Rational *rational_divide(const Rational *left, const Rational *right, RationalStatus *status)
{
    long long xn, xd, yn, yd, rn, rd;
    RationalStatus code;


    code = reduce_pair(left, right, &xn, &xd, &yn, &yd);
    if (code != RATIONAL_OK) return fail(code, status);


    if (yn == 0) return fail(RATIONAL_DIVISION_BY_ZERO, status);


    if (checked_mul(xn, yd, &rn)) return fail(RATIONAL_OVERFLOW, status);
    if (checked_mul(xd, yn, &rd)) return fail(RATIONAL_OVERFLOW, status);
    return make_reduced(rn, rd, status);
}


RationalStatus rational_compare(const Rational *left, const Rational *right, int *result)
{
    long long xn, xd, yn, yd, p, q;
    RationalStatus status;


    status = reduce_pair(left, right, &xn, &xd, &yn, &yd);
    if (status != RATIONAL_OK) return status;


    if (checked_mul(xn, yd, &p)) return RATIONAL_OVERFLOW;
    if (checked_mul(yn, xd, &q)) return RATIONAL_OVERFLOW;


    *result = (p < q) ? -1 : (p > q) ? 1 : 0;
    return RATIONAL_OK;
}


void rational_free(Rational *value)
{
    free(value);
}


const char *rational_status_message(RationalStatus status)
{
    switch (status) {
        case RATIONAL_OK: return "Операция выполнена успешно";
        case RATIONAL_ZERO_DENOMINATOR: return "Нулевой знаменатель";
        case RATIONAL_DIVISION_BY_ZERO: return "Деление на ноль";
        case RATIONAL_OVERFLOW: return "Переполнение";
        case RATIONAL_ALLOC_ERROR: return "Не удалось выделить память";
        default: return "Неизвестное состояние";
    }
}