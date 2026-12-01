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

//Estrutura de dado - Lista encadeada dinamica

typedef struct {
 int chave;
} tipo_elem;

typedef struct no {
 tipo_elem info;
 struct no *esq, *dir;
 int bal;
} No;

typedef struct {
 No *raiz;
} Arvore;

// prototipo das funcoes

void criar_vazia(Arvore *T);

int vazia(Arvore *T);

int inserir(Arvore *T, tipo_elem v);

int remover(Arvore *T, int chave);

int buscar(Arvore *T, int chave);

void exibir_pre_ordem(Arvore *T);

void exibir_em_ordem(Arvore *T);

void exibir_pos_ordem(Arvore *T);

int numero_nos(Arvore *T);

int altura(Arvore *T);

void destruir(Arvore *T);
