import sys
from lexico   import analisar as lexico_analisar, imprimir_tokens
from sintatico import analisar as sintatico_analisar, imprimir_resultado


def main():
    if len(sys.argv) < 2:
        print("Uso: python main.py <arquivo>")
        return

    caminho = sys.argv[1]
    try:
        with open(caminho, 'r', encoding='utf-8') as f:
            fonte = f.read()
    except FileNotFoundError:
        print(f"Erro: arquivo '{caminho}' não encontrado.")
        return

    print("=" * 50)
    print("ANÁLISE LÉXICA")
    print("=" * 50)
    tokens = lexico_analisar(fonte)
    imprimir_tokens(tokens)

    print()
    print("=" * 50)
    print("ANÁLISE SINTÁTICA")
    print("=" * 50)

    erros_lexicos = [t for t in tokens if t[2] == 'ERRO']
    if erros_lexicos:
        sep = '-' * 50
        print(sep)
        print("Análise Sintática: NÃO EXECUTADA")
        print(f"  O léxico encontrou {len(erros_lexicos)} erro(s). Corrija-os antes de prosseguir.")
        print(sep)
        return

    sucesso, erros = sintatico_analisar(tokens)
    imprimir_resultado(sucesso, erros)


if __name__ == '__main__':
    main()
