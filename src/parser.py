import ply.yacc as yacc
from lexer import tokens

def p_inicio(p):
    'inicio : pacote lista_classes'

#regras de pacotes:
def p_pacote(p):
    'pacote : PACKAGE CLASSE'
    print("pacote reconhecido:",p[2])


#regras de classes:
def p_lista_classes_varias(p):
    'lista_classes : classe lista_classes'

def p_lista_classes_vazia(p):
    'lista_classes :'

def p_classe(p):
    'classe : ESTEREOTIPO_CLASSE CLASSE "{" lista_atributos "}"'
    print("Classe reconhecida:", p[1], p[2])


#regras de atributos das classes:
def p_lista_atributo_varios(p):
    'lista_atributos : atributo lista_atributos'


def p_lista_atributo_vazia(p):
    'lista_atributos :'



def p_atributo(p):
    'atributo : RELACAO ":" TIPO_NATIVO'
    print("Atributo reconhecido: ",p[1], p[3])


#regras de tratamento de erro:
def p_error(p):
    if p:
        print(f"Erro de sintaxe: {p.value}")
    else:
        print("Erro de sintaxe: fim inesperado do arquivo")


parser  = yacc.yacc()