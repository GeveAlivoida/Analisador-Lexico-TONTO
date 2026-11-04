import ply.yacc as yacc
from src.lexer import tokens

def p_inicio(p):
    'inicio : pacote lista_declaracoes'

#regras de pacotes:
def p_pacote(p):
    'pacote : PACKAGE CLASSE'
    print("pacote reconhecido:",p[2])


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
    'classe : ESTEREOTIPO_CLASSE CLASSE "{" lista_atributos "}"'
    print("Classe reconhecida:", p[1], p[2])

def p_classe_sem_corpo(p):
    'classe : ESTEREOTIPO_CLASSE CLASSE'
    print("Classe reconhecida (sem corpo):", p[1], p[2])

#regras de atributos das classes:
def p_lista_atributo_varios(p):
    'lista_atributos : atributo lista_atributos'

def p_lista_atributo_relacao_interna(p):
    'lista_atributos : relacao_interna lista_atributos'

def p_lista_atributo_vazia(p):
    'lista_atributos :'



def p_atributo(p):
    'atributo : RELACAO ":" TIPO_NATIVO'
    print("Atributo reconhecido: ",p[1], p[3])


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