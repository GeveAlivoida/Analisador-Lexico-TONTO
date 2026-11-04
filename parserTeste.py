import ply.yacc as yacc
from src.lexer import tokens


# Criei o síbolo não terminal "nome". Ele abrange os tokens CLASSE, RELACAO, INSTANCIA, NOVO_TIPO e ID. 
# O "nome" foi usado para representar todas as possibilidades de escrita de nomes de enums e datatypes 
# para não mudar o lexer do projeto.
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
def p_declaracao_enum(p):
    "declaracao_enum : ENUM nome '{' lista_valores_enums_opcional '}'"

    p[0] = {
        "tipo" : "enum",
        "nome" : p[2],
        "valores" : p[4]
    }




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

# Regras de lista de atributos de datatypes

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


# Regras de tipos de dados
def p_declaracao_datatype(p):
    "declaracao_datatype : DATATYPE nome '{' lista_atributos_datatype_opcional '}'"
    p[0] = {
            "tipo" : "datatype",
            "nome" : p[2],
            "atributos" : p[4]
        }
