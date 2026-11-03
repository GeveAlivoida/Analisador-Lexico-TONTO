import ply.yacc as yacc
from lexer_copy import tokens


def p_declaracao_enum(p):
    "declaracao_enum : ENUM CLASSE '{' lista_classes_enumeradas '}'"

def p_lista_classes_enumeradas_unica(p):
    "lista_classes_enumeradas : CLASSE"

def p_lista_classes_enumeradas_multipla(p):
    "lista_classes_enumeradas : lista_classes_enumeradas ',' CLASSE"
