#define MAX 10

//Estrutura de dados
typedef struct{
    int chave;
    char nome[MAX];
}tipoElem;

typedef struct No{
    tipoElem info;
    struct No *prox;
}no;

typedef struct{
    no *head;
}Lista;


//Operacoes
void definir(Lista *l); //cria a lista

int vazia(Lista *l); //verifica se esta vazia

int cheia(Lista *l); //verifica se esta cheia

int inserirInicio(Lista *l, tipoElem v); //insere na lista no inicio

int inserirFinal(Lista *l, tipoElem v); //insere na lista no final

int inserirOrdenado(Lista *l, tipoElem v); //insere na lista em ordem

int removerInicio(Lista *l); //remove do inicio

int removerFinal(Lista *l); //remove do final

int removerElem(Lista *l, int chave); //remove um elemento da lista

int buscar(Lista *l, int chave); //retornar T ou F dependendo de achar um valor na lista ou nao

void exibir(Lista *l); //exibe a lista

void exibirRecursivamente(Lista *l); //exibe a lista usando recursividade

void exibirInversa(Lista *l); //exibe a lista inversa usando recursividade

int tamanho(Lista *l); //retorna o tamaho da lista

int tamanhoRecursivo(Lista *l); //retorna o tamanho da lista recursivamente

int buscarRecursivamente(Lista *l, int chave); //retornar T ou F dependendo de achar um valor na lista ou nao atraves de recursao

int maioresQueX(Lista *l, int x); //retorna a quantidade de numeros maiores que x

int maioresQueXRecursivamente(Lista *l, int x); //retorna aquantidade de numeros maiores que usando recursividade

void destruir(Lista *l); //esvazia a lista

void reverter(Lista *l);

void imparPar(Lista *l, Lista *i, Lista *p);