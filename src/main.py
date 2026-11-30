from lexer import lexer
from parser import (
    parser,
    tabela_sintese,
    exibir_tabela_sintese,
    exibir_relatorio_erros,
    reiniciar_analise,
    relatorio_erros
)

from semantico import analisar_semantica

# Arquivo para teste
caminho_arquivo = "testes/Proprios/role_incompleto.tonto"

# Realizar a leitura do arquivo TONTO
with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
    codigo = arquivo.read()

# Reiniciar as informações
lexer.lineno = 1
reiniciar_analise()

# Executar a análise sintática
parser.parse(codigo, lexer=lexer)

# Exibir resultados da análise sintática
exibir_tabela_sintese()
exibir_relatorio_erros()

# Executar a análise semântica
if not relatorio_erros:
    analisar_semantica(
        tabela_sintese,
        aplicar_coercao=True
    )
else:
    print("Corrija os erros sintáticos antes da análise semântica.")