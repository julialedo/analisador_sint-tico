# Compilador — Analisador Léxico e Sintático

Trabalho da matéria de **Compiladores** — implementação das duas primeiras fases de um compilador: análise léxica e análise sintática.

## Estrutura do projeto

```
compilador/
├── lexico.py               # Analisador léxico
├── sintatico.py            # Analisador sintático
├── main.py                 # Ponto de entrada — executa as duas análises

## Como executar

```bash
python main.py <arquivo_entrada.txt>
```

O programa executa as duas fases em sequência. Se o léxico encontrar erros, o sintático **não é executado** — pois tokens inválidos tornam a análise sintática sem sentido.

---

## Fase 1 — Análise Léxica

O analisador léxico lê o código-fonte caractere por caractere e transforma o texto em uma sequência de **tokens**, que são as unidades mínimas com significado (palavras, números, símbolos).

### Tokens reconhecidos

| Classe | Exemplos |
|---|---|
| `PALAVRA_RESERVADA` | `if` `for` `int` `boolean` `string` `float` |
| `IDENTIFICADOR` | `x` `soma` `_var` `resultado1` |
| `NUMERO_INTEIRO` | `0` `42` `100` |
| `OPERADOR` | `+` `-` `*` `/` `++` `--` `=` `==` `<` `>` `<=` `>=` `!` `&&` `\|\|` |
| `SEPARADOR` | `(` `)` `{` `}` `[` `]` `;` |
| `EOF` | fim do arquivo |
| `ERRO` | símbolo inválido ou sequência não reconhecida |

### Saída

```
COD    TOKEN                CLASSE                 LINHA   COLUNA
-----------------------------------------------------------------
1      int                  PALAVRA_RESERVADA      2       1
2      x                    IDENTIFICADOR          2       5
3      =                    OPERADOR               3       3
```

### Regras

- Comentários `//` e `/* */` são ignorados — não geram token
- Espaço, tab e quebra de linha são ignorados
- Erros geram um token `ERRO` e a análise **continua** até o `EOF`
- Identificadores iniciam com letra ou `_`, seguidos de letras, dígitos ou `_`
- Números são apenas inteiros — sequências como `9ab31` geram `ERRO`

---

## Fase 2 — Análise Sintática

O analisador sintático recebe a lista de tokens do léxico e verifica se eles formam estruturas gramaticalmente válidas.

### Técnica utilizada

**Analisador Descendente Recursivo (Recursive Descent Parser)**

Cada regra da gramática corresponde a uma função em Python. O analisador lê os tokens da esquerda para a direita e percorre as regras de cima para baixo — da regra mais geral (`programa`) até a mais específica (`primario`).

### Gramática suportada


| Declaração 
| Atribuição 
| Condição 
| Repetição 
| Expressão aritmética 
| Expressão lógica


### Recuperação de erros — Modo Pânico

Ao encontrar um erro, o analisador não para imediatamente. Ele registra a mensagem de erro e descarta tokens até encontrar um **ponto de sincronização** — um token que marca com segurança o início de um novo comando. Isso permite que múltiplos erros independentes sejam reportados em uma única execução.

