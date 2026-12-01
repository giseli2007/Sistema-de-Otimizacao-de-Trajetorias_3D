#include <stdio.h>
#include <stdlib.h>
#include "Lista.h"


int main (void){
    int op;
    int x;
    Lista l;
    tipoElem v;
    
    definir(&l);

    do{
        system("cls");
        printf("------Menu------\n");
        printf("1 - Verifica vazia\n");
        printf("2 - Inserir inicio\n");
        printf("3 - Inserir final\n");
        printf("4 - Inserir ordenado\n");
        printf("5 - Remover inicio\n");
        printf("6 - Remover final\n");
        printf("7 - Remover por chave\n");
        printf("8 - Buscar\n");
        printf("9 - Exibir\n");
        printf("10 - Exibir recursivamente\n");
        printf("11 - Exibir em ordem inversa\n");
        printf("12 - Tamanho\n");
        printf("13 - Tamanho recursivamente\n");
        printf("14 - Buscar recusivamente\n");
        printf("15 - Contar chaves maiores que X\n");
        printf("16 - Contar chaves maiores que X recursivamente\n");
        printf("17 - Destruir\n");
        printf("0 - sair\n");
        printf("Opcao: ");
        scanf("%d", &op);

        switch (op){
        case 1: // Verifica se esta vazia
            if(vazia(&l)){
                printf("Lista vazia.\n");
            }else{
                printf("Lista nao esta vazia.\n");
            }
            break;
        case 2: // Inserir no inicio
            printf("Chave do elemento: ");
            scanf("%d", &v.chave);
            printf("Nome do elemento: ");
            scanf("%s", v.nome);
            inserirInicio(&l, v);
            break;
        case 3:
            printf("Chave do elemento: ");
            scanf("%d", &v.chave);
            printf("Nome do elemento: ");
            scanf("%s", v.nome);
            inserirFinal(&l, v);
            break;
        case 4:
            printf("Chave do elemento: ");
            scanf("%d", &v.chave);
            printf("Nome do elemento: ");
            scanf("%s", v.nome);
            inserirOrdenado(&l, v);
            break;
        case 5:
            if(removerInicio(&l)){
                printf("Elemento removido do inicio.\n");
            }else{
                printf("Lista vazia.\n");
            }
            break;
        case 6:
            if(removerFinal(&l)){
                printf("Elemento removido do final.\n");
            }else{
                printf("Lista vazia.\n");
            }
            break;
        case 7:
            printf("Chave do elemento a ser removido: ");
            scanf("%d", &v.chave);
            if(removerElem(&l, v.chave)){
                printf("Elemento removido com sucesso.\n");
            }else{
                printf("Elemento nao encontrado.\n");
            }
            break;
        case 8:
            printf("Chave do elemento a ser encontrado: ");
            scanf("%d", &v.chave);
            if(buscar(&l, v.chave)){
                printf("Elemento encontrado!\n");
            }else{
                printf("Elemento nao foi encontrado.\n");
            }
            break;
        case 9:
            exibir(&l);
            break;
        case 10:
            exibirRecursivamente(&l);
            break;
        case 11:
            exibirInversa(&l);
            break;
        case 12:
            printf("Tamanho: %i", tamanho(&l));
            break;
        case 13:
            printf("Tamanho: %i", tamanhoRecursivo(&l));
            break;
        case 14:
            printf("Chave do elemento a ser encontrado: ");
            scanf("%d", &v.chave);
            if(buscarRecursivamente(&l, v.chave)){
                printf("Elemento encontrado!\n");
            }else{
                printf("Elemento nao foi encontrado.\n");
            }
            break;
        case 15:
            if(vazia(&l)){
                printf("Lista vazia.\n");
                break;
            }
            printf("X: ");
            scanf("%i", &x);
            printf("Numeros da lista maiores que X: %i\n", maioresQueX(&l, x));
            break;
        case 16:
            if(vazia(&l)){
                printf("Lista vazia.\n");
                break;
            }
            printf("X: ");
            scanf("%i", &x);
            printf("Numeros da lista maiores que X: %i\n", maioresQueXRecursivamente(&l, x));
            break;
        case 17:
            destruir(&l);
            printf("Lista destruida.\n");
            break; 
        case 18:
            reverter(&l);
            printf("Revertida.\n");
            break;
        case 19:
            maior_menor(&l);
            break;
        }
        system("pause");
    }while(op != 0);
    destruir(&l);
    printf("Lista destruida.\n");
}