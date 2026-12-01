#include "Lista.h"
#include <stdio.h>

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

int removerInicio(Lista *l){ //remove do inicio
    if(vazia(l)){
        printf("Lista vazia.\n");
        return 0;
    }

    int aux = l->inicio;
    l->inicio = l->A[l->inicio].prox;
    l->A[aux].prox = l->dispo;
    l->dispo = aux;
    return 1;
}

int removerFinal(Lista *l){ //remove do final
    if(vazia(l)){
        printf("Lista vazia.\n");
        return 0;
    }

    int i, aux;
    for(i = l->inicio; l->A[i].prox != -1; i = l->A[i].prox){
        aux = i;
    }

    l->A[aux].prox = l->A[i].prox;
    l->A[i].prox = l->dispo;
    l->dispo = i;
}

int removerElem(Lista *l, int chave){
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
    if(vazia(l)){
        printf("Lista vazia.\n");
        return 0;
    }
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

void exibir (Lista *l){
    if(vazia(l)){
        printf("Lista vazia!\n");
    }else{
        int i;
        for(i = l->inicio; i != -1; i = l->A[i].prox){
            printf("Elemento %d:\n", i);
            printf("Chave: %d   Nome: %s\n", l->A[i].info.chave, l->A[i].info.nome);
        }
    }
}

void exibirRecursivamente(Lista *l, int cont){ //exibe a lista usando recursividade
    int i;
    if(l->A[i].prox == -1){
        return;
    }
    /*if(vazia(l)){
        printf("Lista vazia.\n");
    }else{
        if(cont != -1){
            printf("Elemento %d:\n", cont);
            printf("Chave: %d   Nome: %s\n", l->A[cont].info.chave, l->A[cont].info.nome);
            return(exibirRecursivamente(l, l->A[cont].prox));
        }
    }*/
}

void exibirInversa(Lista *l, int cont){ //exibe a lista inversa usando recursividade
    if(vazia(l)){
        printf("Lista vazia.\n");
    }else{
        if(cont != -1){
            exibirInversa(l, l->A[cont].prox);
            printf("Elemento %d:\n", cont);
            printf("Chave: %d   Nome: %s\n", l->A[cont].info.chave, l->A[cont].info.nome);
        }
    }
}

int tamanho(Lista *l){
    int cont = 0, i = l->inicio;
    while(i != -1){
        cont++;
        i = l->A[i].prox;
    }
    return cont;
}

int tamanhoRecursivo(Lista *l, int cont, int cont2){ //retorna o tamanho da lista recursivamente
    if(cont == -1){
        return cont2;
    }

    return tamanhoRecursivo(l, l->A[cont].prox, cont2 + 1);
}

int buscarRecursivamente(Lista *l, int chave, int cont){ //retornar T ou F dependendo de achar um valor na lista ou nao atraves de recursao
    if(cont == -1){
        return 0;
    }
    if(l->A[cont].info.chave == chave){
        return 1;
    }

    return buscarRecursivamente(l, chave, l->A[cont].prox);
}

int maioresQueX(Lista *l, int x){ //retorna a quantidade de numeros maiores que x
    int i;
    int cont = 0;
    for(i = l->inicio; i != -1; i = l->A[i].prox){
        if(l->A[i].info.chave > x){
            cont++;
        }
    }
    return cont;
}

int maioresQueXRecursivamente(Lista *l, int x, int cont, int cont2){ //retorna aquantidade de numeros maiores que usando recursividade
    if(cont == -1){
        return cont2;
    }
    if(l->A[cont].info.chave > x){
        cont2++;
    }
    return maioresQueXRecursivamente(l, x, l->A[cont].prox, cont2);
}

void destruir(Lista *l){
    definir(l);
}