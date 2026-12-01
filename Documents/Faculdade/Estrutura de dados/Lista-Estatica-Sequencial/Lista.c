#include "Lista.h"
#include <stdio.h>
#include <stdlib.h>

//Operacoes
void definir(Lista *l){ //cria a lista
    l->n = 0;
}

int vazia(Lista *l){ //verifica se esta vazia
    return(l->n == 0);
}

int cheia(Lista *l){ //verifica se esta cheia
    return(l->n == MAX);
}

int inserirInicio(Lista *l, tipoElem v){ //insere na lista no inicio
    if(cheia(l)){
        printf("Lista cheia!\n");
        return 0;
    }
    for(int i = l->n; i > 0; i--){
        l->info[i] = l->info[i-1];
    }
    l->info[0] = v;
    l->n++;
    return 1;
}

int inserirFinal(Lista *l, tipoElem v){ //insere na lista no final
    if(cheia(l)){
        printf("Lista cheia!\n");
        return 0;
    }
    l->info[l->n] = v;
    l->n++;
    return 1;
}

int inserirOrdenado(Lista *l, tipoElem v){ //insere na lista em ordem
    if(cheia(l)){
        printf("Lista cheia!\n");
        return 0;
    }
    if(vazia(l)){
        inserirInicio(l, v);
        return 1;
    }
    for(int i = 0; i < l->n; i++){
        if(v.chave < l->info[i].chave){
            for(int j = l->n; j > i; j--){
                l->info[j] = l->info[j-1];
            }
            l->info[i] = v;
            l->n++;
            return 1;
        }
    }
    inserirFinal(l,v);
    return 1;
}

int removerInicio(Lista *l){ //remove do inicio
    if(vazia(l)){
        return 0;
    }
    for(int i = 0; i < l->n; i++){
        l->info[i] = l->info[i+1];
    }
    l->n--;
    return 1;
}

int removerFinal(Lista *l){ //remove do final
    if(vazia(l)){
        return 0;
    }
    l->n--;
    return 1;
}

int removerElem(Lista *l, int chave){ //remove um elemento da lista
    if(vazia(l)){
        printf("Lista vazia.\n");
        return 0;
    }
    for(int i = 0; i < l->n; i++){
        if(l->info[i].chave == chave){
            for(int j = i; j < l->n; j++){
                l->info[j] = l->info[j+1];
            }
            l->n--;
            return 1;
        }
    }
    return 0;
}

int buscar(Lista *l, int chave){ //retornar T ou F dependendo de achar um valor na lista ou nao
    if(vazia(l)){
        printf("Lista vazia.\n");        
        return 0;
    }
    for(int i = 0; i < l->n; i++){
        if(l->info[i].chave == chave){
            return 1; // encontrou
        }
    }
    return 0; // saiu do loop sem encontra
}

void exibir(Lista *l){ //exibe a lista
    if(vazia(l)){
        printf("Lista vazia.\n");
        return;
    }
    for(int i = 0; i < l->n; i++){
        printf("Elemento %i:\n", i);
        printf("Chave: %i   Nome: %s\n", l->info[i].chave, l->info[i].nome);
    }
}

void exibirRecursivamente(Lista *l, int cont){ //exibe a lista usando recursividade
    if(vazia(l)){
        printf("Lista vazia.\n");
        return;
    }
    printf("Elemento %i:\n", cont);
    printf("Chave: %i   Nome: %s\n", l->info[cont].chave, l->info[cont].nome);
    cont++;
    if(cont < l->n){
        return(exibirRecursivamente(l, cont));
    }
    return;
}

void exibirInversa(Lista *l, int cont){ //exibe a lista inversa usando recursividade
    if(vazia(l)){
        printf("Lista vazia.\n");
        return;
    }
    if(cont >= l->n){
        return;
    }

    exibirInversa(l, cont + 1);
    printf("Elemento %i:\n", cont);
    printf("Chave: %i   Nome: %s\n", l->info[cont].chave, l->info[cont].nome);
}

int tamanho(Lista *l){ //tamanho da lista
    return l->n;
}

int tamanhoRecursivo(Lista *l){ //tamanho da lista atras de recurssao
    return l->n;
}

int buscarRecursivamente(Lista *l, int chave, int cont){ //retornar T ou F dependendo de achar um valor na lista ou nao atraves de recursao
    if(vazia(l)){
        printf("Lista vazia.\n");
        return 0;
    }
    if(chave == l->info[cont].chave){
        return 1;
    }
    if(cont == l->n){
        return 0;
    }
    if(chave != l->info[cont].chave){
        return(buscarRecursivamente(l, chave, cont + 1));
    }
    return 0;
}

int maioresQueX(Lista *l, int x){ //Quantidade de Numeros maiores que X
    int cont = 0;
    for(int i = 0; i < l->n; i++){
        if(l->info[i].chave > x){
            cont++;
        }
    }
    return cont;
}

int maioresQueXRecursivamente(Lista *l, int x, int cont, int cont2){ //Quantidade de Numeros maiores que X atraves de recurssao
    if(cont >= l->n){
        return cont2;
    }
    if(l->info[cont].chave > x){
        cont2++;
    }
    if(cont < l->n){
        return(maioresQueXRecursivamente(l, x, cont+1, cont2));
    }
    return 0;
}

void destruir(Lista *l){ //esvazia a lista
    l->n = 0;
}