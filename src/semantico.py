# Analisador semântico TONTO.
# Contrato: cada validador recebe tabela_sintese e retorna uma lista
# de dicionários com padrao, classe, linha, completo e erros.

from copy import deepcopy
from dataclasses import dataclass
from functools import singledispatch

# 3. Phase Pattern
def validar_phase(tabela, aplicar_coercao=False):
    return validar_especializacao(tabela, 'phase', aplicar_coercao)


# 4. Relator Pattern
def validar_relator(tabela):
    resultados = []
    classes = tabela['classes']
    
    for nome, dados in classes.items():
        if dados['estereotipo'] != 'relator':
            continue
        #print("Relator encontrado: ", nome)

        mediacoes = []
        erros = []

        for relacao in dados['relacoes_internas']:
            if relacao['estereotipo'] != 'mediation':
                continue
            mediacoes.append(relacao)
        if len(mediacoes) < 2:
            erros.append(f'São necessárias pelo menos duas relações mediation para o relator {nome}.')

        for relacao in mediacoes:
            destino = relacao['destino']
            # verifica se o destino existe e é do estereótipo role
            if destino not in classes:
                erros.append(f'Destino {destino} não foi declarado.')
                continue
            elif classes[destino]['estereotipo'] != 'role':
                erros.append(f'Destino {destino} deve ser do estereótipo role.')
                continue
            
            maes = classes[destino]['especializa'] or []

            # Verifica se o role possui exatamente uma classe-mãe do tipo kind
            if not maes:
                erros.append(f'Role {destino} não possui classe-mãe.')
                continue
            if len(maes) != 1:
                erros.append(f'Role {destino} deve especializar apenas um kind.')
                continue
            mae = maes[0]
            if mae not in classes:
                erros.append(f'Classe-mãe {mae} do role {destino} não foi declarada.')
            elif classes[mae]['estereotipo'] != 'kind':
                erros.append(f'Role {destino} não possui classe-mãe kind.')

            # Verifica cardinalidades da relação mediation
            if relacao['cardinalidade_origem'] != '1..*':
                erros.append(f'Relação mediation do relator {nome} deve ter cardinalidade [1..*] na origem.')
            if relacao['cardinalidade_destino'] != '1..*':
                erros.append(f'Relação mediation do relator {nome} deve ter cardinalidade [1..*] no destino.')
            if relacao['conector'] != '--':
                erros.append(f'Relação mediation do relator {nome} deve ter conector "--".')


        roles_mediados = {
            relacao['destino']
            for relacao in mediacoes
        }

        materiais = []

        for relacao_externa in tabela['relacoes_externas']:
            if relacao_externa['estereotipo'] == 'material':
                materiais.append(relacao_externa)

        if not materiais:
            erros.append(
                f'Relator {nome} não possui relação material.'
            )
        else:
            material_correta = False

            for material in materiais:
                extremos = {
                    material['origem'],
                    material['destino']
                }

                if extremos == roles_mediados:
                    material_correta = True

                    if material['conector'] != '--':
                        erros.append(
                            f'Relação material do relator {nome} deve ter conector "--".'
                        )
                    if material['cardinalidade_origem'] != '1..*':
                        erros.append(
                            f'Relação material do relator {nome} deve ter cardinalidade [1..*] na origem.'
                        )
                    if material['cardinalidade_destino'] != '1..*':
                        erros.append(
                            f'Relação material do relator {nome} deve ter cardinalidade [1..*] no destino.'
                        )
                    break

            if not material_correta:
                erros.append(
                    f'A relação material do relator {nome} '
                    f'deve conectar os roles mediados.'
                )

        resultado = registrar_resultado('Relator Pattern', nome, dados, erros)
        resultados.append(resultado)

    return resultados


# ------------------------------------------------------------
# SOBRECARGA: duas implementações da mesma operação, escolhidas
# em tempo de execução pelo tipo da estrutura reconhecida.
# ------------------------------------------------------------
@dataclass
class PadraoCompleto:
    padrao: str
    classe: str
    linha: int


@dataclass
class PadraoIncompleto(PadraoCompleto):
    erros: list


@singledispatch
def reconhecer_padrao(estrutura):
    raise TypeError('Tipo de padrão não suportado.')


@reconhecer_padrao.register(PadraoCompleto)
def reconhecer_completo(estrutura):
    return {
        'padrao': estrutura.padrao,
        'classe': estrutura.classe,
        'linha': estrutura.linha,
        'completo': True,
        'erros': []
    }


@reconhecer_padrao.register(PadraoIncompleto)
def reconhecer_incompleto(estrutura):
    return {
        'padrao': estrutura.padrao,
        'classe': estrutura.classe,
        'linha': estrutura.linha,
        'completo': False,
        'erros': estrutura.erros
    }


def registrar_resultado(padrao, nome, dados, erros):
    linha = dados['linha']
    if erros:
        return reconhecer_padrao(PadraoIncompleto(padrao, nome, linha, erros))
    return reconhecer_padrao(PadraoCompleto(padrao, nome, linha))


# ------------------------------------------------------------
# COERÇÃO: modifica uma cópia da estrutura, registra a alteração
# e permite validar novamente. Não altera a tabela original nem
# o arquivo .tonto. Mudanças de significado exigem opção explícita.
# ------------------------------------------------------------
def corrigir_campo(estrutura, campo, valor, correcoes):
    anterior = estrutura[campo]
    if anterior == valor:
        return
    estrutura[campo] = valor
    correcoes.append({
        'linha': estrutura['linha'],
        'elemento': estrutura.get('estereotipo') or estrutura.get('nome'),
        'campo': campo,
        'antes': anterior,
        'depois': valor
    })


def concluir_coercao(resultado, correcoes, erros_restantes, estrutura_corrigida):
    resultado['correcoes'] = correcoes
    resultado['completo_apos_coercao'] = not erros_restantes
    resultado['erros_apos_coercao'] = erros_restantes
    resultado['estrutura_corrigida'] = estrutura_corrigida if correcoes else None
    return resultado

# ------------------------------------------------------------
# BASE COMUM: SUBKIND PATTERN e ROLE PATTERN
# kind + filhos que o especializam + genset sobre os filhos.
# ------------------------------------------------------------
REGRAS_ESPECIALIZACAO = {
    'subkind': {
        'padrao': 'Subkind Pattern',
        'estereotipo': 'subkind',
        'singular': 'subkind',
        'rotulo': 'subkinds',
        'disjoint_obrigatorio': True,   # "disjoint" se aplica a subkinds
        'minimo_tentativa': 1,          # 1 subkind já indica tentativa de padrão
    },
    'role': {
        'padrao': 'Role Pattern',
        'estereotipo': 'role',
        'singular': 'role',
        'rotulo': 'roles',
        'disjoint_obrigatorio': False,  # "disjoint" não se aplica a roles
        'minimo_tentativa': 2,          # 1 role isolado pertence a Relator/RoleMixin
    },
    'phase': {
        'padrao': 'Phase Pattern',
        'estereotipo': 'phase',
        'singular': 'phase',
        'rotulo': 'phases',
        'disjoint_obrigatorio': True,  
        'minimo_tentativa': 2,          
    }
}

def obter_especializacoes(classes, kind, estereotipo):
    # Classes do estereótipo que especializam diretamente o kind.
    return {n: d for n, d in classes.items()
            if d['estereotipo'] == estereotipo
            and kind in (d['especializa'] or [])}

def gensets_relevantes(gensets, kind, filhos):
    # Gensets cujo general é o kind e que citam ao menos um dos filhos.
    return [g for g in gensets
            if g['general'] == kind and set(g['specifics']) & set(filhos)]

def e_tentativa_de_padrao(filhos, gensets, regra):
    if not filhos:
        return False
    return len(filhos) >= regra['minimo_tentativa'] or bool(gensets)

def verificar_especializacoes(kind, filhos, gensets, regra, verificar_disjoint=True):
    erros = []
    rotulo = regra['rotulo']

    if len(filhos) < 2:
        erros.append(f'São necessários pelo menos dois {rotulo} que especializem {kind}.')

    if not gensets:
        erros.append(f'Genset ausente: declare um genset com general {kind} e specifics {rotulo}.')
        return erros

    cobertos = set()
    for g in gensets:
        local = f'genset {g["nome"]}, linha {g["linha"]}'
        especificos = g['specifics']

        # set não aceita repetidos
        if len(especificos) != len(set(especificos)):
            erros.append(f'{local}: specifics com repetição.')
        for e in dict.fromkeys(especificos):
            if e not in filhos:
                erros.append(f'{local}: {e} não é {regra["singular"]} de {kind}.')
        cobertos.update(e for e in especificos if e in filhos)

        if verificar_disjoint and g['disjoint'] != regra['disjoint_obrigatorio']:
            if regra['disjoint_obrigatorio']:
                erros.append(f'{local}: disjoint é obrigatório para {rotulo}.')
            else:
                erros.append(f'{local}: disjoint não se aplica a {rotulo}.')

    for filho in filhos:
        if filho not in cobertos:
            erros.append(f'{filho} não aparece em nenhum genset de {kind}.')
    return erros

def verificar_orfaos(classes, regra):
    # Subkind/role sem classe-mãe resulta em padrão incompleto.
    resultados = []
    for nome, dados in classes.items():
        if dados['estereotipo'] != regra['estereotipo']:
            continue
        maes = dados['especializa'] or []
        if not maes:
            erros = [f'{nome} não especializa nenhum kind.']
        elif not any(m in classes for m in maes):
            erros = [f'{nome}: classe-mãe {m} não resolvida na tabela local.'
                     for m in maes]
        else:
            continue
        resultado = registrar_resultado(regra['padrao'], nome, dados, erros)
        resultados.append(concluir_coercao(resultado, [], erros, None))
    return resultados

def validar_especializacao(tabela, chave, aplicar_coercao=False):
    regra = REGRAS_ESPECIALIZACAO[chave]
    classes = tabela['classes']
    resultados = []

    for nome, dados in classes.items():
        if dados['estereotipo'] != 'kind':
            continue

        filhos = obter_especializacoes(classes, nome, regra['estereotipo'])
        gensets = gensets_relevantes(tabela['gensets'], nome, filhos)
        if not e_tentativa_de_padrao(filhos, gensets, regra):
            continue

        # Sobrecarga: PadraoCompleto x PadraoIncompleto via registrar_resultado.
        erros = verificar_especializacoes(nome, filhos, gensets, regra)
        resultado = registrar_resultado(regra['padrao'], nome, dados, erros)

        # Coerção em cópia: só ajusta o "disjoint" de um genset único e
        # inequívoco, e apenas se não houver outro problema estrutural.
        copia = deepcopy(gensets)
        correcoes = []
        estruturais = verificar_especializacoes(
            nome, filhos, copia, regra, verificar_disjoint=False)
        if aplicar_coercao and not estruturais and len(copia) == 1:
            corrigir_campo(copia[0], 'disjoint',
                           regra['disjoint_obrigatorio'], correcoes)

        restantes = verificar_especializacoes(nome, filhos, copia, regra)
        resultados.append(concluir_coercao(resultado, correcoes, restantes, copia))

    resultados.extend(verificar_orfaos(classes, regra))
    resultados.sort(key=lambda r: r['linha'])   # saída por linha de código
    return resultados

# ------------------------------------------------------------
# 1. SUBKIND PATTERN
# ------------------------------------------------------------
def validar_subkind(tabela, aplicar_coercao=False):
    return validar_especializacao(tabela, 'subkind', aplicar_coercao)

# ------------------------------------------------------------
# 2. ROLE PATTERN
# ------------------------------------------------------------
def validar_role(tabela, aplicar_coercao=False):
    return validar_especializacao(tabela, 'role', aplicar_coercao)

# ------------------------------------------------------------
# 5. MODE PATTERN
# ------------------------------------------------------------
TIPOS_MODE = ('characterization', 'externalDependence')


def obter_relacoes_mode(tabela, nome, dados):
    # Também aceita relações externas quando o mode é a origem.
    return [r for r in dados['relacoes_internas']
            if r['estereotipo'] in TIPOS_MODE] + [
        r for r in tabela['relacoes_externas']
        if r['origem'] == nome and r['estereotipo'] in TIPOS_MODE
    ]


def verificar_mode(relacoes, classes, verificar_cardinalidades=True):
    erros = []
    for tipo in TIPOS_MODE:
        encontradas = [r for r in relacoes if r['estereotipo'] == tipo]
        if not encontradas:
            erros.append(f'Relação @{tipo} ausente. Declare a relação e seu destino.')
            continue

        for rel in encontradas:
            destino = rel['destino']
            local = f'@{tipo}, linha {rel["linha"]}'
            if destino not in classes:
                erros.append(f'{local}: destino {destino} não resolvido na tabela local.')
            elif classes[destino]['estereotipo'] != 'kind':
                erros.append(f'{local}: {destino} deve ser kind no modelo canônico.')

            if rel['conector'] != '--':
                erros.append(f'{local}: esperado o conector de associação -- no modelo canônico.')

            if verificar_cardinalidades and (
                rel['cardinalidade_origem'] != '1..*' or
                rel['cardinalidade_destino'] not in ('1', '1..1')
            ):
                erros.append(f'{local}: esperado [1..*] -- [1] no modelo canônico.')

    caracterizados = {r['destino'] for r in relacoes
                      if r['estereotipo'] == 'characterization'}
    dependencias = {r['destino'] for r in relacoes
                    if r['estereotipo'] == 'externalDependence'}
    if caracterizados and dependencias and not any(
        a != b for a in caracterizados for b in dependencias
    ):
        erros.append('O modelo canônico exige destinos distintos para as duas relações.')
    return erros


def validar_mode(tabela, aplicar_coercao=False):
    resultados = []
    classes = tabela['classes']

    for nome, dados in classes.items():
        if dados['estereotipo'] != 'mode':
            continue

        relacoes = obter_relacoes_mode(tabela, nome, dados)
        erros = verificar_mode(relacoes, classes)
        resultado = registrar_resultado('Mode Pattern', nome, dados, erros)

        # A coerção trabalha em uma cópia das relações.
        copia = deepcopy(relacoes)
        correcoes = []
        for rel in copia:
            # [1..1] e [1] possuem o mesmo significado.
            if rel['cardinalidade_destino'] == '1..1':
                corrigir_campo(rel, 'cardinalidade_destino', '1', correcoes)

        # Ajuste canônico opcional: só se as duas relações existirem,
        # forem inequívocas e não houver outros problemas estruturais.
        if (aplicar_coercao and len(copia) == 2 and
                not verificar_mode(copia, classes, verificar_cardinalidades=False)):
            for rel in copia:
                corrigir_campo(rel, 'cardinalidade_origem', '1..*', correcoes)
                corrigir_campo(rel, 'cardinalidade_destino', '1', correcoes)

        restantes = verificar_mode(copia, classes)
        resultados.append(concluir_coercao(resultado, correcoes, restantes, copia))

    return resultados


# ------------------------------------------------------------
# 6. ROLEMIXIN PATTERN
# ------------------------------------------------------------
def obter_roles(tabela, nome):
    classes = tabela['classes']
    return {n: dados for n, dados in classes.items()
            if dados['estereotipo'] == 'role'
            and nome in (dados['especializa'] or [])}


def verificar_roles(roles, classes):
    erros = []
    if len(roles) < 2:
        erros.append('São necessários pelo menos dois roles que especializem o roleMixin.')

    kinds_por_role = {}
    for nome_role, dados in roles.items():
        maes = dados['especializa'] or []
        kinds = {mae for mae in maes if mae in classes
                 and classes[mae]['estereotipo'] == 'kind'}
        kinds_por_role[nome_role] = kinds
        if not kinds:
            erros.append(f'{nome_role} não possui classe-mãe kind resolvida na tabela local.')
        for mae in maes:
            if mae not in classes:
                erros.append(f'{nome_role}: classe-mãe {mae} não resolvida na tabela local.')

    # Verifica um par real de roles diferentes com kinds diferentes.
    nomes = list(kinds_por_role)
    distintos = any(
        kind_a != kind_b
        for i, role_a in enumerate(nomes)
        for role_b in nomes[i + 1:]
        for kind_a in kinds_por_role[role_a]
        for kind_b in kinds_por_role[role_b]
    )
    if not distintos:
        erros.append('Dois roles distintos devem herdar de kinds diferentes.')
    return erros


def gensets_correspondentes(gensets, roles):
    return [g for g in gensets if set(g['specifics']) == set(roles)
            and len(g['specifics']) == len(roles)]


def verificar_gensets_rolemixin(gensets, roles):
    if not gensets:
        return ['Genset correspondente ausente.']
    correspondentes = gensets_correspondentes(gensets, roles)
    if not correspondentes:
        return ['Nenhum genset lista exatamente os roles encontrados, sem repetição.']
    if not any(g['disjoint'] and g['complete'] for g in correspondentes):
        return ['O modelo canônico usa disjoint e complete no genset correspondente.']
    return []


def validar_rolemixin(tabela, aplicar_coercao=False):
    resultados = []
    classes = tabela['classes']

    for nome, dados in classes.items():
        if dados['estereotipo'] != 'roleMixin':
            continue

        roles = obter_roles(tabela, nome)
        gensets = [g for g in tabela['gensets'] if g['general'] == nome]
        erros_roles = verificar_roles(roles, classes)
        erros = erros_roles + verificar_gensets_rolemixin(gensets, roles)
        resultado = registrar_resultado('RoleMixin Pattern', nome, dados, erros)

        copia = deepcopy(gensets)
        correcoes = []
        correspondentes = gensets_correspondentes(copia, roles)

        # Não inventa roles, kinds ou gensets. Ajusta apenas restrições
        # de um genset já existente e inequívoco, com opção explícita.
        if aplicar_coercao and not erros_roles and len(correspondentes) == 1:
            genset = correspondentes[0]
            corrigir_campo(genset, 'disjoint', True, correcoes)
            corrigir_campo(genset, 'complete', True, correcoes)

        restantes = erros_roles + verificar_gensets_rolemixin(copia, roles)
        resultados.append(concluir_coercao(resultado, correcoes, restantes, copia))

    return resultados


# ------------------------------------------------------------
# Integração e apresentação dos seis padrões.
# ------------------------------------------------------------
def analisar_semantica(tabela, aplicar_coercao=False):
    resultados = []
    pendentes = []

    validadores = [
        ('Subkind Pattern', lambda t: validar_subkind(t, aplicar_coercao)),
        ('Role Pattern', lambda t: validar_role (t, aplicar_coercao)),
        ('Phase Pattern', lambda t: validar_phase(t, aplicar_coercao)),
        ('Relator Pattern', validar_relator),
        ('Mode Pattern', lambda t: validar_mode(t, aplicar_coercao)),
        ('RoleMixin Pattern', lambda t: validar_rolemixin(t, aplicar_coercao))
    ]

    for nome, validar in validadores:
        resultado = validar(tabela)
        if resultado is None:
            pendentes.append(nome)
        else:
            resultados.extend(resultado)

    print('\n' + '=' * 50)
    print('            ANÁLISE SEMÂNTICA - TONTO')
    print('=' * 50)

    if not resultados:
        print('Nenhum padrão encontrado entre os validadores implementados.')

    for resultado in resultados:
        status = 'COMPLETO' if resultado['completo'] else 'INCOMPLETO'
        print(f"\n{resultado['padrao']} - {status}")
        print(f"Classe: {resultado['classe']} | Linha: {resultado['linha']}")
        for erro in resultado['erros']:
            print(f'  - ERRO: {erro}')
        correcoes = resultado.get('correcoes', [])
        if correcoes:
            for c in correcoes:
                print(f"  - COERÇÃO (linha {c['linha']}, {c['elemento']}): "
                      f"{c['campo']}: {c['antes']} -> {c['depois']}")
            status_final = ('COMPLETO' if resultado['completo_apos_coercao']
                            else 'INCOMPLETO')
            print(f'  Status após coerção na cópia: {status_final}')
            for erro in resultado['erros_apos_coercao']:
                print(f'  - ERRO REMANESCENTE: {erro}')
        elif not resultado['completo']:
            print('  Nenhuma coerção aplicada. Revise os erros indicados.')

    if pendentes:
        print('\nValidações ainda não implementadas: ' + ', '.join(pendentes))
    if not aplicar_coercao:
        print('\nCoerções que alteram o modelo canônico estão desativadas.')
    print('=' * 50)
    return resultados
