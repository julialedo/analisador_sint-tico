# Gramática suportada:
#   programa      -> comando*
#   comando       -> declaracao | atribuicao | condicao | repeticao | expressao_stmt
#   declaracao    -> TIPO IDENTIFICADOR (';')?
#   atribuicao    -> IDENTIFICADOR '=' expressao (';')?
#   condicao      -> 'if' expressao '{' comando* '}'
#   repeticao     -> 'for' IDENTIFICADOR 'in' 'range' '(' expressao ')' '{' comando* '}'
#   expressao_stmt -> expressao (';')?
#   expressao     -> logica
#   logica        -> comparacao ( ('&&' | '||') comparacao )*
#   comparacao    -> adicao ( ('==' | '<' | '>' | '<=' | '>=') adicao )*
#   adicao        -> multiplicacao ( ('+' | '-') multiplicacao )*
#   multiplicacao -> unario ( ('*' | '/') unario )*
#   unario        -> ('!' | '-')? postfixo
#   postfixo      -> primario ('++' | '--')?
#   primario      -> IDENTIFICADOR | NUMERO_INTEIRO | '(' expressao ')'

_TIPOS = ('int', 'float', 'boolean', 'string')
_EOF   = (0, 'EOF', 'EOF', 0, 0)

# Tokens de sincronização para o modo pânico.
# Após um erro, descartamos tokens até encontrar um destes,
# que marcam o início confiável de um novo comando.
_SYNC_PROGRAMA = frozenset({'int', 'float', 'boolean', 'string', 'if', 'for'})
_SYNC_BLOCO    = _SYNC_PROGRAMA | frozenset({'}'})


class AnalisadorSintatico:
    def __init__(self, tokens):
        self.erros  = []
        self._toks  = []

        for tok in tokens:
            if tok[2] != 'ERRO' and tok[2] != 'EOF':
                self._toks.append(tok)

        eof = next((t for t in tokens if t[2] == 'EOF'), _EOF)
        self._toks.append(eof)
        self._pos = 0

    # ── helpers ────────────────────────────────────────────────────────────────

    def _tok(self, offset=0):
        pos = self._pos + offset
        return self._toks[pos] if pos < len(self._toks) else self._toks[-1]

    def _avanca(self):
        self._pos += 1

    def _espera(self, valor):
        tok = self._tok()
        if tok[1] != valor:
            self.erros.append(
                f"[SINTÁTICO] Linha {tok[3]:>3}: esperado '{valor}', encontrado '{tok[1]}'"
            )
            return False
        self._avanca()
        return True

    def _sincronizar(self, sync):
        """Modo pânico: descarta tokens até encontrar um ponto de sincronização."""
        while self._tok()[2] != 'EOF' and self._tok()[1] not in sync:
            self._avanca()

    def analisar(self):
        self._programa()
        return len(self.erros) == 0, self.erros

    def _programa(self):
        while self._tok()[2] != 'EOF':
            n = len(self.erros)
            if not self._comando():
                tok = self._tok()
                # Só adiciona "token inesperado" se nenhum erro interno já foi reportado
                if len(self.erros) == n and tok[2] != 'EOF':
                    self.erros.append(
                        f"[SINTÁTICO] Linha {tok[3]:>3}: token inesperado '{tok[1]}'"
                    )
                self._sincronizar(_SYNC_PROGRAMA)

    # ── comandos ───────────────────────────────────────────────────────────────

    def _comando(self):
        tok = self._tok()

        if tok[2] == 'PALAVRA_RESERVADA':
            if tok[1] in _TIPOS:
                return self._declaracao()
            if tok[1] == 'if':
                return self._condicao()
            if tok[1] == 'for':
                return self._repeticao()

        if tok[2] == 'IDENTIFICADOR':
            if self._tok(1)[1] == '=':
                return self._atribuicao()
            return self._expressao_stmt()

        return False

    def _declaracao(self):
        self._avanca()                    # tipo
        tok = self._tok()
        if tok[2] != 'IDENTIFICADOR':
            self.erros.append(
                f"[SINTÁTICO] Linha {tok[3]:>3}: esperado identificador após tipo, encontrado '{tok[1]}'"
            )
            return False
        self._avanca()
        if self._tok()[1] == ';':
            self._avanca()
        return True

    def _atribuicao(self):
        self._avanca()                    # identificador
        self._avanca()                    # '='
        if not self._expressao():
            return False
        if self._tok()[1] == ';':
            self._avanca()
        return True

    def _condicao(self):
        self._avanca()                    # 'if'
        if not self._expressao():
            return False
        if not self._espera('{'):
            return False
        self._bloco('if')
        return self._espera('}')

    def _repeticao(self):
        self._avanca()                    # 'for'
        tok = self._tok()
        if tok[2] != 'IDENTIFICADOR':
            self.erros.append(
                f"[SINTÁTICO] Linha {tok[3]:>3}: esperado variável após 'for', encontrado '{tok[1]}'"
            )
            return False
        self._avanca()

        tok = self._tok()
        if not (tok[2] == 'IDENTIFICADOR' and tok[1] == 'in'):
            self.erros.append(
                f"[SINTÁTICO] Linha {tok[3]:>3}: esperado 'in' no for, encontrado '{tok[1]}'"
            )
            return False
        self._avanca()

        tok = self._tok()
        if not (tok[2] == 'IDENTIFICADOR' and tok[1] == 'range'):
            self.erros.append(
                f"[SINTÁTICO] Linha {tok[3]:>3}: esperado 'range' após 'in', encontrado '{tok[1]}'"
            )
            return False
        self._avanca()

        if not self._espera('('):
            return False
        if not self._expressao():
            return False
        if not self._espera(')'):
            return False
        if not self._espera('{'):
            return False
        self._bloco('for')
        return self._espera('}')

    def _bloco(self, origem):
        while self._tok()[1] != '}' and self._tok()[2] != 'EOF':
            n = len(self.erros)
            if not self._comando():
                tok = self._tok()
                if len(self.erros) == n and tok[2] != 'EOF':
                    self.erros.append(
                        f"[SINTÁTICO] Linha {tok[3]:>3}: token inesperado '{tok[1]}' dentro do {origem}"
                    )
                # Modo pânico: avança até próximo comando ou fechamento do bloco
                self._sincronizar(_SYNC_BLOCO)
        if self._tok()[2] == 'EOF':
            self.erros.append(f"[SINTÁTICO] Esperado '}}' para fechar bloco {origem}")

    def _expressao_stmt(self):
        if not self._expressao():
            return False
        if self._tok()[1] == ';':
            self._avanca()
        return True

    # ── expressões (precedência crescente) ────────────────────────────────────

    def _expressao(self):
        return self._logica()

    def _logica(self):
        if not self._comparacao():
            return False
        while self._tok()[1] in ('&&', '||'):
            self._avanca()
            if not self._comparacao():
                return False
        return True

    def _comparacao(self):
        if not self._adicao():
            return False
        while self._tok()[1] in ('==', '<', '>', '<=', '>='):
            self._avanca()
            if not self._adicao():
                return False
        return True

    def _adicao(self):
        if not self._multiplicacao():
            return False
        while self._tok()[1] in ('+', '-'):
            self._avanca()
            if not self._multiplicacao():
                return False
        return True

    def _multiplicacao(self):
        if not self._unario():
            return False
        while self._tok()[1] in ('*', '/'):
            self._avanca()
            if not self._unario():
                return False
        return True

    def _unario(self):
        if self._tok()[1] in ('!', '-'):
            self._avanca()
        return self._postfixo()

    def _postfixo(self):
        if not self._primario():
            return False
        if self._tok()[1] in ('++', '--'):
            self._avanca()
        return True

    def _primario(self):
        tok = self._tok()
        if tok[2] in ('IDENTIFICADOR', 'NUMERO_INTEIRO'):
            self._avanca()
            return True
        if tok[1] == '(':
            self._avanca()
            if not self._expressao():
                return False
            return self._espera(')')
        self.erros.append(
            f"[SINTÁTICO] Linha {tok[3]:>3}: expressão inválida '{tok[1]}'"
        )
        return False




def analisar(tokens):
    """Recebe lista de tokens do léxico e devolve (sucesso: bool, erros: list[str])."""
    return AnalisadorSintatico(tokens).analisar()


def imprimir_resultado(sucesso, erros):
    sep = '-' * 50
    print(sep)
    if sucesso:
        print("Análise Sintática: SUCESSO")
        print("Código sintaticamente correto.")
    else:
        print(f"Análise Sintática: ERRO  ({len(erros)} erro(s) encontrado(s))")
        for erro in erros:
            print(f"  {erro}")
    print(sep)
