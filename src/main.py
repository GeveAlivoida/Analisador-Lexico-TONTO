from lexer import lexer
from parser import parser, exibir_tabela_sintese

# testar os arquivo
caminho_arquivo  = "testes/bandas_certo.tonto"

# realizar a leitura do arquivo tonto
with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
    codigo = arquivo.read()

#reinicia o contador de linhas 
lexer.lineno = 1

#executar a analise sintática
parser.parse(codigo, lexer=lexer)

# Exibe a tabela de síntese ao finalizar a análise com sucesso
exibir_tabela_sintese()