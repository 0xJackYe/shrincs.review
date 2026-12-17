#include <goldilocks/point_448.h>
#include <stdio.h>

int main(void) {
    goldilocks_448_scalar_p two, inverse, product;
    goldilocks_448_scalar_set_unsigned(two, 2);
    if (!goldilocks_successful(goldilocks_448_scalar_invert(inverse, two))) {
        puts("scalar_invert unexpectedly rejected nonzero input");
        return 2;
    }
    goldilocks_448_scalar_mul(product, two, inverse);
    printf("two_times_inverse_is_one=%d\n",
           goldilocks_448_scalar_eq(product, goldilocks_448_scalar_one));
    return goldilocks_448_scalar_eq(product, goldilocks_448_scalar_one) ? 0 : 1;
}
