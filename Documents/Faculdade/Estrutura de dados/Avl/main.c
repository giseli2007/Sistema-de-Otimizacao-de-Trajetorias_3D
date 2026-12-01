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

int main (void){
    Arvore T;
    criar_vazia(&T);

    tipo_elem v;
    int op;
    do{
        sys("cls");
        printf("----------------MENU----------------\n");
        printf("1 - vazia\n");
        printf("2 - inserir\n");
        printf("3 - remover\n");
        printf("4 - exibir\n");
        printf("5 - buscar\n");
        printf("6 - numero de nos\n");
        printf("7 - altura da arvore\n");
        printf("8 - destruir\n");
        printf("0 - sair\n");
        printf("Opcao: ");
        scanf("%i", &op);

        switch (op)
        {
        case 1:
            if(vazia(&T)){
                printf("Vazia.\n");
            }else{
                printf("Nao esta vazia.\n");
            }
            break;
        case 2:
            printf("Iserir: ");
            scanf("%d", &v.chave);
            inserir(&T, v);
            break;
        case 3:
            /* code */
            break;
        case 4:
            sys("cls");
            printf("1 - pre-ordem\n");
            printf("2 - em-ordem\n");
            printf("3 - pos-ordem\n");
            printf("op: ");
            scanf("%i", &op);
            switch (op){
            case 1:
                exibir_pre_ordem(&T);
                break;
            case 2:
                exibir_em_ordem(&T);
                break;
            case 3:
                exibir_pos_ordem(&T);
                break;
            }
            break;
        case 5:
            /* code */
            break;
        case 6:
            /* code */
            break;
        case 7:
            /* code */
            break;
        case 8:
            /* code */
            break;
        default:
            break;
        }
        sys("pause");
    }while(op != 0);
}