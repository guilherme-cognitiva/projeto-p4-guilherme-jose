import sys
from datetime import date

import cenario
from cenario import HOJE, horario, montar
from nucleo import (Aceito, Agenda, Agendamento, Horario, Recusado, Resultado,
                    agenda_do_dia, agendamentos_do_cliente, agendar, cancelar,
                    horarios_livres, remarcar)


# Cada caso e uma funcao pura


TERCA = date(2026, 10, 6)


def tentar_agendar(cliente: str, profissional: str, servico: str,
                   dia: date, inicio, esperado_aceito: bool, motivo_esperado=None) -> bool:
    resultado = agendar(montar(), cliente, profissional, servico, dia, inicio)
    match resultado:
        case Aceito():
            return esperado_aceito
        case Recusado(motivo=motivo):
            return (not esperado_aceito) and motivo == motivo_esperado


def t01_consultar_horarios() -> bool:
    esperados = (570, 660, 675, 690, 780, 795, 810, 825, 840, 855, 870, 885,
                 900, 915, 930, 945, 960, 975, 990, 1005, 1020, 1035, 1050)
    livres = horarios_livres(montar(), "P1", "S1", HOJE)
    return livres is not None and tuple(h.minutos for h in livres) == esperados


def t03_servico_longo() -> bool:
    match agendar(montar(), "C1", "P1", "S2", HOJE, horario(13)):
        case Recusado():
            return False
        case Aceito(agenda=depois):
            livres = horarios_livres(depois, "P1", "S1", HOJE)
            return all(not (13 * 60 <= h.minutos < 14 * 60 + 30) for h in livres)


def t04_cancelar() -> bool:
    match agendar(montar(), "C1", "P1", "S1", HOJE, horario(14)):
        case Recusado():
            return False
        case Aceito(agenda=depois):
            return isinstance(cancelar(depois, "AG-0002"), Aceito)


def t05_remarcar() -> bool:
    inicial = montar()
    match remarcar(inicial, "AG-0001", HOJE, horario(15)):
        case Recusado():
            return False
        case Aceito(agenda=depois, agendamento=remarcado):
            # Prova de imutabilidade
            return (remarcado.inicio == horario(15)
                    and depois.agendamento("AG-0001").inicio == horario(15)
                    and inicial.agendamento("AG-0001").inicio == horario(9))


def t06_agenda_do_dia() -> bool:
    do_dia = agenda_do_dia(montar(), "P1", HOJE)
    return (do_dia is not None and len(do_dia) == 1
            and do_dia[0].identificador == "AG-0001")


def t10_cliente_ocupado() -> bool:
    match agendar(montar(), "C1", "P1", "S1", HOJE, horario(15)):
        case Recusado():
            return False
        case Aceito(agenda=depois):
            segundo = agendar(depois, "C1", "P2", "S3", HOJE, horario(15, 15))
            match segundo:
                case Recusado(motivo=motivo):
                    return motivo == "CONFLITO_CLIENTE"
                case Aceito():
                    return False


def t13_dia_sem_expediente() -> bool:
    livres = horarios_livres(montar(), "P2", "S1", TERCA)
    return livres == ()


CASOS = (
    ("T01", "Consultar horarios livres", t01_consultar_horarios),
    ("T02", "Agendar em horario livre",
     lambda: tentar_agendar("C1", "P1", "S1", HOJE, horario(14), True)),
    ("T03", "Agendar servico longo", t03_servico_longo),
    ("T04", "Cancelar agendamento", t04_cancelar),
    ("T05", "Remarcar agendamento", t05_remarcar),
    ("T06", "Consultar a agenda do dia", t06_agenda_do_dia),
    ("T07", "Profissional nao executa o servico",
     lambda: tentar_agendar("C1", "P2", "S2", HOJE, horario(15), False, "SERVICO_NAO_OFERECIDO")),
    ("T08", "Servico nao cabe na jornada",
     lambda: tentar_agendar("C1", "P1", "S2", HOJE, horario(11), False, "FORA_DA_JORNADA")),
    ("T09", "Horario bloqueado",
     lambda: tentar_agendar("C1", "P1", "S1", HOJE, horario(10, 30), False, "CONFLITO_BLOQUEIO")),
    ("T10", "Cliente com dois atendimentos", t10_cliente_ocupado),
    ("T11", "Agendar quando o bloqueio termina",
     lambda: tentar_agendar("C1", "P1", "S1", HOJE, horario(11), True)),
    ("T12", "Atendimento termina no fim da jornada",
     lambda: tentar_agendar("C1", "P1", "S1", HOJE, horario(11, 30), True)),
    ("T13", "Consulta em dia sem expediente", t13_dia_sem_expediente),
    ("T14", "Horario fora da grade",
     lambda: tentar_agendar("C2", "P1", "S1", HOJE, horario(9, 20), False, "HORARIO_FORA_DA_GRADE")),
    ("T15", "Cliente inexistente",
     lambda: tentar_agendar("C9", "P1", "S1", HOJE, horario(14), False, "ENTIDADE_INEXISTENTE")),
)


def resultados() -> tuple[tuple[str, str, bool], ...]:
    """Funcao pura: roda os casos e devolve os resultados, sem imprimir nada."""
    return tuple((identificador, descricao, caso()) for identificador, descricao, caso in CASOS)


# Funções Puras

def formatar_data(dia: date) -> str:
    return dia.strftime("%d/%m/%Y")


def formatar_agendamento(agendamento: Agendamento) -> str:
    return (f"  {agendamento.identificador}  {formatar_data(agendamento.data)}"
            f"  {agendamento.intervalo}  {agendamento.cliente}"
            f"  {agendamento.profissional}  {agendamento.servico.codigo}")


def formatar_horarios(horarios: tuple[Horario, ...]) -> str:
    linhas = tuple(
        "  " + "  ".join(str(h) for h in horarios[i:i + 8])
        for i in range(0, len(horarios), 8)
    )
    return f"\nHorarios livres ({len(horarios)}):\n" + "\n".join(linhas)


def formatar_resultado(resultado: Resultado, acao: str) -> str:
    match resultado:
        case Aceito(agendamento=agendamento):
            return f"\n>> ACEITO - agendamento {agendamento.identificador} {acao}"
        case Recusado(motivo=motivo):
            return f"\n>> RECUSADO - {motivo}"


def formatar_relatorio(linhas: tuple[tuple[str, str, bool], ...]) -> str:
    corpo = "\n".join(f"[{i}] {d:42} {'PASSOU' if ok else 'FALHOU'}"
                      for i, d, ok in linhas)
    falhas = sum(1 for _, _, ok in linhas if not ok)
    fim = (f"\nRESULTADO: {len(linhas)} de {len(linhas)} casos passaram."
           if falhas == 0 else f"\nRESULTADO: {falhas} caso(s) falharam.")
    return "=== CASOS DE TESTE DA ETAPA 02 ===\n\n" + corpo + "\n" + fim


def seguir(agenda: Agenda, resultado: Resultado) -> Agenda:
    match resultado:
        case Aceito(agenda=nova):
            return nova
        case Recusado():
            return agenda


MENU = """
=== SISTEMA DE AGENDAMENTO (FUNCIONAL) ===
Data e hora atuais: {agora}

 1 - Consultar horarios livres
 2 - Agendar atendimento
 3 - Agenda do dia
 4 - Agendamentos de um cliente
 5 - Cancelar agendamento
 6 - Remarcar agendamento
 0 - Sair"""


# Funções Impuras

def ler(rotulo: str) -> str:
    return input(rotulo).strip()


def ler_data(rotulo: str):
    """Impura por ler o teclado. Devolve None quando o formato esta errado."""
    texto = ler(rotulo)
    partes = texto.split("/")
    if len(partes) != 3 or not all(parte.isdigit() for parte in partes):
        return None
    dia, mes, ano = (int(parte) for parte in partes)
    try:
        return date(ano, mes, dia)
    except ValueError:
        return None


def ler_horario(rotulo: str):
    texto = ler(rotulo)
    partes = texto.split(":")
    if len(partes) != 2 or not all(parte.isdigit() for parte in partes):
        return None
    hora, minuto = (int(parte) for parte in partes)
    if not (0 <= hora <= 23 and 0 <= minuto <= 59):
        return None
    return Horario(hora * 60 + minuto)


def recusar_entrada() -> None:
    print("\n>> RECUSADO - HORARIO_FORA_DA_GRADE")


def tela_consultar(agenda: Agenda) -> Agenda:
    print("\n--- CONSULTAR HORARIOS LIVRES ---")
    profissional = ler("Profissional: ")
    servico = ler("Servico: ")
    dia = ler_data("Dia (DD/MM/AAAA): ")
    if dia is None:
        recusar_entrada()
        return agenda

    livres = horarios_livres(agenda, profissional, servico, dia)
    if livres is None:
        print("\n>> RECUSADO - ENTIDADE_INEXISTENTE")
    elif livres == ():
        print("\nNenhum horario disponivel nesse dia.")
    else:
        print(formatar_horarios(livres))
    return agenda


def tela_agendar(agenda: Agenda) -> Agenda:
    print("\n--- AGENDAR ATENDIMENTO ---")
    profissional = ler("Profissional: ")
    servico = ler("Servico: ")
    dia = ler_data("Dia (DD/MM/AAAA): ")
    inicio = ler_horario("Horario (HH:MM): ") if dia is not None else None
    if dia is None or inicio is None:
        recusar_entrada()
        return agenda

    cliente = ler("Cliente: ")
    resultado = agendar(agenda, cliente, profissional, servico, dia, inicio)
    print(formatar_resultado(resultado, "confirmado"))
    return seguir(agenda, resultado)


def tela_listar(agenda: Agenda, por_cliente: bool) -> Agenda:
    if por_cliente:
        print("\n--- AGENDAMENTOS DO CLIENTE ---")
        lista = agendamentos_do_cliente(agenda, ler("Cliente: "))
    else:
        print("\n--- AGENDA DO DIA ---")
        profissional = ler("Profissional: ")
        dia = ler_data("Dia (DD/MM/AAAA): ")
        if dia is None:
            recusar_entrada()
            return agenda
        lista = agenda_do_dia(agenda, profissional, dia)

    if lista is None:
        print("\n>> RECUSADO - ENTIDADE_INEXISTENTE")
    elif lista == ():
        print("\nNenhum agendamento encontrado.")
    else:
        print("\n" + "\n".join(formatar_agendamento(a) for a in lista))
    return agenda


def tela_cancelar(agenda: Agenda) -> Agenda:
    print("\n--- CANCELAR AGENDAMENTO ---")
    resultado = cancelar(agenda, ler("Agendamento (AG-0000): "))
    print(formatar_resultado(resultado, "cancelado"))
    return seguir(agenda, resultado)


def tela_remarcar(agenda: Agenda) -> Agenda:
    print("\n--- REMARCAR AGENDAMENTO ---")
    identificador = ler("Agendamento (AG-0000): ")
    dia = ler_data("Novo dia (DD/MM/AAAA): ")
    inicio = ler_horario("Novo horario (HH:MM): ") if dia is not None else None
    if dia is None or inicio is None:
        recusar_entrada()
        return agenda

    resultado = remarcar(agenda, identificador, dia, inicio)
    print(formatar_resultado(resultado, "remarcado"))
    return seguir(agenda, resultado)


TELAS = {
    "1": tela_consultar,
    "2": tela_agendar,
    "3": lambda agenda: tela_listar(agenda, por_cliente=False),
    "4": lambda agenda: tela_listar(agenda, por_cliente=True),
    "5": tela_cancelar,
    "6": tela_remarcar,
}


def rodar(agenda: Agenda) -> None:
    """Laco do menu por recursao: cada rodada recebe a agenda da anterior.

    Nao existe variavel de estado sendo atualizada; a agenda e um
    parametro que vai sendo repassado.
    """
    print(MENU.format(agora=agenda.agora.strftime("%d/%m/%Y %H:%M")))
    opcao = ler("\nOpcao: ")
    if opcao == "0":
        print("\nEncerrado.")
        return
    if opcao not in TELAS:
        print("\nOpcao invalida.")
        return rodar(agenda)
    return rodar(TELAS[opcao](agenda))


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--testes":
        linhas = resultados()
        print(formatar_relatorio(linhas))
        sys.exit(sum(1 for _, _, ok in linhas if not ok))
    rodar(cenario.montar())


if __name__ == "__main__":
    main()
