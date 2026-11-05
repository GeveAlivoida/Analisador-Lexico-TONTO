# Analisador Sintático para TONTO (Textual Ontology Language)

**Disciplina:** Compiladores — UFERSA/CCEN/Departamento de Computação   
**Professor:** Patrício de Alencar Silva    
**Ferramenta:** PLY (Python Lex-Yacc)   
**Integrantes**: João Vitor Russo, Alian Aguiar, Francisco Tavares

## 1. Objetivo

Este projeto implementa um analisador sintático para a linguagem TONTO. Ele utiliza os tokens reconhecidos pelo
analizador léxico, implementado na primeira unidade, para analisar as declarações das estruturas da linguagem.

1. **Tabela de síntese** — reune as informações identificadas durante a análise sintática do arquivo tonto.

## 2. Estrutura do projeto

```
.
├── testes/
    ├── bandas_certo.tonto       # Código válido contendo ontologia de bandas e instrumentos
    ├── bandas_errado.tonto      # Mesma ontologia mas com erros intencionais para testar tratamento de erro
    ├── musica.tonto             # Ontologia sobre música, com datatypes e generalization sets, importada por bandas_certo
    ├── teste_sintatico.tonto    # Teste de classes e datatype
    └── testeEnumDatatype.tonto  # Teste de Enums e datatypes
└── src/
    ├── lexer.py                 # Definição dos tokens e expressões regulares
    ├── main.py                  # Execução do analizador sintático sobre os arquivos de teste e impressão dos relatórios
    ├── parser.py                # Contém todas as regras do analisador sintático
```

## 3. Categorias de tokens reconhecidas

O analisador léxico reconhece os seguintes tokens da linguagem TONTO:

| Token | Categoria | Descrição | Exemplos |
|---|---|---|---|
| `ENUM` | Palavra-chave | Inicia uma declaração de enumeração | `enum` |
| `DATATYPE` | Palavra-chave | Inicia uma declaração de tipo de dado | `datatype` |
| `PACKAGE` | Palavra-chave | Declara o pacote principal | `package` |
| `IMPORT` | Palavra-chave | Importa outro pacote ou modelo | `import` |
| `GENSET` | Palavra-chave | Inicia um conjunto de generalização | `genset` |
| `DISJOINT` | Restrição de genset | Indica que as especializações são disjuntas | `disjoint` |
| `COMPLETE` | Restrição de genset | Indica que o conjunto é completo | `complete` |
| `WHERE` | Palavra-chave | Introduz a forma curta de um genset | `where` |
| `GENERAL` | Palavra-chave | Identifica o elemento geral de um genset | `general` |
| `SPECIFICS` | Palavra-chave | Identifica os elementos específicos de um genset | `specifics` |
| `SPECIALIZES` | Palavra-chave | Indica especialização ou herança | `specializes` |
| `RELATION` | Palavra-chave | Inicia uma relação externa | `relation` |
| `ESTEREOTIPO_CLASSE` | Estereótipo de classe | Representa categorias ontológicas de classes | `kind`, `role`, `phase`, `category` |
| `ESTEREOTIPO_RELACAO` | Estereótipo de relação | Representa tipos ontológicos de relações | `material`, `mediation`, `characterization` |
| `PALAVRA_RESERVADA` | Palavra reservada genérica | Regra auxiliar usada para reconhecer palavras reservadas antes de reclassificá-las | `package`, `genset`, `specializes` |
| `TIPO_NATIVO` | Tipo primitivo | Representa tipos básicos de dados | `number`, `string`, `boolean`, `date`, `time` |
| `META_ATRIBUTO` | Metapropriedade | Modifica o comportamento de atributos ou relações | `ordered`, `const`, `derived`, `subsets` |
| `NOVO_TIPO` | Tipo definido pelo usuário | Identifica nomes que terminam em `DataType` | `CPFDataType`, `EnderecoDataType` |
| `CLASSE` | Identificador de classe | Nome iniciado por letra maiúscula | `Pessoa`, `Banda`, `Instrumento` |
| `RELACAO` | Identificador de relação ou atributo | Nome iniciado por letra minúscula | `toca`, `nome`, `descricao` |
| `INSTANCIA` | Identificador de instância | Nome que termina com um ou mais números | `banda1`, `Pessoa02` |
| `ID` | Identificador genérico | Nome que não se encaixa nas categorias específicas anteriores | `_codigo`, `valorInterno` |
| `NUMERO` | Literal numérico | Representa números inteiros | `0`, `1`, `123` |
| `ARROBA` | Símbolo de relação | Indica o início de um estereótipo de relação | `@` |
| `ABRE_COLCHETE` | Símbolo de cardinalidade | Inicia uma cardinalidade | `[` |
| `FECHA_COLCHETE` | Símbolo de cardinalidade | Finaliza uma cardinalidade | `]` |
| `ASTERISCO` | Símbolo de cardinalidade | Representa quantidade ilimitada | `*` |
| `INTERVALO` | Operador de intervalo | Separa os limites de uma cardinalidade | `..` |
| `ASSOCIACAO` | Conector de relação | Representa uma associação | `--` |
| `AGREGACAO` | Conector de relação | Representa uma agregação | `<>--` |
| `AGREGACAO_INVERTIDA` | Conector de relação | Representa uma agregação invertida | `--<>` |
| `SIMBOLO` | Símbolo genérico | Captura símbolos que não possuem token específico | `(`, `)`, `.` |
| `ERRO` | Token de erro | Representa uma sequência malformada que não corresponde às regras válidas | identificador inválido |

### Símbolos mapeados

Alguns símbolos são convertidos diretamente para tokens específicos pelo dicionário `SIMBOLOS`:

| Símbolo | Token gerado | Função |
|---|---|---|
| `@` | `ARROBA` | Inicia um estereótipo de relação |
| `[` | `ABRE_COLCHETE` | Inicia uma cardinalidade |
| `]` | `FECHA_COLCHETE` | Finaliza uma cardinalidade |
| `*` | `ASTERISCO` | Representa quantidade ilimitada |
| `..` | `INTERVALO` | Define um intervalo |
| `--` | `ASSOCIACAO` | Representa associação |
| `<>--` | `AGREGACAO` | Representa agregação |
| `--<>` | `AGREGACAO_INVERTIDA` | Representa agregação invertida |

### Literais

Os símbolos abaixo são declarados em `literals`:

```python
literals = '{}:,'
```

## 4. Arquivo `parser.py` — Regras do analisador sintático

O arquivo `parser.py` contém as regras do analisador sintático do projeto. Ele é responsável por reconhecer pacotes, importações, classes, atributos, especializações, relações, cardinalidades, gensets, enumerações e datatypes.

Durante a análise, as informações reconhecidas são armazenadas em uma tabela de síntese, que organiza classes, relações, enumerações e datatypes. Ao final, a função `exibir_tabela_sintese()` apresenta um resumo estruturado da ontologia reconhecida, enquanto a função `p_error()` informa os erros sintáticos encontrados.

Um exemplo da lógica de implementação pode ser observado no reconhecimento das enumerações. Inicialmente, foi criado o símbolo não terminal `nome`, que permite utilizar diferentes tokens já existentes para representar os nomes das enumerações e de seus valores. Dessa forma, não foi necessário modificar a tabela de tokens do lexer.

```python
def p_nome_classe(p):
    "nome : CLASSE"
    p[0] = p[1]
```

A mesma lógica foi aplicada aos tokens `RELACAO`, `INSTANCIA`, `NOVO_TIPO`, `ID` e `TIPO_NATIVO`.

Em seguida, foram criadas as regras para formar a lista de valores das enumerações. Essa lista pode ser vazia, conter um único valor ou possuir uma sequência de valores separados por vírgulas.

Por fim, foi definida a regra geral para reconhecer uma enumeração. A ordem de leitura deve começar pelo token `ENUM`, seguido pelo símbolo não terminal `nome`, por uma chave de abertura, por uma lista opcional de valores e, finalmente, por uma chave de fechamento.

```python
def p_declaracao_enum_regra(p):
    "declaracao_enum : ENUM nome '{' lista_valores_enums_opcional '}'"

    p[0] = {
        "tipo": "enum",
        "nome": p[2],
        "valores": p[4]
    }

    print("Enum reconhecida:", p[0])
```

Uma lógica similar foi aplicada às demais declarações, respeitando as características específicas de cada estrutura.


## 5. Arquivos de teste

- **`bandas_certo.tonto`**: ontologia sintaticamente correta sobre bandas musicais, instrumentos e músicos. Exercita declarações de pacotes, importações, classes, especializações, atributos, enumerações, metaatributos (`derived`, `const`, `ordered`) e relações estereotipadas.

- **`bandas_errado.tonto`**: versão da mesma ontologia com erros intencionais, como palavras-chave grafadas incorretamente, nomes iniciados por números, caracteres inválidos como `&`, `$`, `#` e `%`, identificadores iniciados por `_` e símbolos malformados. É utilizada para validar o tratamento de erros léxicos e sintáticos.

- **`musica.tonto`**: ontologia sobre composição musical, com foco em datatypes compostos (`notaMusicalDataType`, `assinaturaTempoDataType`) e em um *generalization set* completo (`complete genset`).

- **`teste_sintatico.tonto`**: verifica a declaração de um pacote com uma classe contendo atributos de tipos nativos, tipos personalizados e metaatributos, além de vários datatypes sem corpo.

- **`testeEnumDatatype.tonto`**: verifica declarações de um pacote, enumerações e datatypes com e sem corpo, incluindo datatypes com especializações.

## 6. Tratamento de erros

O relatório de erros registra tokens inesperados durante a análise sintática, informando a linha, o valor e o tipo do token, além de uma sugestão de correção. Após identificar o erro, o parser tenta se recuperar e continuar a análise, armazenando todas as ocorrências em relatorio_erros. Ao final, exibir_relatorio_erros() apresenta os erros encontrados ou informa que a ontologia é válida quando não há problemas sintáticos.


## 7. Referências

Documentação da ferramenta Tonto de Matheus Lenke.