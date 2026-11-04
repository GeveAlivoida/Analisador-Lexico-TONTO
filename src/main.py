from src.lexer import lexer
from src.parser import parser

# testar os arquivo
caminho_arquivo  = "testes/testeEnumDatatype.tonto"

# realizar a leitura do arquivo tonto
with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
    codigo = arquivo.read()

#reinicia o contador de alinhas 
lexer.lineno=1

#executar a analise sintática
parser.parse(codigo, lexer=lexer )