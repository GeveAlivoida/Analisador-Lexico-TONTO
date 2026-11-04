import ply.yacc as yacc
from lexer import tokens

def p_inicio(p):
    'inicio : pacote lista_importacoes lista_declaracoes'

#regras de pacotes:
def p_pacote(p):
    'pacote : PACKAGE CLASSE'
    print("pacote reconhecido:",p[2])


#regras de importação
def p_lista_importacoes(p):
    '''lista_importacoes : importacao lista_importacoes
                         | empty'''

def p_importacao(p):
    'importacao : IMPORT CLASSE'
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

def p_declaracao_relacao_externa(p):
    'declaracao : relacao_externa'

def p_classe(p):
    'classe : ESTEREOTIPO_CLASSE CLASSE especializacao "{" lista_atributos "}"'
    print("Classe reconhecida:", p[1], p[2])

    if p[3]:
        print("Especializa:", p[3])


def p_classe_sem_corpo(p):
    'classe : ESTEREOTIPO_CLASSE CLASSE especializacao'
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

    print("Atributo reconhecido:", p[1], "| Tipo:", p[3])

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
    print("Genset reconhecido:", p[4], "| geral:", p[8])

def p_genset_completo(p):
    'genset : restricao_disjuncao restricao_completude GENSET CLASSE "{" GENERAL CLASSE SPECIFICS lista_especificos "}"'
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
    print("Relação interna reconhecida:", p[1], "->", p[5])

def p_relacao_externa(p):
    'relacao_externa : estereotipo_relacao RELATION CLASSE cardinalidade conector cardinalidade CLASSE'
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


def p_cardinalidade(p):
    '''cardinalidade : ABRE_COLCHETE limite FECHA_COLCHETE
                     | ABRE_COLCHETE limite INTERVALO limite FECHA_COLCHETE'''

def p_cardinalidade_vazia(p):
    'cardinalidade :'

def p_limite(p):
    '''limite : NUMERO
              | ASTERISCO'''


#regras de tratamento de erro:
def p_error(p):
    if p:
        print(f"Erro de sintaxe na linha {p.lineno}: '{p.value}' ({p.type})")
    else:
        print("Erro de sintaxe: fim inesperado do arquivo")


parser  = yacc.yacc()