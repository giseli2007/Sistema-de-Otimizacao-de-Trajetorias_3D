#define MAX 10
typedef int elem;

//Estrutura de dado - Lista encadeada dinamica
typedef struct No{
    elem info;
    struct No *prox;
}no;

typedef struct{
    no *inicio;
    no *fim;
}Fila;

//operacoes
void definir(Fila *f);
void destruir(Fila *f);
int vazia(Fila *f);
int enfileirar(Fila *f, elem v);
int desenfileirar(Fila *f);
int tamanho(Fila *f);