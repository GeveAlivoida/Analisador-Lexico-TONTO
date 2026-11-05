import ply.yacc as yacc
from lexer import tokens

# --- ESTRUTURA PARA A TABELA DE SÍNTESE ---
tabela_sintese = {
    "pacote": None,
    "importacoes": [],
    "classes": {},       # Nome da classe -> { estereotipo, atributos, relacoes_internas }
    "relacoes_externas": [],
    "gensets": [],
    "enums": [],
    "datatypes": []
}

# Variável auxiliar para rastrear a última classe lida
ultima_classe = None

def p_inicio(p):
    'inicio : pacote lista_importacoes lista_declaracoes'

#regras de pacotes:
def p_pacote(p):
    'pacote : PACKAGE CLASSE'
    tabela_sintese["pacote"] = p[2]
    print("pacote reconhecido:", p[2])


#regras de importação
def p_lista_importacoes(p):
    '''lista_importacoes : importacao lista_importacoes
                         | empty'''

def p_importacao(p):
    'importacao : IMPORT CLASSE'
    tabela_sintese["importacoes"].append(p[2])
    print("Pacote importado:", p[2])

def p_empty(p):
    'empty :'
    pass


#regras da lista de declarações (ponto de integração das demais partes):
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

def p_classe(p):
    'classe : ESTEREOTIPO_CLASSE CLASSE especializacao "{" lista_atributos "}"'
    global ultima_classe
    ultima_classe = p[2]
    tabela_sintese["classes"][p[2]] = {
        "estereotipo": p[1],
        "especializa": p[3],
        "atributos": [],
        "relacoes_internas": []
    }
    print("Classe reconhecida:", p[1], p[2])
    if p[3]:
        print("Especializa:", p[3])


def p_classe_sem_corpo(p):
    'classe : ESTEREOTIPO_CLASSE CLASSE especializacao'
    global ultima_classe
    ultima_classe = p[2]
    tabela_sintese["classes"][p[2]] = {
        "estereotipo": p[1],
        "especializa": p[3],
        "atributos": [],
        "relacoes_internas": []
    }
    print("Classe reconhecida:", p[1], p[2])
    if p[3]:
        print("Especializa:", p[3])

# Regras de atributos das classes

def p_lista_atributo_varios(p):
    'lista_atributos : atributo lista_atributos'

def p_lista_atributo_relacao_interna(p):
    'lista_atributos : relacao_interna lista_atributos'

def p_lista_atributo_vazia(p):
    'lista_atributos :'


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
    if ultima_classe and ultima_classe in tabela_sintese["classes"]:
        tabela_sintese["classes"][ultima_classe]["atributos"].append(p[1])

    print("Atributo reconhecido:", p[1], "| Tipo:", p[3])
    print("Cardinalidade:", p[4])

    if p[5]:
        print("Metapropriedade:", p[5])

#regra de metaatributos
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
    p[0] = None

#regras de gensets:
def p_genset_curto(p):
    'genset : restricao_disjuncao restricao_completude GENSET CLASSE WHERE lista_especificos SPECIALIZES CLASSE'
    tabela_sintese["gensets"].append(p[4])
    print("Genset reconhecido:", p[4], "| geral:", p[8])

def p_genset_completo(p):
    'genset : restricao_disjuncao restricao_completude GENSET CLASSE "{" GENERAL CLASSE SPECIFICS lista_especificos "}"'
    tabela_sintese["gensets"].append(p[4])
    print("Genset reconhecido:", p[4], "| geral:", p[7])


def p_restricao_disjuncao(p):
    'restricao_disjuncao : DISJOINT'

def p_restricao_disjuncao_vazia(p):
    'restricao_disjuncao :'


def p_restricao_completude(p):
    'restricao_completude : COMPLETE'

def p_restricao_completude_vazia(p):
    'restricao_completude :'


def p_lista_especificos_varios(p):
    'lista_especificos : CLASSE "," lista_especificos'

def p_lista_especificos_um(p):
    'lista_especificos : CLASSE'


#regras de relações:
def p_relacao_interna(p):
    'relacao_interna : estereotipo_relacao cardinalidade conector cardinalidade CLASSE'
    if ultima_classe and ultima_classe in tabela_sintese["classes"]:
        tabela_sintese["classes"][ultima_classe]["relacoes_internas"].append({
            "estereotipo": p[1], "destino": p[5]
        })
    print("Relação interna reconhecida:", p[1], "->", p[5])

def p_relacao_externa(p):
    'relacao_externa : estereotipo_relacao RELATION CLASSE cardinalidade conector cardinalidade CLASSE'
    tabela_sintese["relacoes_externas"].append({
        "estereotipo": p[1], "origem": p[3], "destino": p[7]
    })
    print("Relação externa reconhecida:", p[1], p[3], "->", p[7])


def p_estereotipo_relacao(p):
    'estereotipo_relacao : ARROBA ESTEREOTIPO_RELACAO'
    p[0] = p[2]

def p_estereotipo_relacao_vazio(p):
    'estereotipo_relacao :'


def p_conector(p):
    '''conector : ASSOCIACAO
                | AGREGACAO
                | AGREGACAO_INVERTIDA
                | ASSOCIACAO RELACAO ASSOCIACAO
                | AGREGACAO RELACAO ASSOCIACAO
                | ASSOCIACAO RELACAO AGREGACAO_INVERTIDA'''


# regras de cardinalidade

def p_cardinalidade_unica(p):
    'cardinalidade : ABRE_COLCHETE limite FECHA_COLCHETE'
    p[0] = p[2]


def p_cardinalidade_intervalo(p):
    'cardinalidade : ABRE_COLCHETE limite INTERVALO limite FECHA_COLCHETE'
    p[0] = str(p[2]) + ".." + str(p[4])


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
        "valores" : p[4]
    }
    print("Enum reconhecida:", p[0])


# Regras de tipos de dados
def p_tipo_datatype_nativo(p):
    "tipo_datatype : TIPO_NATIVO"
    p[0] = p[1]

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
            "atributos" : p[4]
        }
    print("DataType reconhecido:", p[0])


# Função para exibir a Tabela de Síntese formatada
def exibir_tabela_sintese():
    print("\n" + "="*50)
    print("             TABELA DE SÍNTESE - TONTO")
    print("="*50)
    print(f"Pacote Principal: {tabela_sintese['pacote']}")
    print(f"Importações: {', '.join(tabela_sintese['importacoes']) if tabela_sintese['importacoes'] else 'Nenhuma'}")
    
    print(f"\nClasses Declaradas ({len(tabela_sintese['classes'])}):")
    for nome, dados in tabela_sintese['classes'].items():
        print(f"  - [{dados['estereotipo']}] {nome}")
        if dados['atributos']:
            print(f"      Atributos: {', '.join(dados['atributos'])}")
        if dados['relacoes_internas']:
            rels = [f"{r['estereotipo']} -> {r['destino']}" for r in dados['relacoes_internas']]
            print(f"      Relações Internas: {', '.join(rels)}")

    print(f"\nRelações Externas ({len(tabela_sintese['relacoes_externas'])}):")
    for rel in tabela_sintese['relacoes_externas']:
        print(f"  - [{rel['estereotipo']}] {rel['origem']} -> {rel['destino']}")

    print(f"\nEnums ({len(tabela_sintese['enums'])}):")
    for e in tabela_sintese['enums']:
        print(f"  - {e['nome']} : {', '.join(e['valores']) if e['valores'] else 'Nenhum valor'}")

    print(f"Datatypes ({len(tabela_sintese['datatypes'])}):")
    for datatype in tabela_sintese['datatypes']:
        print(f"  - {datatype['nome']} : Especializações: {', '.join(datatype['especializacoes']) if datatype['especializacoes'] else 'Nenhuma'}")
        if datatype['atributos']:
            attrs = [f"{attr['nome']} : {attr['tipo']}" for attr in datatype['atributos']]
            print(f"      Atributos: {', '.join(attrs)}")
        else:
            print("      Atributos: Nenhum")
    
    print(f"Gensets ({len(tabela_sintese['gensets'])}):")
    for genset in tabela_sintese['gensets']:
        print(f"  - {genset}")
    print("="*50)

#regras de tratamento de erro:

def p_declaracao_erro(p):
    'declaracao : error'
    print(f"Recuperando erro na linha {p.lineno(1)}:")
    parser.errok()  # Limpa o estado do parser para continuar a análise

relatorio_erros = []

def p_error(p):
    if p:
        mensagem = f"Erro de sintaxe na linha {p.lineno}: token inesperado '{p.value}' (Tipo {p.type})"
        
        # Armazena no relatório
        relatorio_erros.append({
            "linha": p.lineno,
            "token": p.value,
            "mensagem": mensagem,
            "sugestao": "Verifique a estrutura sintática anterior, ponto e vírgula ou chaves."
        })
        
        print(f"| {mensagem} |")
        
        # IMPORTANTE: Informa ao parser para entrar no modo de recuperação
        # O PLY vai descartar tokens até encontrar um que coincida com a regra seguinte
        parser.errok()
    else:
        print("Erro de sintaxe: Fim inesperado do arquivo (EOF).")
        relatorio_erros.append({
            "linha": "Fim do arquivo",
            "token": "EOF",
            "mensagem": "Fim inesperado do arquivo.",
            "sugestao": "Verifique se esqueceu de fechar alguma chave '}'."
        })

def exibir_relatorio_erros():
    print("\n" + "="*60)
    print("           RELATÓRIO DE ERROS DA ONTOLOGIA")
    print("="*60)
    if not relatorio_erros:
        print("Nenhum erro sintático encontrado! Ontologia válida.")
    else:
        for i, e in enumerate(relatorio_erros, 1):
            print(f"{i}. {e['mensagem']}")
            print(f"   -> {e['sugestao']}")
    print("="*60)

parser = yacc.yacc()