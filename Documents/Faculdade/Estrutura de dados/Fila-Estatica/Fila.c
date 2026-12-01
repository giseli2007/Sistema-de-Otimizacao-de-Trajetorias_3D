#include "Fila.h"
#include <stdlib.h>
#include <stdio.h>


//operacoes
void definir(Fila *f){
    f->fim = 0;
    f->inicio = 0;
}

void destruir(Fila *f){
    definir(f);
}

int vazia(Fila *f){
    return (f->inicio == f->fim);
}

int cheia(Fila *f){
    return ((f->fim + 1)%MAX == f->inicio);
}

int enfileirar(Fila *f, tipoElem v){ //inserir
    
}

int desenfileirar(Fila *f){ //remover
   
}

int tamanho(Fila *f){
    if(vazia(f)){
        return 0;
    }
    if(f->inicio < f->fim){
        return (f->fim - f->inicio);
    }
    return (MAX - f->inicio + f->fim);
}
