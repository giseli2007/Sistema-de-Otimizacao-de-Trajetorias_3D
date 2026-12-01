/***************************************************************
* Alunos: Carlos Henrique Ribeiro Aranha
* Curso: Ciencias da computacao
* Trabalho: Implementação de um TAD Árvore AVL de inteiros
*
* Estrutura de Dados I -- 2026 -- DACC/UNIR, Profa. Carolina
Watanabe
* Compilador: MinGw versão 6.3.0
* Sistema Operacional: Windows 
***************************************************************/

#include <stdio.h>
#include <stdlib.h>
#include "avl.h"

int inserir_recursiva(Arvore **p, tipo_elem v, int *cresceu){
    if(*p == NULL){
        *p = malloc(sizeof(Arvore ));
        (*p)->raiz->info = v;
        (*p)->raiz->esq = NULL;
        (*p)->raiz->dir = NULL;
        (*p)->raiz->bal = 0;
        *cresceu = 1;
        return 1;
    }else if((*p)->raiz->info.chave == v.chave){
        return 0;
    }else if((*p)->raiz->info.chave > v.chave){
        if(inserir_recursiva(&(*p)->raiz->esq, v, *cresceu)){
            if(*cresceu){
                switch ((*p)->raiz->bal){
                case -1:
                    if((*p)->raiz->esq->bal == -1){
                        No *r = (*p);
                        No *aux = r->esq;
                        r->dir = aux->dir;
                        aux->dir = r;
                        aux->bal = 0;
                        r->bal = 0;
                    }else{
                        No *r = (*p);
                        No *aux = r->dir;
                        No *aux2 = aux->esq;
                        aux->esq = aux2->dir;
                        r->dir = aux2->esq;
                        aux2->esq = r;
                        aux2->dir = aux;
                        switch (aux2->bal){
                        case -1:
                            r->bal = 0;
                            aux->bal = 1;
                            break;
                        case 0:
                            r->bal = 0;
                            aux->bal = 0;
                        case 1:
                            r->bal = -1;
                            aux->bal = 0;
                        }
                        aux2->bal = 0;
                        (*p) = aux2;

                        *cresceu = 0;
                    }
                    break;
                case 0:
                    (*p)->raiz->bal = -1;
                    *cresceu = 1;
                    break;
                case 1:
                    (*p)->raiz->bal = 0;
                    *cresceu = 0;
                    break;
                }
            }
            return 1;
        }else{
            return 0;
        }
    }else if((*p)->raiz->info.chave < v.chave){
        if(inserir_recursiva(&(*p)->raiz->dir, v, *cresceu)){
            if(*cresceu){
                switch ((*p)->raiz->bal){
                case -1:
                    (*p)->raiz->bal = 0;
                    *cresceu = 0;
                    break;
                case 0:
                    (*p)->raiz->bal = 1;
                    *cresceu = 1;
                    break;
                case 1:
                    if((*p)->raiz->dir->bal == 1){
                        No *r = (*p);
                        No *aux = r->dir;
                        r->esq = aux->esq;
                        aux->esq = r;
                        aux->bal = 0;
                        r->bal = 0;
                    }else{
                        No *r = (*p);
                        No *aux = r->dir;
                        No *aux2 = aux->esq;
                        aux->esq = aux2->dir;
                        r->dir = aux2->esq;
                        aux2->esq = r;
                        aux2->dir = aux;
                        switch (aux2->bal){
                        case -1:
                            r->bal = 0;
                            aux->bal = 1;
                            break;
                        case 0:
                            r->bal = 0;
                            aux->bal = 0;
                        case 1:
                            r->bal = -1;
                            aux->bal = 0;
                        }
                        aux2->bal = 0;
                        (*p) = aux2;

                        *cresceu = 0;
                        
                    }
                    break;
                }
            }
        }
    }
}


int remover_recursiva(No **p, int chave);

No *maior_dos_menores(No *subarvore_esquerda);

void criar_vazia(Arvore *T){
    T->raiz = NULL;
}

int vazia(Arvore *T){
    return(T->raiz == NULL);
}

int inserir(Arvore *T, tipo_elem v){
    return(inserir_recursiva(&T , v, 0));
}

int remover(Arvore *T, int chave){
    return(remover_recursiva(T->raiz, chave));
}

int buscar(Arvore *T, int chave);

void exibir_pre_ordem(Arvore *T){
    if(T == NULL){
        return;
    }
    printf("%i ", T->raiz->info.chave);
    exibir_pre_ordem(T->raiz->esq);
    exibir_pre_ordem(T->raiz->dir);
}

void exibir_em_ordem(Arvore *T);

void exibir_pos_ordem(Arvore *T);

int numero_nos(Arvore *T);

int altura(Arvore *T){
}

void destruir(Arvore *T);
