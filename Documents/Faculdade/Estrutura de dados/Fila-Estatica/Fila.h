#define MAX 10
typedef int tipoElem;

//Estrutura de dado - Lista encadeada dinamica


typedef struct{
    tipoElem A[MAX];
    int inicio;
    int fim;
}Fila;

//operacoes
void definir(Fila *f);
void destruir(Fila *f);
int vazia(Fila *f);
int enfileirar(Fila *f, tipoElem v);
int desenfileirar(Fila *f);
int tamanho(Fila *f);