/* main.c исследование матриц 3x3 над полем Zp (p = 7, малое) */
/*
 *
 *
 * Задание: Найдите блоки TODO и выполните все подзадачи.
 * За пределами TODO исправлений не должно потребоваться.
 *
 *
 * Запуск в командной строке: ./program 1 2 3 4 5 6 7 8 9
 * где program (program.exe) это имя вашего исполняемого файла
 * Принимаются 9 элементов матрицы D.
 *
 *
 *
 * */

#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <limits.h>

#define P 7                     /* поле: Z7 */
#define ITERATIONS 100          /* сколько раз возводить матрицу в степень в основном задании */

typedef struct {
    int m[3][3];
} Mat3;

/* Таблица с прямой адресацией для обратных элементов:
   inv_table[a] = a^-1 mod P, или -1, если обратного нет. */
static int inv_table[P];

/* перевод любого целого числа в диапазон 0..P-1 */
static int modp(int x) {
    x %= P;
    if (x < 0) x += P;
    return x;
}

/* Заполняет таблицу с прямой адресацией для всех вычетов по модулю P. С её помощью можно быстро найти
   обратный элемент к x через inv_table[x]  */
static void build_inverse_table(void) {
    inv_table[0] = -1;                       /* у 0 обратного нет */
    for (int a = 1; a < P; ++a) {
        inv_table[a] = -1; //TODO: уберите эту строку и сделайте заполните таблицы обратных элементов
    }
}

static int equal(Mat3 A, Mat3 B) {
    return 1; //TODO: реализовать сравнение матриц, 1 -- они равны, 0 -- они не равны
}

/* Определитель матрицы 3x3 по модулю P. */
static int det3(Mat3 A) {
    int a = A.m[0][0], b = A.m[0][1], c = A.m[0][2];
    int d = A.m[1][0], e = A.m[1][1], f = A.m[1][2];
    int g = A.m[2][0], h = A.m[2][1], i = A.m[2][2];
    int det = a * e * i; //TODO: замените формулу на правильную
    return modp(det);
}

/* Произведение двух матриц 3x3 по модулю P. */
static Mat3 mul3(Mat3 A, Mat3 B) {
    Mat3 C;
    for (int i = 0; i < 3; ++i) {
        for (int j = 0; j < 3; ++j) {
            int s = 0;
            for (int k = 0; k < 3; ++k)
                s += 0; //TODO: прибавьте к сумме то, что тут следует прибавить
            C.m[i][j] = modp(s);
        }
    }
    return C;
}

/* Обратная к A по модулю P (вызывающий должен гарантировать det(A) != 0):
   A^-1 = (1/det(A)) * adj(A), с использованием глобальной таблицы обратных элементов. */
static Mat3 mat_inverse(Mat3 A) {
    int a = A.m[0][0], b = A.m[0][1], c = A.m[0][2];
    int d = A.m[1][0], e = A.m[1][1], f = A.m[1][2];
    int g = A.m[2][0], h = A.m[2][1], i = A.m[2][2];

    Mat3 adj = {{
        { modp( e*i - f*h), modp(-(b*i - c*h)), 0 }, //TODO: замените нули, дозаполните таблицу для транспонированной матрицы алгебраических дополнений
        { 0, 0, 0 },
        { 0, 0, 0 }
    }};

    int s = inv_table[det3(A)];              /* 1 / det(A) - делим на Определитель */
    Mat3 R;
    for (int r = 0; r < 3; ++r)
        for (int col = 0; col < 3; ++col)
            R.m[r][col] = modp(s * adj.m[r][col]);
    return R;
}

static void print_mat(const char *name, const Mat3 *A) {
    printf("%s =\n", name);
    for (int i = 0; i < 3; ++i)
        printf("  [ %2d %2d %2d ]\n", A->m[i][0], A->m[i][1], A->m[i][2]);
    printf("\n");
}

/* Разобрать одно целое число из строки.
   Возвращает 1 при успехе, 0 при ошибке (не число, хвост, переполнение). */
static int parse_int(const char *s, int *out) {
    char *end;
    errno = 0;
    long v = strtol(s, &end, 10);
    if (errno != 0 || end == s || *end != '\0') return 0;
    if (v < INT_MIN || v > INT_MAX) return 0;
    *out = (int)v;
    return 1;
}

/* Заполнить матрицу 3x3 из argv[1..9] (по строкам).
   Возвращает 1 при успехе, 0 при ошибке (печатает диагностику в stderr). */
static int input_mat_argv(int argc, char **argv, Mat3 *A) {
    if (argc != 10) {
        fprintf(stderr,
                "usage: %s a00 a01 a02 a10 a11 a12 a20 a21 a22\n",
                argv[0]);
        return 0;
    }
    for (int i = 0; i < 3; ++i) {
        for (int j = 0; j < 3; ++j) {
            int v;
            const char *s = argv[1 + 3 * i + j];
            if (!parse_int(s, &v)) {
                fprintf(stderr,
                        "error: bad integer '%s' for D[%d][%d]\n",
                        s, i, j);
                return 0;
            }
            A->m[i][j] = modp(v);
        }
    }
    return 1;
}

int main(int argc, char ** argv) {
    build_inverse_table();

    printf("=== Матрицы над Z%d ===\n\n", P);

    printf("Таблица обратных (a -> a^-1 mod %d):\n", P);
    for (int a = 0; a < P; ++a) {
        if (inv_table[a] < 0)
            printf("  %2d ->  (нет обратного элемента)\n", a);
        else
            printf("  %2d -> %2d\n", a, inv_table[a]);
    }
    printf("\n");

    // Примеры матриц 3x3 над Z7
    Mat3 A = {{ {1, 2, 3},
                {0, 1, 4},
                {2, 3, 0} }};

    Mat3 B = {{ {2, 0, 1},
                {1, 3, 2},
                {0, 1, 1} }};

    Mat3 S = {{ {1, 2, 3},
                {2, 4, 6},
                {1, 1, 0} }};

    Mat3 R = {{ {1, 2, 3},
                {2, 4, 6},
                {3, 6, 2} }};   /* 3*(1,2,3) = (3,6,9) = (3,6,2) mod 7 */

    print_mat("A", &A);
    print_mat("B", &B);
    print_mat("S (вырождена)", &S);
    print_mat("R (вырождена)", &R);

    printf("det(A) = %d\n", det3(A));
    printf("det(B) = %d\n", det3(B));
    printf("det(S) = %d\n", det3(S));
    printf("det(R) = %d\n", det3(R));

    Mat3 C = mul3(A, B);
    print_mat("C = A*B", &C);

    int dC = det3(C);
    printf("det(C)      = %d\n", dC);
    printf("det(A)*det(B) mod %d = %d  ->  мультипликативность %s\n\n",
           P, modp(det3(A) * det3(B)),
           (dC == modp(det3(A) * det3(B))) ? "выполняется" : "НАРУШЕНА");

    /* Проверка обратной матрицы A. */
    if (det3(A) != 0) {
        Mat3 Ainv = mat_inverse(A);
        print_mat("A^-1", &Ainv);

        Mat3 I = mul3(A, Ainv);
        print_mat("A * A^-1", &I);
    } else {
        printf("A вырождена, обратной не существует.\n");
    }

    Mat3 D;
    if (!input_mat_argv(argc, argv, &D)) {
        return 1;
    }

    printf("--- Матрица D из argv ---\n");
    print_mat("D", &D);

    int dD = det3(D);
    printf("det(D) = %d \n", dD);

    if (dD != 0) {
        Mat3 Dinv = mat_inverse(D);
        print_mat("D^-1", &Dinv);

        Mat3 DI = mul3(D, Dinv);
        print_mat("D * D^-1", &DI);
    } else {
        printf("D вырождена, обратной не существует.\n");
    }

    // TODO: основное задание. Возводите матрицу D в степени от 1 до ITERATIONS. Сохраняйте предыдущие матрицы.
    // сравнивайте каждую новую матрицу со всеми предыдущими, пока не будет обнаружено повторение (используйте функцию equal)
    // остановитесь и выведите все матрицы из цикла, как только будет обнаружено повторение.
    // сообщите, если повторений не возникло.
    return 0;
}
