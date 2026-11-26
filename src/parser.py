import ply.yacc as yacc
from lexer import tokens

# Estrutura compartilhada com o futuro analisador semântico.
def criar_tabela_sintese():
    return {
        "pacote": None,
        "importacoes": [],
        "classes": {},
        "relacoes_externas": [],
        "gensets": [],
        "enums": [],
        "datatypes": [],
        "classes_duplicadas": []
    }


tabela_sintese = criar_tabela_sintese()
relatorio_erros = []
linhas_com_erro = set()


def reiniciar_analise():
    # Mantém a referência ao dicionário usada pelos outros módulos.
    tabela_sintese.clear()
    tabela_sintese.update(criar_tabela_sintese())
    relatorio_erros.clear()
    linhas_com_erro.clear()


def registrar_classe(nome, estereotipo, especializa, corpo, linha):
    for relacao in corpo["relacoes_internas"]:
        relacao["origem"] = nome

    dados = {
        "estereotipo": estereotipo,
        "especializa": especializa,
        "atributos": corpo["atributos"],
        "relacoes_internas": corpo["relacoes_internas"],
        "linha": linha
    }

    # Preserva a primeira declaração e guarda as demais para validação semântica.
    if nome in tabela_sintese["classes"]:
        tabela_sintese["classes_duplicadas"].append({"nome": nome, **dados})
    else:
        tabela_sintese["classes"][nome] = dados

def p_inicio(p):
    'inicio : pacote lista_importacoes lista_declaracoes'

# regras de pacotes:
def p_pacote(p):
    'pacote : PACKAGE nome'
    tabela_sintese["pacote"] = p[2]

# regras de importação
def p_lista_importacoes(p):
    '''lista_importacoes : importacao lista_importacoes
                         | empty'''

def p_importacao(p):
    'importacao : IMPORT CLASSE'
    tabela_sintese["importacoes"].append(p[2])

def p_empty(p):
    'empty :'
    pass

# regras da lista de declarações:
def p_lista_declaracoes_varias(p):
    'lista_declaracoes : declaracao lista_declaracoes'

def p_lista_declaracoes_vazia(p):
    'lista_declaracoes :'

def p_declaracao_classe(p):
    'declaracao : classe'

def p_declaracao_genset(p):
    'declaracao : genset'

def p_declaracao_enum(p):
    'declaracao : declaracao_enum'
    p[0] = p[1]
    tabela_sintese["enums"].append(p[1])

def p_declaracao_datatype(p):
    'declaracao : declaracao_datatype'
    p[0] = p[1]
    tabela_sintese["datatypes"].append(p[1])

def p_declaracao_relacao_externa(p):
    'declaracao : relacao_externa'

# REGRA DE RECUPERAÇÃO DE ERRO
def p_declaracao_erro(p):
    'declaracao : error'
    pass

def p_classe(p):
    'classe : ESTEREOTIPO_CLASSE CLASSE especializacao "{" lista_atributos "}"'
    registrar_classe(p[2], p[1], p[3], p[5], p.lineno(1))

def p_classe_sem_corpo(p):
    'classe : ESTEREOTIPO_CLASSE CLASSE especializacao'
    corpo = {"atributos": [], "relacoes_internas": []}
    registrar_classe(p[2], p[1], p[3], corpo, p.lineno(1))

# Regras de atributos das classes
def p_lista_atributo_varios(p):
    'lista_atributos : atributo lista_atributos'
    p[0] = p[2]
    p[0]["atributos"].insert(0, p[1])

def p_lista_atributo_relacao_interna(p):
    'lista_atributos : relacao_interna lista_atributos'
    p[0] = p[2]
    p[0]["relacoes_internas"].insert(0, p[1])

def p_lista_atributo_vazia(p):
    'lista_atributos :'
    p[0] = {"atributos": [], "relacoes_internas": []}


def p_lista_atributos_erro(p):
    'lista_atributos : error lista_atributos'
    # O PLY tenta retomar a leitura dos próximos elementos do corpo.
    p[0] = p[2]

# Regras de tipos dos atributos
def p_tipo_atributo_nativo(p):
    'tipo_atributo : TIPO_NATIVO'
    p[0] = p[1]

def p_tipo_atributo_personalizado(p):
    'tipo_atributo : CLASSE'
    p[0] = p[1]

# Declaração de atributo
def p_atributo(p):
    'atributo : RELACAO ":" tipo_atributo cardinalidade metapropriedades'
    p[0] = {
        "nome": p[1],
        "tipo": p[3],
        "cardinalidade": p[4],
        "metapropriedade": p[5],
        "linha": p.lineno(1)
    }

# regra de metaatributos
def p_metapropriedades(p):
    'metapropriedades : "{" META_ATRIBUTO "}"'
    p[0] = p[2]

def p_metapropriedades_vazia(p):
    'metapropriedades : empty'
    p[0] = None

# Regras de especialização
def p_especializacao(p):
    'especializacao : SPECIALIZES lista_superclasses'
    p[0] = p[2]

def p_lista_superclasses_varias(p):
    'lista_superclasses : CLASSE "," lista_superclasses'
    p[0] = [p[1]] + p[3]

def p_lista_superclasses_uma(p):
    'lista_superclasses : CLASSE'
    p[0] = [p[1]]

def p_especializacao_vazia(p):
    'especializacao :'
    p[0] = []

# regras de gensets:
def p_genset_curto(p):
    'genset : restricao_disjuncao restricao_completude GENSET CLASSE WHERE lista_especificos SPECIALIZES CLASSE'
    tabela_sintese["gensets"].append({
        "nome": p[4],
        "general": p[8],
        "specifics": p[6],
        "disjoint": p[1],
        "complete": p[2],
        "linha": p.lineno(1) or p.lineno(2) or p.lineno(3)
    })

def p_genset_completo(p):
    'genset : restricao_disjuncao restricao_completude GENSET CLASSE "{" GENERAL CLASSE SPECIFICS lista_especificos "}"'
    tabela_sintese["gensets"].append({
        "nome": p[4],
        "general": p[7],
        "specifics": p[9],
        "disjoint": p[1],
        "complete": p[2],
        "linha": p.lineno(1) or p.lineno(2) or p.lineno(3)
    })

def p_restricao_disjuncao(p):
    'restricao_disjuncao : DISJOINT'
    p[0] = True
    p.set_lineno(0, p.lineno(1))

def p_restricao_disjuncao_vazia(p):
    'restricao_disjuncao :'
    p[0] = False

def p_restricao_completude(p):
    'restricao_completude : COMPLETE'
    p[0] = True
    p.set_lineno(0, p.lineno(1))

def p_restricao_completude_vazia(p):
    'restricao_completude :'
    p[0] = False

def p_lista_especificos_varios(p):
    'lista_especificos : CLASSE "," lista_especificos'
    p[0] = [p[1]] + p[3]

def p_lista_especificos_um(p):
    'lista_especificos : CLASSE'
    p[0] = [p[1]]

# regras de relações:
def p_relacao_interna(p):
    'relacao_interna : estereotipo_relacao cardinalidade conector cardinalidade CLASSE'
    p[0] = {
        "estereotipo": p[1],
        "cardinalidade_origem": p[2],
        "conector": p[3]["tipo"],
        "nome": p[3]["nome"],
        "cardinalidade_destino": p[4],
        "destino": p[5],
        "linha": p.lineno(1) or p.lineno(2) or p.lineno(3)
    }

def p_relacao_externa(p):
    'relacao_externa : estereotipo_relacao RELATION CLASSE cardinalidade conector cardinalidade CLASSE'
    tabela_sintese["relacoes_externas"].append({
        "estereotipo": p[1],
        "origem": p[3],
        "cardinalidade_origem": p[4],
        "conector": p[5]["tipo"],
        "nome": p[5]["nome"],
        "cardinalidade_destino": p[6],
        "destino": p[7],
        "linha": p.lineno(1) or p.lineno(2)
    })

def p_estereotipo_relacao(p):
    'estereotipo_relacao : ARROBA ESTEREOTIPO_RELACAO'
    p[0] = p[2]
    p.set_lineno(0, p.lineno(1))

def p_estereotipo_relacao_vazio(p):
    'estereotipo_relacao :'
    p[0] = None

def p_conector(p):
    '''conector : ASSOCIACAO
                | AGREGACAO
                | AGREGACAO_INVERTIDA
                | ASSOCIACAO RELACAO ASSOCIACAO
                | AGREGACAO RELACAO ASSOCIACAO
                | ASSOCIACAO RELACAO AGREGACAO_INVERTIDA'''
    if len(p) == 2:
        p[0] = {"tipo": p[1], "nome": None}
    else:
        # Se houver agregação, preserva o lado do losango.
        tipo = p[1] if p[1] != "--" else p[3]
        p[0] = {"tipo": tipo, "nome": p[2]}
    p.set_lineno(0, p.lineno(1))

# regras de cardinalidade
def p_cardinalidade_unica(p):
    'cardinalidade : ABRE_COLCHETE limite FECHA_COLCHETE'
    p[0] = str(p[2])
    p.set_lineno(0, p.lineno(1))

def p_cardinalidade_intervalo(p):
    'cardinalidade : ABRE_COLCHETE limite INTERVALO limite FECHA_COLCHETE'
    p[0] = str(p[2]) + ".." + str(p[4])
    p.set_lineno(0, p.lineno(1))

def p_cardinalidade_vazia(p):
    'cardinalidade :'
    p[0] = "1"

def p_limite(p):
    '''limite : NUMERO
              | ASTERISCO'''
    p[0] = p[1]

def p_nome_classe(p):
    "nome : CLASSE"
    p[0] = p[1]

def p_nome_relacao(p):
    "nome : RELACAO"
    p[0] = p[1]

def p_nome_instancia(p):
    "nome : INSTANCIA"
    p[0] = p[1]

def p_nome_novo_tipo(p):
    "nome : NOVO_TIPO"
    p[0] = p[1]

def p_nome_id(p):
    "nome : ID"
    p[0] = p[1]

def p_nome_tipo_nativo(p):
    "nome : TIPO_NATIVO"
    p[0] = p[1]

# Regras de lista de valores de enums
def p_lista_valores_enums_vazia(p):
    "lista_valores_enums_opcional :"
    p[0] = []

def p_lista_valores_enums_opcional(p):
    "lista_valores_enums_opcional : lista_valores_enums"
    p[0] = p[1]

def p_lista_valores_enums_unica(p):
    "lista_valores_enums : nome"
    p[0] = [p[1]]

def p_lista_valores_enums_multipla(p):
    "lista_valores_enums : lista_valores_enums ',' nome"
    p[0] = p[1] + [p[3]]

# Regras de enumerações
def p_declaracao_enum_regra(p):
    "declaracao_enum : ENUM nome '{' lista_valores_enums_opcional '}'"
    p[0] = {
        "tipo" : "enum",
        "nome" : p[2],
        "valores" : p[4],
        "linha": p.lineno(1)
    }

# Regras de tipos de dados
def p_tipo_datatype_nome(p):
    "tipo_datatype : nome"
    p[0] = p[1]

def p_atributo_datatype(p):
    "atributo_datatype : nome ':' tipo_datatype"
    p[0] = {
        "nome" : p[1],
        "tipo" : p[3]
    }

def p_lista_atributos_datatype_unica(p):
    "lista_atributos_datatype : atributo_datatype"
    p[0] = [p[1]]

def p_lista_atributos_datatype_multipla(p):
    "lista_atributos_datatype : lista_atributos_datatype atributo_datatype"
    p[0] = p[1] + [p[2]]

def p_lista_atributos_datatype_vazia(p):
    "lista_atributos_datatype_opcional :"
    p[0] = []

def p_lista_atributos_datatype_opcional(p):
    "lista_atributos_datatype_opcional : lista_atributos_datatype"
    p[0] = p[1]

def p_corpo_datatype_opcional(p):
    "corpo_datatype_opcional : '{' lista_atributos_datatype_opcional '}'"
    p[0] = p[2]

def p_corpo_datatype_vazio(p):
    "corpo_datatype_opcional :"
    p[0] = []

def p_lista_tipos_especializados_unica(p):
    "lista_tipos_especializados : nome"
    p[0] = [p[1]]

def p_lista_tipos_especializados(p):
    "lista_tipos_especializados : lista_tipos_especializados ',' nome"
    p[0] = p[1] + [p[3]]

def p_especializacao_datatype_opcional(p):
    "especializacao_datatype_opcional : SPECIALIZES lista_tipos_especializados"
    p[0] = p[2]

def p_especializacao_datatype_vazio(p):
    "especializacao_datatype_opcional :"
    p[0] = []

def p_declaracao_datatype_regra(p):
    "declaracao_datatype : DATATYPE nome especializacao_datatype_opcional corpo_datatype_opcional"
    p[0] = {
            "tipo" : "datatype",
            "nome" : p[2],
            "especializacoes" : p[3],
            "atributos" : p[4],
            "linha": p.lineno(1)
        }

# Exibição da tabela de síntese

def formatar_relacao(relacao):
    conector = relacao["conector"]
    nome = relacao["nome"]
    if nome:
        esquerda = "<>--" if conector == "<>--" else "--"
        direita = "--<>" if conector == "--<>" else "--"
        conector = f"{esquerda} {nome} {direita}"
    return (
        f"[{relacao['estereotipo'] or 'sem estereótipo'}] "
        f"{relacao['origem']} [{relacao['cardinalidade_origem']}] "
        f"{conector} [{relacao['cardinalidade_destino']}] "
        f"{relacao['destino']} (linha {relacao['linha']})"
    )


def exibir_tabela_sintese():
    print("\n" + "="*50)
    print("            TABELA DE SÍNTESE - TONTO")
    print("="*50)
    print(f"Pacote Principal: {tabela_sintese['pacote']}")
    print(f"Importações: {', '.join(tabela_sintese['importacoes']) or 'Nenhuma'}")

    print(f"\nClasses Declaradas ({len(tabela_sintese['classes'])}):")
    for nome, dados in tabela_sintese["classes"].items():
        print(f"  - [{dados['estereotipo']}] {nome} (linha {dados['linha']})")
        print(f"      Especializações: {', '.join(dados['especializa']) or 'Nenhuma'}")
        for attr in dados["atributos"]:
            meta = f" {{{attr['metapropriedade']}}}" if attr["metapropriedade"] else ""
            print(f"      Atributo: {attr['nome']}: {attr['tipo']} [{attr['cardinalidade']}]{meta}")
        for rel in dados["relacoes_internas"]:
            print(f"      Relação interna: {formatar_relacao(rel)}")

    if tabela_sintese["classes_duplicadas"]:
        print("\nDeclarações duplicadas (para validação semântica):")
        for dados in tabela_sintese["classes_duplicadas"]:
            print(f"  - {dados['nome']} (linha {dados['linha']})")

    print(f"\nRelações Externas ({len(tabela_sintese['relacoes_externas'])}):")
    for rel in tabela_sintese["relacoes_externas"]:
        print(f"  - {formatar_relacao(rel)}")

    print(f"\nEnums ({len(tabela_sintese['enums'])}):")
    for e in tabela_sintese["enums"]:
        print(f"  - {e['nome']}: {', '.join(e['valores']) or 'Nenhum valor'}")

    print(f"\nDatatypes ({len(tabela_sintese['datatypes'])}):")
    for datatype in tabela_sintese["datatypes"]:
        print(f"  - {datatype['nome']}: Especializações: {', '.join(datatype['especializacoes']) or 'Nenhuma'}")
        attrs = [f"{a['nome']}: {a['tipo']}" for a in datatype["atributos"]]
        print(f"      Atributos: {', '.join(attrs) or 'Nenhum'}")

    print(f"\nGensets ({len(tabela_sintese['gensets'])}):")
    for genset in tabela_sintese["gensets"]:
        print(f"  - {genset['nome']} (linha {genset['linha']})")
        print(f"      Geral: {genset['general']}")
        print(f"      Específicas: {', '.join(genset['specifics'])}")
        print(f"      Disjoint: {'Sim' if genset['disjoint'] else 'Não declarado'}")
        print(f"      Complete: {'Sim' if genset['complete'] else 'Não declarado'}")
    print("="*50)


# Recuperação de erros sintáticos pelo mecanismo nativo do PLY.
def p_error(p):
    if p is not None:
        if p.lineno not in linhas_com_erro:
            relatorio_erros.append(
                f"Linha {p.lineno}: inesperado '{p.value}' "
                f"({p.type}). Verifique a sintaxe dessa declaração."
            )
            linhas_com_erro.add(p.lineno)
        # Não chama parser.errok(): as produções com error fazem a recuperação.
    else:
        relatorio_erros.append(
            "Erro de sintaxe: fim inesperado do arquivo (EOF). "
            "Verifique declarações incompletas e o fechamento de delimitadores."
        )

# Função para exibir a Tabela de Erros formatada no final
def exibir_relatorio_erros():
    print("\n" + "="*50)
    print("               TABELA DE ERROS")
    print("="*50)
    if len(relatorio_erros) == 0:
        print("Nenhum erro sintático registrado.")
    else:
        for erro in relatorio_erros:
            print(f" - {erro}")
    print("="*50)

parser = yacc.yacc()
