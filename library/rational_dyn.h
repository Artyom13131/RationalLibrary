#ifndef RATIONAL_DYN_H
#define RATIONAL_DYN_H


typedef struct {
    long long numerator;
    long long denominator;
} Rational;


typedef enum {
    RATIONAL_OK = 0,
    RATIONAL_ZERO_DENOMINATOR,
    RATIONAL_DIVISION_BY_ZERO,
    RATIONAL_OVERFLOW,
    RATIONAL_ALLOC_ERROR
} RationalStatus;


Rational *rational_create(long long numerator, long long denominator, RationalStatus *status);
Rational *rational_normalize(const Rational *value, RationalStatus *status);
RationalStatus rational_gcd(long long a, long long b, long long *result);
Rational *rational_add(const Rational *left, const Rational *right, RationalStatus *status);
Rational *rational_subtract(const Rational *left, const Rational *right, RationalStatus *status);
Rational *rational_multiply(const Rational *left, const Rational *right, RationalStatus *status);
Rational *rational_divide(const Rational *left, const Rational *right, RationalStatus *status);
RationalStatus rational_compare(const Rational *left, const Rational *right, int *result);
void rational_free(Rational *value);
const char *rational_status_message(RationalStatus status);


#endif