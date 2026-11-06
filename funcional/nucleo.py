from dataclasses import dataclass, replace
from datetime import date, datetime, time, timedelta
from typing import Callable, Optional

#  PARAMETROS de PROBLEMA 

GRADE_EM_MINUTOS = 15
ANTECEDENCIA_MINIMA_EM_MINUTOS = 30
PRAZO_DE_CANCELAMENTO_EM_HORAS = 2
HORIZONTE_EM_DIAS = 60



# Dados Imutaveis

@dataclass(frozen=True)
class Horario:
    """Minutos desde a meia-noite. 09:30 vale 570."""
    minutos: int

    def mais(self, minutos: int) -> "Horario":
        return Horario(self.minutos + minutos)

    def na_grade(self, passo: int = GRADE_EM_MINUTOS) -> bool:
        return self.minutos % passo == 0

    def __str__(self) -> str:
        return f"{self.minutos // 60:02d}:{self.minutos % 60:02d}"


@dataclass(frozen=True)
class Intervalo:
    inicio: Horario
    fim: Horario

    def sobrepoe(self, outro: "Intervalo") -> bool:
        """Fim exclusivo: quem termina as 10:00 nao bate com quem comeca as 10:00."""
        return self.inicio.minutos < outro.fim.minutos and outro.inicio.minutos < self.fim.minutos

    def cabe_em(self, janela: "Intervalo") -> bool:
        return self.inicio.minutos >= janela.inicio.minutos and self.fim.minutos <= janela.fim.minutos

    def __str__(self) -> str:
        return f"{self.inicio}-{self.fim}"


@dataclass(frozen=True)
class Servico:
    codigo: str
    nome: str
    duracao_em_minutos: int

    def intervalo_iniciando_em(self, inicio: Horario) -> Intervalo:
        return Intervalo(inicio, inicio.mais(self.duracao_em_minutos))


@dataclass(frozen=True)
class Profissional:
    codigo: str
    nome: str
    servicos: frozenset[str]
    jornada: tuple[tuple[int, Intervalo], ...]  # (dia da semana, janela)

    def executa(self, servico: Servico) -> bool:
        return servico.codigo in self.servicos

    def janelas_de(self, dia: date) -> tuple[Intervalo, ...]:
        return tuple(janela for d, janela in self.jornada if d == dia.weekday())

    def atende_em(self, dia: date, intervalo: Intervalo) -> bool:
        return any(intervalo.cabe_em(janela) for janela in self.janelas_de(dia))


@dataclass(frozen=True)
class Cliente:
    codigo: str
    nome: str


#  Compromissos

@dataclass(frozen=True)
class Bloqueio:
    profissional: str
    data: date
    intervalo: Intervalo


@dataclass(frozen=True)
class Agendamento:
    identificador: str
    cliente: str
    profissional: str
    servico: Servico
    data: date
    inicio: Horario
    cancelado: bool = False

    @property
    def intervalo(self) -> Intervalo:
        return self.servico.intervalo_iniciando_em(self.inicio)

    def comeca_em(self) -> datetime:
        return datetime.combine(self.data, time(self.inicio.minutos // 60, self.inicio.minutos % 60))


# Um compromisso e um bloqueio OU um agendamento.
Compromisso = Bloqueio | Agendamento


def vigente(compromisso: Compromisso) -> bool:
    """Pattern matching sobre o tipo soma: bloqueio sempre vale, agendamento depende."""
    match compromisso:
        case Bloqueio():
            return True
        case Agendamento(cancelado=cancelado):
            return not cancelado


def ocupa_profissional(compromisso: Compromisso, codigo: str) -> bool:
    return compromisso.profissional == codigo


def ocupa_cliente(compromisso: Compromisso, codigo: str) -> bool:
    match compromisso:
        case Bloqueio():
            return False
        case Agendamento(cliente=cliente):
            return cliente == codigo


def colide(compromisso: Compromisso, dia: date, intervalo: Intervalo) -> bool:
    return (vigente(compromisso)
            and compromisso.data == dia
            and compromisso.intervalo.sobrepoe(intervalo))


# Motivos e resultados

MOTIVOS_EM_ORDEM_DE_PRECEDENCIA = (
    "ENTIDADE_INEXISTENTE",
    "HORARIO_FORA_DA_GRADE",
    "AGENDAMENTO_JA_CANCELADO",
    "SERVICO_NAO_OFERECIDO",
    "HORARIO_NO_PASSADO",
    "ANTECEDENCIA_MINIMA_NAO_ATENDIDA",
    "ALEM_DA_JANELA_DE_AGENDAMENTO",
    "FORA_DA_JORNADA",
    "CONFLITO_BLOQUEIO",
    "CONFLITO_PROFISSIONAL",
    "CONFLITO_CLIENTE",
    "CANCELAMENTO_FORA_DO_PRAZO",
)


@dataclass(frozen=True)
class Aceito:
    agenda: "Agenda"
    agendamento: Agendamento


@dataclass(frozen=True)
class Recusado:
    motivo: str


# O resultado de uma operacao e aceito OU recusado.
Resultado = Aceito | Recusado


# Agenda

@dataclass(frozen=True)
class Agenda:
    servicos: tuple[Servico, ...]
    profissionais: tuple[Profissional, ...]
    clientes: tuple[Cliente, ...]
    compromissos: tuple[Compromisso, ...]
    agora: datetime
    proximo_numero: int = 1

    def servico(self, codigo: str) -> Optional[Servico]:
        return proximo(s for s in self.servicos if s.codigo == codigo)

    def profissional(self, codigo: str) -> Optional[Profissional]:
        return proximo(p for p in self.profissionais if p.codigo == codigo)

    def cliente(self, codigo: str) -> Optional[Cliente]:
        return proximo(c for c in self.clientes if c.codigo == codigo)

    def agendamento(self, identificador: str) -> Optional[Agendamento]:
        return proximo(c for c in self.compromissos
                       if isinstance(c, Agendamento) and c.identificador == identificador)

    def agendamentos(self) -> tuple[Agendamento, ...]:
        return tuple(c for c in self.compromissos if isinstance(c, Agendamento))


def proximo(itens) -> Optional[object]:
    """Devolve o primeiro item ou None. Equivale ao Maybe da aula 19."""
    return next(iter(itens), None)


@dataclass(frozen=True)
class Pedido:
    """Tudo que as regras precisam saber, reunido num valor so."""
    agenda: Agenda
    profissional: Profissional
    servico: Servico
    data: date
    inicio: Horario
    cliente: Optional[Cliente] = None
    ignorado: Optional[str] = None

    @property
    def intervalo(self) -> Intervalo:
        return self.servico.intervalo_iniciando_em(self.inicio)

    def comeca_em(self) -> datetime:
        return datetime.combine(self.data, time(self.inicio.minutos // 60, self.inicio.minutos % 60))

    def outros_compromissos(self) -> tuple[Compromisso, ...]:
        return tuple(c for c in self.agenda.compromissos
                     if not (isinstance(c, Agendamento) and c.identificador == self.ignorado))


def horario_na_grade(pedido: Pedido) -> bool:
    return pedido.inicio.na_grade()


def servico_oferecido(pedido: Pedido) -> bool:
    return pedido.profissional.executa(pedido.servico)


def fora_do_passado(pedido: Pedido) -> bool:
    return pedido.comeca_em() >= pedido.agenda.agora


def tem_antecedencia(pedido: Pedido) -> bool:
    espera = pedido.comeca_em() - pedido.agenda.agora
    return espera >= timedelta(minutes=ANTECEDENCIA_MINIMA_EM_MINUTOS)


def dentro_do_horizonte(pedido: Pedido) -> bool:
    return (pedido.data - pedido.agenda.agora.date()).days <= HORIZONTE_EM_DIAS


def dentro_da_jornada(pedido: Pedido) -> bool:
    return pedido.profissional.atende_em(pedido.data, pedido.intervalo)


def sem_conflito(interessa: Callable[[Compromisso, Pedido], bool]) -> Callable[[Pedido], bool]:
    """Funcao de alta ordem: recebe um filtro e devolve a regra pronta.

    As tres regras de conflito nascem daqui, cada uma com o seu filtro.
    """
    def regra(pedido: Pedido) -> bool:
        return not any(colide(compromisso, pedido.data, pedido.intervalo)
                       for compromisso in pedido.outros_compromissos()
                       if interessa(compromisso, pedido))
    return regra


sem_bloqueio = sem_conflito(
    lambda c, p: isinstance(c, Bloqueio) and ocupa_profissional(c, p.profissional.codigo))

profissional_livre = sem_conflito(
    lambda c, p: isinstance(c, Agendamento) and ocupa_profissional(c, p.profissional.codigo))

cliente_livre = sem_conflito(
    lambda c, p: p.cliente is not None and ocupa_cliente(c, p.cliente.codigo))


REGRAS: tuple[tuple[Callable[[Pedido], bool], str], ...] = (
    (horario_na_grade, "HORARIO_FORA_DA_GRADE"),
    (servico_oferecido, "SERVICO_NAO_OFERECIDO"),
    (fora_do_passado, "HORARIO_NO_PASSADO"),
    (tem_antecedencia, "ANTECEDENCIA_MINIMA_NAO_ATENDIDA"),
    (dentro_do_horizonte, "ALEM_DA_JANELA_DE_AGENDAMENTO"),
    (dentro_da_jornada, "FORA_DA_JORNADA"),
    (sem_bloqueio, "CONFLITO_BLOQUEIO"),
    (profissional_livre, "CONFLITO_PROFISSIONAL"),
    (cliente_livre, "CONFLITO_CLIENTE"),
)


def primeiro_motivo(pedido: Pedido) -> Optional[str]:
    
    """Composição Funcional """
    return proximo(motivo for regra, motivo in REGRAS if not regra(pedido))


# Cada operacao recebe uma agenda e devolve um resultado com a agenda nova. que nunca e alterada

def montar_pedido(agenda: Agenda, codigo_profissional: str, codigo_servico: str,
                  dia: date, inicio: Horario, codigo_cliente: Optional[str] = None,
                  ignorado: Optional[str] = None) -> Optional[Pedido]:
    profissional = agenda.profissional(codigo_profissional)
    servico = agenda.servico(codigo_servico)
    cliente = agenda.cliente(codigo_cliente) if codigo_cliente is not None else None
    if profissional is None or servico is None:
        return None
    if codigo_cliente is not None and cliente is None:
        return None
    return Pedido(agenda, profissional, servico, dia, inicio, cliente, ignorado)


def agendar(agenda: Agenda, codigo_cliente: str, codigo_profissional: str, codigo_servico: str, dia: date, inicio: Horario) -> Resultado:

    # Composição funcional: montar_pedido -> primeiro_motivo -> agenda nova.

    pedido = montar_pedido(agenda, codigo_profissional, codigo_servico, dia, inicio, codigo_cliente)
    if pedido is None:
        return Recusado("ENTIDADE_INEXISTENTE")

    motivo = primeiro_motivo(pedido)
    if motivo is not None:
        return Recusado(motivo)

    novo = Agendamento(f"AG-{agenda.proximo_numero:04d}", codigo_cliente,
                       codigo_profissional, pedido.servico, dia, inicio)
    return Aceito(replace(agenda,
                          compromissos=agenda.compromissos + (novo,),
                          proximo_numero=agenda.proximo_numero + 1), novo)


def cancelar(agenda: Agenda, identificador: str) -> Resultado:
    alvo = agenda.agendamento(identificador)
    if alvo is None:
        return Recusado("ENTIDADE_INEXISTENTE")
    if alvo.cancelado:
        return Recusado("AGENDAMENTO_JA_CANCELADO")
    if alvo.comeca_em() - agenda.agora < timedelta(hours=PRAZO_DE_CANCELAMENTO_EM_HORAS):
        return Recusado("CANCELAMENTO_FORA_DO_PRAZO")

    cancelado = replace(alvo, cancelado=True)
    return Aceito(replace(agenda, compromissos=trocar(agenda.compromissos, alvo, cancelado)), cancelado)


def remarcar(agenda: Agenda, identificador: str, dia: date, inicio: Horario) -> Resultado:
    alvo = agenda.agendamento(identificador)
    if alvo is None:
        return Recusado("ENTIDADE_INEXISTENTE")
    if alvo.cancelado:
        return Recusado("AGENDAMENTO_JA_CANCELADO")

    pedido = montar_pedido(agenda, alvo.profissional, alvo.servico.codigo,
                           dia, inicio, alvo.cliente, ignorado=identificador)
    if pedido is None:
        return Recusado("ENTIDADE_INEXISTENTE")

    motivo = primeiro_motivo(pedido)
    if motivo is not None:
        return Recusado(motivo)

    remarcado = replace(alvo, data=dia, inicio=inicio)
    return Aceito(replace(agenda, compromissos=trocar(agenda.compromissos, alvo, remarcado)), remarcado)


def trocar(compromissos: tuple[Compromisso, ...], antigo: Compromisso,
           novo: Compromisso) -> tuple[Compromisso, ...]:
    """Devolve uma tupla nova com um item substituido. Nada e alterado no lugar."""
    return tuple(novo if c is antigo else c for c in compromissos)


# CONSULTAS

def candidatos(janela: Intervalo, duracao: int) -> tuple[Horario, ...]:
    """Gera os inicios possiveis dentro de uma janela, de 15 em 15 minutos."""
    return tuple(Horario(minuto)
                 for minuto in range(janela.inicio.minutos, janela.fim.minutos + 1, GRADE_EM_MINUTOS)
                 if minuto + duracao <= janela.fim.minutos)


def horarios_livres(agenda: Agenda, codigo_profissional: str,
                    codigo_servico: str, dia: date) -> Optional[tuple[Horario, ...]]:
    """None significa profissional ou servico inexistente.
    Tupla vazia significa que existem, mas nao sobrou horario.
    """
    profissional = agenda.profissional(codigo_profissional)
    servico = agenda.servico(codigo_servico)
    if profissional is None or servico is None:
        return None

    return tuple(
        inicio
        for janela in profissional.janelas_de(dia)
        for inicio in candidatos(janela, servico.duracao_em_minutos)
        if primeiro_motivo(Pedido(agenda, profissional, servico, dia, inicio)) is None
    )


def agenda_do_dia(agenda: Agenda, codigo_profissional: str,
                  dia: date) -> Optional[tuple[Agendamento, ...]]:
    if agenda.profissional(codigo_profissional) is None:
        return None
    return tuple(sorted(
        (a for a in agenda.agendamentos()
         if not a.cancelado and a.profissional == codigo_profissional and a.data == dia),
        key=lambda a: a.inicio.minutos))


def agendamentos_do_cliente(agenda: Agenda,
                            codigo_cliente: str) -> Optional[tuple[Agendamento, ...]]:
    if agenda.cliente(codigo_cliente) is None:
        return None
    return tuple(sorted(
        (a for a in agenda.agendamentos() if not a.cancelado and a.cliente == codigo_cliente),
        key=lambda a: (a.data, a.inicio.minutos)))
