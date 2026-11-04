import ply.lex as lex

#lista de tokens até o momento

tokens = (
    'ENUM',
    'DATATYPE',
    'SIMBOLO',
    'ESTEREOTIPO_CLASSE',
    'ESTEREOTIPO_RELACAO',
    'PALAVRA_RESERVADA',
    'PACKAGE',
    'IMPORT',
    'CLASSE',
    'RELACAO',
    'INSTANCIA',
    'TIPO_NATIVO',
    'NOVO_TIPO',
    'ID',
    'META_ATRIBUTO',
    'NUMERO',
    'ERRO',
    'GENSET',
    'DISJOINT',
    'COMPLETE',
    'WHERE',
    'GENERAL',
    'SPECIFICS',
    'SPECIALIZES',
    'RELATION',
    'ARROBA',
    'ABRE_COLCHETE',
    'FECHA_COLCHETE',
    'ASTERISCO',
    'INTERVALO',
    'ASSOCIACAO',
    'AGREGACAO',
    'AGREGACAO_INVERTIDA',
)

SIMBOLOS = {
    '@': 'ARROBA',
    '[': 'ABRE_COLCHETE',
    ']': 'FECHA_COLCHETE',
    '*': 'ASTERISCO',
    '..': 'INTERVALO',
    '--': 'ASSOCIACAO',
    '<>--': 'AGREGACAO',
    '--<>': 'AGREGACAO_INVERTIDA',
}

RESERVADAS = {
    'package': 'PACKAGE',
    'import': 'IMPORT',
    'genset': 'GENSET',
    'disjoint': 'DISJOINT',
    'complete': 'COMPLETE',
    'where': 'WHERE',
    'general': 'GENERAL',
    'specifics': 'SPECIFICS',
    'specializes': 'SPECIALIZES',
    'relation': 'RELATION', 
}

literals = '{}:,'

# Ignora comentários

def t_COMENTARIO_BLOCO(t):
    r'/\*(.|\n)*?\*/'
    t.lexer.lineno += t.value.count('\n')
    pass

def t_COMENTARIO_LINHA(t):    
    r'//[^\n]*'
    pass

# Regras para reconhecer os símbolos

def t_ENUM(t):
    r'enum(?![a-zA-Z0-9_])'
    return t

def t_DATATYPE(t):
    r'datatype(?![a-zA-Z0-9_])'
    return t

def t_SIMBOLO(t):
    r'\.\.|<>--|--<>|\(|\)|\[|\]|\*|@|--'
    t.type = SIMBOLOS.get(t.value, 'SIMBOLO')
    return t

def t_ESTEREOTIPO_CLASSE(t):
    r'(?:event|situation|process|category|mixin|phaseMixin|roleMixin|historicalRoleMixin|kind|collective|quantity|quality|mode|intrinsicMode|extrinsicMode|subkind|phase|role|historicalRole|relator|type|powertype|class)(?![a-zA-Z0-9_])'
    return t 

def t_ESTEREOTIPO_RELACAO(t):
    r'(?:material|derivation|comparative|mediation|characterization|externalDependence|subCollectionOf|subQualityOf|componentOf|instantiation|memberOf|termination|participational|participation|historicalDependence|creation|manifestation|bringsAbout|triggers|composition|aggregation|inherence|value|formal|constitution)(?![a-zA-Z0-9_])'
    return t 

def t_PALAVRA_RESERVADA(t):
    r'(?:genset|disjoint|overlapping|complete|incomplete|where|general|specifics|specializes|relation|package|import|functional-complexes)(?![a-zA-Z0-9_])'

    if t.value in RESERVADAS:
        t.type = RESERVADAS[t.value]
    return t

def t_TIPO_NATIVO(t):
    r'(?:number|string|boolean|date|time|datetime)(?![a-zA-Z0-9_])'
    return t

def t_META_ATRIBUTO(t):
    r'(?:ordered|const|derived|subsets|redefines)(?![a-zA-Z0-9_])'
    return t

def t_NOVO_TIPO(t):
    r'[A-Za-z]+DataType(?![a-zA-Z0-9_])'
    return t

def t_INSTANCIA(t):
    r'[a-zA-Z][A-Za-z_]*[0-9]+(?![a-zA-Z0-9_])' 
    return t

def t_CLASSE(t):
    r'[A-Z][A-Za-z_]*(?![a-zA-Z0-9_])'
    return t

def t_RELACAO(t):
    r'[a-z][A-Za-z_]*(?![a-zA-Z0-9_])'
    return t

def t_NUMERO(t):
    r'[0-9]+(?![a-zA-Z0-9_])'
    return t

def t_ID(t):
    r'[_a-zA-Z][_a-zA-Z0-9]*'
    return t

def t_ERRO(t):
    r'[a-zA-Z0-9_][a-zA-Z0-9_]*[a-zA-Z0-9_](?![a-zA-Z0-9_])'
    return t



# Ignora espaços e tabulações
t_ignore = ' \t'

def t_error(t):
    mensagem = f"| Caractere inválido: '{t.value[0]}'"
    print(f"{mensagem:<72}|")
    t.lexer.skip(1)

def t_NOVA_LINHA(t):
    r'\n+'
    t.lexer.lineno += len(t.value)
   
# analisador lexico em ação 
lexer = lex.lex()