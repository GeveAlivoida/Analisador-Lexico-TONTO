# Analisador Semântico para TONTO (Textual Ontology Language)

**Disciplina:** Compiladores — UFERSA/CCEN/Departamento de Computação   
**Professor:** Patrício de Alencar Silva    
**Ferramenta:** Python e PLY (Python Lex-Yacc)   
**Integrantes**: João Vitor Russo, Alian Aguiar, Francisco Tavares

## 1. Objetivo

Este projeto implementa um analisador semântico para a linguagem TONTO. Ele utiliza as informações armazenadas na tabela de síntese pelo analisador sintático, implementado na segunda unidade, para reconhecer e validar padrões de projeto de ontologias (Ontology Design Patterns — ODPs).

O analisador verifica as dependências entre classes, especializações, relações, cardinalidades e conjuntos de generalização (`gensets`), de acordo com os modelos canônicos apresentados na disciplina.

1. **Padrões completos** — estruturas que atendem às regras de validação implementadas.
2. **Padrões incompletos** — estruturas que apresentam inconsistências ou elementos ausentes, identificadas por meio de sobrecarga.
3. **Tratamento de erros** — apresentação dos problemas encontrados e aplicação de coerção nos casos previstos pela implementação.

## 2. Estrutura do projeto

```text
.
├── README.md
├── README_ANALISADOR_SINTATICO.md
├── README_ANALISADOR_SEMANTICO.md
├── requirements.txt
├── testes/
│   ├── DesignPatterns/               # Exemplos dos seis padrões de projeto
│   ├── Proprios/                     # Testes próprios corretos e incorretos
│   ├── Car/
│   ├── FoodAllergy/
│   ├── Hospital/
│   ├── Pizzaria/
│   └── TDAH/
└── src/
    ├── lexer.py                      # Definição dos tokens e expressões regulares
    ├── parser.py                     # Regras sintáticas e construção da tabela de síntese
    ├── semantico.py                  # Regras de validação dos padrões ontológicos
    └── main.py                       # Integração dos três analisadores e execução dos testes
```

### Como executar

Na pasta raiz do projeto, instale a dependência e execute o arquivo `main.py`:

```bash
python -m pip install -r requirements.txt
python src/main.py
```

Para selecionar outro arquivo de teste, altere a variável `caminho_arquivo` em `src/main.py`. Por exemplo:

```python
caminho_arquivo = "testes/DesignPatterns/Mode_Pattern.tonto"
```

O programa apresenta a tabela de síntese, o relatório de erros sintáticos e, quando não há erros sintáticos registrados, o relatório da análise semântica.

## 3. Padrões de projeto reconhecidos

**Subkind Pattern (`subkind`)**

Especializações de um mesmo `kind`, com pelo menos dois subkinds e gensets correspondentes. A restrição `disjoint` é exigida e `complete` é opcional.

**Role Pattern (`role`)**

Especializações de um mesmo `kind`, com pelo menos dois roles para o padrão agrupado e gensets correspondentes. A restrição `disjoint` não é aceita e `complete` é opcional.

**Phase Pattern (`phase`)**

Pelo menos duas phases que especializam um mesmo `kind`, com gensets correspondentes. A restrição `disjoint` é exigida e `complete` é opcional.

**Relator Pattern (`relator`)**

Pelo menos duas relações internas `mediation` com roles e uma relação externa `material` conectando os roles mediados. O modelo implementado verifica cardinalidades `[1..*]` nos dois extremos e conector `--`.

**Mode Pattern (`mode`)**

Relações `characterization` e `externalDependence`, internas ou externas com origem no mode, com destinos `kind`, conector `--` e cardinalidades canônicas `[1..*] -- [1]`. Também verifica a existência de destinos distintos.

**RoleMixin Pattern (`roleMixin`)**

Pelo menos dois roles que especializam o roleMixin, com classes-mãe `kind` e um par de roles associados a kinds diferentes. Exige um genset correspondente com `disjoint` e `complete`.

As regras acima descrevem os critérios adotados no código para reconhecimento dos modelos canônicos do trabalho, e não uma validação exaustiva de todas as construções da linguagem TONTO.

## 4. Arquivo `semantico.py` — Regras do analisador semântico

O arquivo `semantico.py` contém as funções responsáveis pela validação dos seis padrões de projeto. Diferentemente do analisador sintático, o semântico não define novas regras do PLY: ele consulta a tabela de síntese preenchida durante a análise sintática.

### Tabela de síntese

As informações utilizadas são organizadas em um dicionário Python. As classes são armazenadas em outro dicionário, indexado pelo nome da classe, permitindo consultar seus estereótipos e especializações. As relações e os gensets são armazenados em listas de registros.

**`pacote`:** Nome do pacote principal

**`importacoes`:** Pacotes importados

**`classes`:** Estereótipo, especializações, atributos, relações internas e linha de declaração das classes

**`relacoes_externas`:** Estereótipo, origem, destino, cardinalidades e conector das relações externas

**`gensets`:** Nome, classe geral, classes específicas e restrições `disjoint` e `complete`

**`enums` e `datatypes`:** Demais estruturas reconhecidas pelo sintático

### Funções de validação

**`validar_subkind()`:** Valida o Subkind Pattern.

**`validar_role()`:** Valida o Role Pattern.

**`validar_phase()`:** Valida o Phase Pattern.

**`validar_especializacao()`:** Implementa a lógica compartilhada entre Subkind, Role e Phase.

**`validar_relator()`:** Verifica mediações, relações materiais e os roles associados ao relator.

**`validar_mode()`:** Busca classes mode e verifica suas relações de caracterização e dependência externa.

**`validar_rolemixin()`:** Busca classes roleMixin, verifica roles, classes-mãe e gensets correspondentes.

**`analisar_semantica()`:** Executa os seis validadores, reúne os resultados e apresenta o relatório.

Um exemplo da lógica de implementação pode ser observado no Mode Pattern. Inicialmente, foram definidos os dois estereótipos de relação utilizados no padrão:

```python
TIPOS_MODE = ('characterization', 'externalDependence')
```

Em seguida, a função `obter_relacoes_mode()` seleciona as relações internas e externas relevantes para a classe analisada:

```python
def obter_relacoes_mode(tabela, nome, dados):
    return [r for r in dados['relacoes_internas']
            if r['estereotipo'] in TIPOS_MODE] + [
        r for r in tabela['relacoes_externas']
        if r['origem'] == nome and r['estereotipo'] in TIPOS_MODE
    ]
```

A função `verificar_mode()` recebe essas relações, verifica a existência dos tipos obrigatórios, os destinos, os conectores e as cardinalidades e retorna uma lista de erros. A função `validar_mode()` utiliza essa lista para registrar o padrão como completo ou incompleto e, quando possível, revalidar uma cópia corrigida.

No RoleMixin Pattern, a função `obter_roles()` seleciona os roles que especializam diretamente o roleMixin. A função `verificar_roles()` consulta as classes-mãe e verifica se existem dois roles distintos associados a kinds diferentes. Por fim, `verificar_gensets_rolemixin()` verifica se um genset correspondente reúne os roles encontrados e possui as restrições previstas.

### Integração dos analisadores

Após a leitura do arquivo TONTO, o `main.py` executa o parser e encaminha a tabela de síntese para o analisador semântico:

```python
if not relatorio_erros:
    analisar_semantica(
        tabela_sintese,
        aplicar_coercao=True
    )
else:
    print("Corrija os erros sintáticos antes da análise semântica.")
```

## 5. Arquivos de teste

A pasta `testes/DesignPatterns/` contém os arquivos de exemplo dos seis padrões: `Subkind_Pattern.tonto`, `Role_Pattern.tonto`, `Phase_Pattern.tonto`, `Relator_Pattern.tonto`, `Mode_Pattern.tonto` e `RoleMixin_Pattern.tonto`.

A pasta `testes/Proprios/` contém exemplos destinados à verificação das regras semânticas:

**`subkind_role_certo.tonto`:** Reconhecer Subkind e Role Patterns completos.

**`subkind_errado.tonto`:** Identificar a ausência de `disjoint` no genset de subkinds.

**`role_errado.tonto`:** Identificar o uso de `disjoint` no genset de roles.

**`role_incompleto.tonto`:** Identificar um Role Pattern sem genset correspondente.

**`mode_rolemixin_certo.tonto`:** Reconhecer Mode e RoleMixin Patterns completos.

**`mode_rolemixin_errado.tonto`:** Identificar cardinalidade divergente no Mode e ausência de `disjoint` e `complete` no RoleMixin, demonstrando a coerção.

Os demais arquivos do projeto permitem exercitar os analisadores em ontologias de diferentes domínios.

## 6. Tratamento de erros

### Sobrecarga

A sobrecarga foi implementada utilizando `singledispatch`, da biblioteca padrão do Python. Foram criadas duas classes de resultados, `PadraoCompleto` e `PadraoIncompleto`, utilizando `dataclass`.

A função `registrar_resultado()` escolhe qual estrutura instanciar de acordo com a lista de erros:

```python
def registrar_resultado(padrao, nome, dados, erros):
    linha = dados['linha']
    if erros:
        return reconhecer_padrao(PadraoIncompleto(padrao, nome, linha, erros))
    return reconhecer_padrao(PadraoCompleto(padrao, nome, linha))
```

A função `reconhecer_padrao()` utiliza o tipo do objeto recebido para selecionar a implementação correspondente em tempo de execução. Assim, os seis validadores utilizam a mesma estrutura de classificação e registro dos resultados.

### Coerção

A coerção foi implementada por meio de ajustes em uma cópia das estruturas reconhecidas, utilizando `deepcopy`. A função `corrigir_campo()` registra o elemento modificado, sua linha, o campo alterado e os valores anterior e posterior. A função `concluir_coercao()` registra as correções e o resultado da nova validação.

**Subkind:** Inclusão de `disjoint` no genset correspondente.

**Role:** Remoção de `disjoint` do genset correspondente.

**Phase:** Inclusão de `disjoint` no genset correspondente.

**Relator:** Nesta versão, apenas identificação e apresentação dos erros.

**Mode:** Normalização de `[1..1]` para `[1]` e ajuste opcional das cardinalidades ao modelo canônico.

**RoleMixin:** Inclusão de `disjoint` e `complete` no genset correspondente.

Os ajustes canônicos dependem de `aplicar_coercao=True` e das condições estruturais de cada validador. A normalização equivalente de `[1..1]` para `[1]` no Mode pode ocorrer mesmo com essa opção desativada. A coerção não altera a tabela de síntese original nem reescreve o arquivo TONTO. Quando não é possível corrigir o padrão pelas regras implementadas, os erros são apresentados ao usuário para revisão manual.

### Exemplo de saída

Ao utilizar `testes/Proprios/mode_rolemixin_errado.tonto` com a coerção habilitada, o relatório apresenta resultados como:

```text
Mode Pattern - INCOMPLETO
Classe: Afeicao | Linha: 6
  - ERRO: @characterization, linha 7: esperado [1..*] -- [1] no modelo canônico.
  - COERÇÃO (linha 7, characterization): cardinalidade_destino: 0..1 -> 1
  Status após coerção na cópia: COMPLETO

RoleMixin Pattern - INCOMPLETO
Classe: Cliente | Linha: 11
  - ERRO: O modelo canônico usa disjoint e complete no genset correspondente.
  - COERÇÃO (linha 15, TiposDeCliente): disjoint: False -> True
  - COERÇÃO (linha 15, TiposDeCliente): complete: False -> True
  Status após coerção na cópia: COMPLETO
```

### Limitações conhecidas

- As validações utilizam a tabela local do arquivo analisado, sem resolver automaticamente os conceitos de outros pacotes ou heranças indiretas.
- A coerção ainda não foi implementada no Relator Pattern.
- A detecção de uma phase isolada sem genset e de especializações cuja classe-mãe existe, mas não é `kind`, precisa de refinamento.
- O arquivo `DesignPatterns/RoleMixin_Pattern.tonto` não declara a especialização dos roles em relação ao roleMixin; por isso, é identificado como incompleto pela implementação atual.
- As correções de cardinalidade e das restrições de genset são ajustes ao modelo canônico adotado e podem alterar o significado da ontologia, devendo ser revisadas pelo usuário.

## 7. Referências

- Documentação da ferramenta [Tonto de Matheus Lenke](https://matheuslenke.github.io/tonto-docs/).
- Enunciado do trabalho de Análise Semântica para a Linguagem TONTO — Compiladores, UFERSA.
