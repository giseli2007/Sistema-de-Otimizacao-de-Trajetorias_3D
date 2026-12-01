#include "Lista.h"
#include <stdlib.h>
#include <stdio.h>

void definir(Lista *l){ //cria a lista
    l->head = NULL;
}

int vazia(Lista *l){ //verifica se esta vazia
    return(l->head == NULL);
}

int cheia(Lista *l){ //verifica se esta cheia
    return 0;
}

int inserirInicio(Lista *l, tipoElem v){ //insere na lista no inicio
    no *aux;
    //cria o no
    aux = (no *) malloc(sizeof(no));
    if(aux == NULL){
        return 0;
    }

    //aux recebe v, aponta para a posicao onde o comeco da lista esta e entao se torna o comeco
    aux->info = v; 
    aux->prox = l->head;
    l->head = aux;

    return 1;
}

int inserirFinal(Lista *l, tipoElem v){ //insere na lista no final
    if(vazia(l)){
        return inserirInicio(l, v);
    }

    no *aux;
    no *ant;
    aux = l->head; //aux esta na cabeca da lista

    //aux percorre a lista ate o final e ant guarda o ultimo no 
    while(aux != NULL){
        ant = aux;
        aux = aux->prox;
    }

    //cria o no;
    aux = (no *) malloc(sizeof(no)); 
    if(aux == NULL){
        return 0;
    }

    //aux recebe v, aponta pro fim e a ultima posicao da lista (ant) aponta para aux
    aux->info = v;
    aux->prox = NULL;
    ant->prox = aux;
    
    return 1;
}

int inserirOrdenado(Lista *l, tipoElem v){ //insere na lista em ordem
    // se estiver vazia ou o elemento novo e o menor da lista
    if(vazia(l) || v.chave < l->head->info.chave){
        return inserirInicio(l, v);
    }

    no *aux = l->head;
    no *ant;
    //Percorre a lista ate o fim ou caso ache um elemento maior que o novo
    while(aux != NULL && v.chave > aux->info.chave ){
        ant = aux;
        aux = aux->prox;
    }

    no *aux2 = aux2 = (no *) malloc(sizeof(no));
    if(aux2 == NULL){
        return 0;
    }

    //aux2 recebe v, aux2 aponta para aux, ant aponta para aux2. Com isso aux2 foi inserido entre ant e aux. 
    aux2->info = v;
    aux2->prox = aux;
    ant->prox = aux2;

    return 1;
}

int removerInicio(Lista *l){ //remove do inicio
    if(vazia(l)){
        return 0;
    }
    
    //aux aponta pra cabeca, a cabeca vira o proximo
    no *aux;
    aux = l->head;
    l->head = aux->prox;

    free(aux);
    return 1;
}

int removerFinal(Lista *l){ //remove do final
    if(vazia(l)){
        return 0;
    }

    no *aux = l->head;
    no *ant = NULL;

    while(aux->prox != NULL){ //percorre a lista
        ant = aux;
        aux = aux->prox;
    }

    if(ant != NULL){ //caso a lista tenha mais de 1 elemento
        ant->prox = NULL;
    }else{ //caso o final seja o inicio da lista
        l->head = NULL;
    }

    free(aux);
    return 1;
}

int removerElem(Lista *l, int chave){ //remove um elemento da lista
    if(vazia(l)){
        printf("Lista vazia.\n");
        return 0;
    }

    no *aux = l->head;
    no *ant = NULL;

    //percorre a lista ate o fim ou caso ache a chave que deve ser removida
    while(aux != NULL && aux->info.chave != chave){
        ant = aux;
        aux = aux->prox;
    }

    //caso n ache a chave
    if(aux == NULL){
        return 0;
    }

    //caso a chave esteja no inicio
    if(ant == NULL){
        return removerInicio(l);
    }

    //ant aponta pro que esta na frente de aux, aux eh liberado
    ant->prox = aux->prox;
    free(aux);
    return 1;
}

int buscar(Lista *l, int chave){ //retornar T ou F dependendo de achar um valor na lista ou nao
    if(vazia(l)){
        printf("Lista vazia.\n");
        return 0;
    }

    //percorre a lista ate o fim ou ate achar a chave certa
    no *aux = l->head;
    while(aux != NULL && aux->info.chave != chave){
        aux = aux->prox;
    }

    //se nao encontrar
    if(aux == NULL){
        return 0;
    }

    //se encontrar
    return 1;    
}

void exibir(Lista *l){ //exibe a lista
    if(vazia(l)){
        printf("Lista vazia!\n");
        return;
    }

    int i = 0;
    no *aux = l->head;
    while(aux != NULL){
        printf("Elemento %d:\n", i);
        printf("Chave: %d   Nome: %s\n", aux->info.chave, aux->info.nome);
        i++;
        aux = aux->prox;
    }
}

void exibirRecursivamente(Lista *l){ //exibe a lista usando recursividade
    if(vazia(l)){
        return;
    }

    printf("Chave: %d   Nome: %s\n", l->head->info.chave, l->head->info.nome);
    Lista l2;
    l2.head = l->head->prox;
    exibirRecursivamente(&l2);
    return;
}

void exibirInversa(Lista *l){ //exibe a lista inversa usando recursividade
    if(vazia(l)){
        return;
    }

    Lista l2;
    l2.head = l->head->prox;
    exibirRecursivamente(&l2);
    printf("Chave: %d   Nome: %s\n", l->head->info.chave, l->head->info.nome);
    return;
}

int tamanho(Lista *l){ //retorna o tamaho da lista
    int i = 0;
    no *aux = l->head;
    while(aux != NULL){
        i++;
        aux = aux->prox;
    }
    return i;
}

int tamanhoRecursivo(Lista *l){ //retorna o tamanho da lista recursivamente
    if(l->head == NULL){
        return 0;
    }
    
    Lista l2;
    l2.head = l->head->prox;
    int i = tamanhoRecursivo(&l2);
    return i+1;
}

int buscarRecursivamente(Lista *l, int chave){ //retornar T ou F dependendo de achar um valor na lista ou nao atraves de recursao
    if(l->head == NULL){
        return 0;
    }
    if(l->head->info.chave == chave){
        return 1;
    }

    Lista l2;
    l2.head = l->head->prox;
    return buscarRecursivamente(&l2, chave);
}

int maioresQueX(Lista *l, int x){ //retorna a quantidade de numeros maiores que x
    int cont = 0;
    no *aux = l->head;
    while(aux != NULL){
        if(aux->info.chave > x){
            cont++;
        }
        aux = aux->prox;
    }
    return cont;
}

int maioresQueXRecursivamente(Lista *l, int x){ //retorna aquantidade de numeros maiores que usando recursividade
    if(l->head == NULL){
        return 0;
    }
    Lista l2;
    l2.head = l->head->prox;
    int cont = maioresQueXRecursivamente(&l2, x);
    if(l->head->info.chave > x){
        return cont + 1;
    }else{ 
        return cont;
    }
}

void destruir(Lista *l){ //esvazia a lista
    no *aux;
    no *ant;
    aux = l->head;
    while(aux != NULL){
        ant = aux;
        aux = aux->prox;
        free(ant);
    }

    l->head = NULL;
}

void reverter(Lista *l){
    if(vazia(l)){
        printf("Lista vazia.\n");
        return 0;
    }
    if(!l->head->prox){
        return 0;
    }
    no *aux = l->head;
    no *ant = NULL;
    l->head = l->head->prox;
    while(l->head != NULL){
        aux->prox = ant;
        ant = aux;
        aux = l->head;
        l->head = l->head->prox;
    }
    aux->prox = ant;
    l->head = aux;

    /*no *aux = l->head;
    no *ant = NULL;
    no *ant2 = NULL;
    while(aux->prox != NULL){
        ant2 = ant;
        ant = aux;
        aux = aux->prox;

        ant->prox = ant2;
        l->head = aux;
    }
    aux->prox = ant;
    l->head = aux;*/
}

void imparPar(Lista *l, Lista *i, Lista *p){
    no *auxI = i->head;
    no *auxP = p->head;

    while(l->head != NULL){
        if(l->head->info.chave % 2){
            if(!i->head){
                i->head = l->head;
                auxI = i->head;
            }else{
                auxI->prox = l->head;
                auxI = l->head;
            }
        }else{
            if(!p->head){
                p->head = l->head;
                auxP = l->head;
            }else{
                auxP->prox = l->head;
                auxP = l->head;
            }
        }
    }
}

void maior_menor(Lista *l){
    if(vazia(l)){
        printf("Lista vazia.");
        return;
    }
    no *aux = l->head;
    no *menor = aux;
    no *maior = aux;
    aux = aux->prox;
    while(aux != NULL){
        if(menor->info.chave > aux->info.chave){
            menor = aux;
        }
        if(maior->info.chave < aux->info.chave){
            maior = aux;
        }
        aux = aux->prox;
    }
    printf("maior: %i\n", maior->info.chave);
    printf("menor: %i\n", menor->info.chave);
}

void intercalaListas(Lista *l1, Lista *l2, Lista *l3){
    if(vazia(l1) && vazia(l2)){
        printf("Listas vazias");
    }

    no *aux1 = l1->head;
    no *aux2 = l2->head;
    no *aux3 = l3->head;
    no *ant3 = NULL;
    while(aux1 != NULL || aux2 != NULL){
        if(aux1->info.chave < aux2->info.chave){
            aux3 = (no*) malloc(sizeof(no));
            if(aux3 = NULL){
                return 0;
            }
            aux3->info = aux1->info;
            aux3->prox = NULL;
            if(ant3 != NULL){
                ant3->prox = aux3;
            }
            ant3 = aux3;
            aux3 = aux3->prox;
        }
        if(aux2->info.chave < aux1->info.chave){
             aux3 = (no*) malloc(sizeof(no));
            if(aux3 = NULL){
                return 0;
            }
            aux3->info = aux2->info;
            aux3->prox = NULL;
            if(ant3 != NULL){
                ant3->prox = aux3;
            }
            ant3 = aux3;
            aux3 = aux3->prox;
        }
    }
}


