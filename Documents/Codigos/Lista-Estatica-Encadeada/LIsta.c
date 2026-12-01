#include "Lista.h"

void definir (Lista *l){
    int i;
    l->inicio = -1;
    l->dispo = 0;
    for(i = 0; i < MAX - 1; i++){
        l->A[i].prox = i+1;
    }
    l->A[i].prox = -1;
}

int cheia (Lista *l){
    return(l->dispo == -1);
}

int vazia (Lista *l){
    return(l->inicio == -1);
}

void esvaziar (Lista *l){
    definir(l);
}

void exibir (Lista *l){
    if(vazia(l)){
        printf("Lista vazia!\n");
    }else{
        int i;
        for(i = l->inicio; i != -1; i = l->A[i].prox){
            printf("%d ", l->A[i].info.chave);
        }
    }
}

int inserirInicio(Lista *l, tipoElem v){
    if(cheia(l)){
        printf("Lista cheia!\n");
        return 0;
    }
    int i,j;
    j = l->dispo;
    l->dispo = l->A[j].prox;
    l->A[j].info = v;
    l->A[j].prox = l->inicio;
    l->inicio = j;
    return 1;
}

int inserirFinal(Lista *l, tipoElem v){
    if(cheia(l)){
        printf("Lista cheia!\n");
        return 0;
    }
    if(vazia(l)){
        return (inserirInicio(l,v));
    }

    int j, i;
    i = l->inicio;

    while(l->A[i].prox != -1){
        i = l->A[i].prox;
    }

    j = l->dispo;
    l->dispo = l->A[j].prox;
    l->A[j].info = v;
    l->A[j].prox = -1;
    l->A[i].prox = j;
    return 1;
}

int inserirOrdenado(Lista *l, tipoElem v){
   if(cheia(l)){
        printf("Lista cheia!\n");
        return 0;
    }
    if(vazia(l)){
        return (inserirInicio(l,v));
    }

    int j, i, ant = -1;

    for(i = l->inicio; i != -1 && l->A[i].info.chave < v.chave; i = l->A[i].prox){
        ant = i;
    }

    if(ant == -1){
        return(inserirInicio(l, v));
    }

    j = l->dispo;
    l->dispo = l->A[j].prox;
    l->A[j].info = v;
    l->A[j].prox = i;
    l->A[ant].prox = j;
    return 1;
}

int remover(Lista *l, int chave){
   if(vazia(l)){
        printf("Lista vazia!\n");
        return 0;
    }

    int ant, i;
    ant = -1;
    i = l->inicio;

    while(i != -1 && l->A[i].info.chave != chave){
        ant = i;
        i = l->A[i].prox;
    }

    if(ant == -1){ //remove inicio
        l->inicio = l->A[i].prox;
    }else{
        l->A[ant].prox = l->A[i].prox;
    }

    l->A[i].prox = l->dispo;
    l->dispo = i;
    return 1;
}

int buscar(Lista *l, int chave){
    int i;
    i = l->inicio;
    while(i != -1 && l->A[i].info.chave != chave){
        i = l->A[i].prox;
    }

    if(i == -1){
        return 0;
    }
    return 1;
}

int busca_binaria(Lista *l, int chave){
    
}