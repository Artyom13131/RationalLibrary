#include <stdio.h>
#include "rational_dyn.h"


typedef enum {
    MSG_MENU,
    MSG_PROMPT,
    MSG_BAD_FORMAT,
    MSG_BAD_CHOICE,
    MSG_NO_ITEM,
    MSG_RESULT,
    MSG_COMPARE,
    MSG_ERROR
} Message;


typedef enum {
    READ_OK,
    READ_EOF,
    READ_BAD_FORMAT,
    READ_BAD_VALUE
} ReadStatus;


static void show(Message message, int number, const Rational *value, RationalStatus status)
{
    switch (message) {
        case MSG_MENU:
            printf("\n1 - сложение\n2 - вычитание\n3 - умножение\n");
            printf("4 - деление\n5 - сравнение\n0 - выход\nВыбор: ");
            break;
        case MSG_PROMPT:
            printf("Число %d. Введите числитель и знаменатель через пробел: ", number);
            break;
        case MSG_BAD_FORMAT:
            printf("Ошибка: нужно ввести ровно два целых числа.\n");
            break;
        case MSG_BAD_CHOICE:
            printf("Ошибка: введите номер пункта меню.\n");
            break;
        case MSG_NO_ITEM:
            printf("Нет такого пункта меню.\n");
            break;
        case MSG_RESULT:
            printf("Результат: %lld/%lld\n", value->numerator, value->denominator);
            break;
        case MSG_COMPARE:
            if (number < 0) printf("Первое число меньше второго.\n");
            else if (number > 0) printf("Первое число больше второго.\n");
            else printf("Числа равны.\n");
            break;
        case MSG_ERROR:
            printf("Ошибка: %s.\n", rational_status_message(status));
            break;
    }
}


static int clear_input(void)
{
    int c;
    while ((c = getchar()) != '\n') {
        if (c == EOF) return 0;
    }
    return 1;
}


static ReadStatus read_rational(int number, Rational **value, RationalStatus *status)
{
    char line[100];
    long long n, d;
    int pos = 0;


    show(MSG_PROMPT, number, NULL, RATIONAL_OK);
    if (fgets(line, sizeof(line), stdin) == NULL) return READ_EOF;


    if (sscanf(line, "%lld %lld %n", &n, &d, &pos) != 2 || line[pos] != '\0')
        return READ_BAD_FORMAT;


    *value = rational_create(n, d, status);
    if (*value == NULL) return READ_BAD_VALUE;
    return READ_OK;
}


int main(void)
{
    int choice;


    for (;;) {
        Rational *left = NULL;
        Rational *right = NULL;
        Rational *result = NULL;
        RationalStatus status = RATIONAL_OK;
        ReadStatus input;
        int cmp = 0;


        show(MSG_MENU, 0, NULL, RATIONAL_OK);


        if (scanf("%d", &choice) != 1) {
            show(MSG_BAD_CHOICE, 0, NULL, RATIONAL_OK);
            if (!clear_input()) break;
            continue;
        }
        clear_input();


        if (choice == 0) break;
        if (choice < 1 || choice > 5) {
            show(MSG_NO_ITEM, 0, NULL, RATIONAL_OK);
            continue;
        }


        input = read_rational(1, &left, &status);
        if (input == READ_OK) input = read_rational(2, &right, &status);


        if (input != READ_OK) {
            if (input == READ_BAD_FORMAT) show(MSG_BAD_FORMAT, 0, NULL, RATIONAL_OK);
            if (input == READ_BAD_VALUE) show(MSG_ERROR, 0, NULL, status);
            rational_free(left);
            continue;
        }


        switch (choice) {
            case 1: result = rational_add(left, right, &status); break;
            case 2: result = rational_subtract(left, right, &status); break;
            case 3: result = rational_multiply(left, right, &status); break;
            case 4: result = rational_divide(left, right, &status); break;
            default: status = rational_compare(left, right, &cmp); break;
        }


        if (status != RATIONAL_OK) show(MSG_ERROR, 0, NULL, status);
        else if (choice == 5) show(MSG_COMPARE, cmp, NULL, status);
        else show(MSG_RESULT, 0, result, status);


        rational_free(left);
        rational_free(right);
        rational_free(result);
    }
    return 0;
}