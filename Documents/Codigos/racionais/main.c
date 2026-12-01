#include "racionais.h"
#include <stdio.h>

int main(void){
    Racional R1;
    Racional R2;
    Racional R3;
    int n, d;

    printf("Numerador R1: ");
    scanf("%d", &n);
    printf("Denominador R1: ");
    scanf("%d", &d);
    R1 = Define(n, d);

    printf("Numerador R2: ");
    scanf("%d", &n);
    printf("Denominador R2: ");
    scanf("%d", &d);
    R2 = Define(n, d);

    R3 = Soma(R1, R2);
    printf("Soma: %i/%i\n", R3.Num, R3.Den);
    R3 = Multiplica(R1, R2);
    printf("Multiplicacao: %d/%d\n", R3.Num, R3.Den);
    printf("Iguais: ");
    if(TestaIgualdade(R1, R2)){
        printf("Sim\n");
    }else{
        printf("Nao\n");
    }
}