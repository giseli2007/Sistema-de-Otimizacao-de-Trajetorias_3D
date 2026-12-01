#include "Fila.h"
#include <stdlib.h>
#include <stdio.h>


//operacoes
void definir(Fila *f){
    f->fim = NULL;
    f->inicio = NULL;
}

void destruir(Fila *f){
    no *aux;
    aux = f->inicio;
    while(aux){
        f->inicio = aux->prox;
        free(aux);
        aux = f->inicio;
    }
    definir(f);
}

int vazia(Fila *f){
    return (f->inicio == NULL);
}

int enfileirar(Fila *f, elem v){ //inserir
    no *aux;
    aux = (no *) malloc(sizeof(no));
    if(aux == NULL){
        return 0;
    }
    aux->info = v;
    aux->prox = NULL;
    if(vazia(f)){
        f->inicio = aux;
    }else{
        f->fim->prox = aux;
    }
    f->fim = aux;
    return 1;
}

int desenfileirar(Fila *f){ //remover
    no *aux;
    if(vazia(f)){
        return 0;
    }
    aux = f->inicio;
    f->inicio = aux->prox;
    free(aux);
    if(!f->inicio){
        f->fim = NULL;
    }
    return 1;
}

int tamanho(Fila *f){
    
}
