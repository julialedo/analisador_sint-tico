PALAVRAS_RESERVADAS = {'if', 'for', 'int', 'boolean', 'string', 'float'}
SEPARADORES_CHAR   = set('(){}[];')
def analisar(fonte):
    tokens = []
    i      = 0
    n      = len(fonte)
    linha  = 1
    coluna = 1
    codigo = 1

    def add(valor, classe, l, c):
        nonlocal codigo
        tokens.append((codigo, valor, classe, l, c))
        codigo += 1

    while i < n:
        c = fonte[i]

        # ESPAÇO / TAB / \r  ignora, só atualiza coluna                   #
        if c in (' ', '\t', '\r'):
            coluna += 1
            i += 1
            continue

        # NOVA LINHA   incrementa linha, zera coluna                       #
        if c == '\n':
            linha  += 1
            coluna  = 1
            i      += 1
            continue

        # Salva posição de início do token
        tl, tc = linha, coluna
        
        # COMENTÁRIO DE LINHA  //                                            
        # Regra: dois '/' seguidos consume tudo até '\n' (ou EOF)          
        
        if c == '/' and i + 1 < n and fonte[i + 1] == '/':
            j = i
            while j < n and fonte[j] != '\n':
                j += 1
            coluna += j - i  
            i = j
            continue

        # COMENTÁRIO DE BLOCO  /* ... */    - '/*' consume até encontrar '*/'                                 

        if c == '/' and i + 1 < n and fonte[i + 1] == '*':
            j = i + 2
            coluna += 2
            while j < n:
                if fonte[j] == '\n':
                    linha  += 1
                    coluna  = 1
                    j      += 1
                elif fonte[j] == '*' and j + 1 < n and fonte[j + 1] == '/':
                    j      += 2
                    coluna += 2
                    break
                else:
                    coluna += 1
                    j      += 1
            else:
                # loop encerrou sem break EOF sem fechar o bloco
                add(fonte[i:j], 'ERRO', tl, tc)
            i = j
            continue

        # OPERADORES                                                          #
        
        # ++  
        if c == '+' and i + 1 < n and fonte[i + 1] == '+':
            add('++', 'OPERADOR', tl, tc)
            coluna += 2; i += 2; continue

        # +
        if c == '+':
            add('+', 'OPERADOR', tl, tc)
            coluna += 1; i += 1; continue

        # --   
        if c == '-' and i + 1 < n and fonte[i + 1] == '-':
            add('--', 'OPERADOR', tl, tc)
            coluna += 2; i += 2; continue

        # -
        if c == '-':
            add('-', 'OPERADOR', tl, tc)
            coluna += 1; i += 1; continue

        # <=  
        if c == '<' and i + 1 < n and fonte[i + 1] == '=':
            add('<=', 'OPERADOR', tl, tc)
            coluna += 2; i += 2; continue

        # <
        if c == '<':
            add('<', 'OPERADOR', tl, tc)
            coluna += 1; i += 1; continue

        # >=   
        if c == '>' and i + 1 < n and fonte[i + 1] == '=':
            add('>=', 'OPERADOR', tl, tc)
            coluna += 2; i += 2; continue

        # >
        if c == '>':
            add('>', 'OPERADOR', tl, tc)
            coluna += 1; i += 1; continue

        # ==  
        if c == '=' and i + 1 < n and fonte[i + 1] == '=':
            add('==', 'OPERADOR', tl, tc)
            coluna += 2; i += 2; continue

        # =
        if c == '=':
            add('=', 'OPERADOR', tl, tc)
            coluna += 1; i += 1; continue

        # !  
        if c == '!':
            add('!', 'OPERADOR', tl, tc)
            coluna += 1; i += 1; continue

        # &&  
        if c == '&' and i + 1 < n and fonte[i + 1] == '&':
            add('&&', 'OPERADOR', tl, tc)
            coluna += 2; i += 2; continue

        # '&' sozinho não é operador válido   ERRO
        if c == '&':
            add('&', 'ERRO', tl, tc)
            coluna += 1; i += 1; continue

        # ||  
        if c == '|' and i + 1 < n and fonte[i + 1] == '|':
            add('||', 'OPERADOR', tl, tc)
            coluna += 2; i += 2; continue

        # '|' sozinho não é operador válido   ERRO
        if c == '|':
            add('|', 'ERRO', tl, tc)
            coluna += 1; i += 1; continue

        # /  os comentaários já foram tratados lá encima
        if c == '/':
            add('/', 'OPERADOR', tl, tc)
            coluna += 1; i += 1; continue

        # *
        if c == '*':
            add('*', 'OPERADOR', tl, tc)
            coluna += 1; i += 1; continue
        
        # SEPARADORES  ( ) { } [ ] ;                                         
        
        if c in SEPARADORES_CHAR:
            add(c, 'SEPARADOR', tl, tc)
            coluna += 1; i += 1; continue

        # NÚMERO INTEIRO                                                      
        # Regra: sequência de dígitos                                                   
        
        if c.isdigit():
            j = i + 1
            while j < n and fonte[j].isdigit():
                j += 1
            # se imediatamente após os dígitos vier letra ou '_' token inválido
            if j < n and (fonte[j].isalpha() or fonte[j] == '_'):
                while j < n and (fonte[j].isalnum() or fonte[j] == '_'):
                    j += 1
                add(fonte[i:j], 'ERRO', tl, tc)
            else:
                add(fonte[i:j], 'NUMERO_INTEIRO', tl, tc)
            coluna += j - i
            i = j
            continue

        # IDENTIFICADOR / PALAVRA RESERVADA  Inicia com letra ou _, seguido de letras, numeros ou _  
        
        if c.isalpha() or c == '_':
            j = i + 1
            while j < n and (fonte[j].isalnum() or fonte[j] == '_'):
                j += 1
            palavra = fonte[i:j]
            classe  = 'PALAVRA_RESERVADA' if palavra in PALAVRAS_RESERVADAS else 'IDENTIFICADOR'
            add(palavra, classe, tl, tc)
            coluna += j - i
            i = j
            continue
        
        # SÍMBOLO INVÁLIDO   ERRO                                          #
        # Tudo que não se encaixa em nenhuma regra acima                     #
        
        add(c, 'ERRO', tl, tc)
        coluna += 1
        i += 1

    # EOF                                                                     #
    add('EOF', 'EOF', linha, coluna)
    return tokens

def imprimir_tokens(tokens):
    cab = f"{'COD':<6} {'TOKEN':<20} {'CLASSE':<22} {'LINHA':<7} {'COLUNA'}"
    print(cab)
    print('-' * len(cab))
    for cod, token, classe, linha, coluna in tokens:
        print(f"{cod:<6} {token:<20} {classe:<22} {linha:<7} {coluna}")

