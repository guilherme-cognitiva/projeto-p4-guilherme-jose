from datetime import date, datetime

from nucleo import (Agenda, Agendamento, Bloqueio, Cliente, Horario, Intervalo,
                    Profissional, Servico)

HOJE = date(2026, 10, 5)          # segunda-feira
AGORA = datetime(2026, 10, 5, 8, 0)

SEGUNDA, TERCA, QUARTA, QUINTA, SEXTA = 0, 1, 2, 3, 4


def horario(hora: int, minuto: int = 0) -> Horario:
    return Horario(hora * 60 + minuto)


def janela(hora_inicial: int, hora_final: int) -> Intervalo:
    return Intervalo(horario(hora_inicial), horario(hora_final))


CORTE = Servico("S1", "Corte", 30)
COLORACAO = Servico("S2", "Coloracao", 90)
BARBA = Servico("S3", "Barba", 15)

MANHA = janela(9, 12)
TARDE = janela(13, 18)
TARDE_CURTA = janela(14, 18)

P1 = Profissional(
    codigo="P1",
    nome="Profissional 1",
    servicos=frozenset({"S1", "S2"}),
    jornada=tuple((dia, periodo)
                  for dia in (SEGUNDA, TERCA, QUARTA, QUINTA, SEXTA)
                  for periodo in (MANHA, TARDE)),
)

P2 = Profissional(
    codigo="P2",
    nome="Profissional 2",
    servicos=frozenset({"S1", "S3"}),
    jornada=tuple((dia, TARDE_CURTA) for dia in (SEGUNDA, QUARTA, SEXTA)),
)


def montar() -> Agenda:
    return Agenda(
        servicos=(CORTE, COLORACAO, BARBA),
        profissionais=(P1, P2),
        clientes=(Cliente("C1", "Cliente 1"), Cliente("C2", "Cliente 2")),
        compromissos=(
            Bloqueio("P1", HOJE, janela(10, 11)),
            Agendamento("AG-0001", "C2", "P1", CORTE, HOJE, horario(9)),
        ),
        agora=AGORA,
        proximo_numero=2,
    )
