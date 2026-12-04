:- dynamic agendamento/6, cancelado/1, proximo_id/1.

servico(s1, corte, 30).
servico(s2, coloracao, 90).
servico(s3, barba, 15).

profissional(p1).
profissional(p2).

cliente(c1).
cliente(c2).

executa(p1, s1).
executa(p1, s2).
executa(p2, s1).
executa(p2, s3).

dia_util(1).
dia_util(2).
dia_util(3).
dia_util(4).
dia_util(5).

janela(p1, Dia, 540, 720)  :- dia_util(Dia).
janela(p1, Dia, 780, 1080) :- dia_util(Dia).
janela(p2, 1, 840, 1080).
janela(p2, 3, 840, 1080).
janela(p2, 5, 840, 1080).

bloqueio(p1, date(2026, 10, 5), 600, 660).

agora(date(2026, 10, 5), 480).

agendamento(ag(1), c2, p1, s1, date(2026, 10, 5), 540).

proximo_id(2).

fim(Servico, Inicio, Fim) :-
    servico(Servico, _, Duracao),
    Fim is Inicio + Duracao.

sobrepoe(Inicio1, Fim1, Inicio2, Fim2) :-
    Inicio1 < Fim2,
    Inicio2 < Fim1.

bissexto(Ano) :- Ano mod 400 =:= 0.
bissexto(Ano) :- Ano mod 4 =:= 0, Ano mod 100 =\= 0.

dias_no_mes(2, Ano, 29) :- bissexto(Ano).
dias_no_mes(2, Ano, 28) :- \+ bissexto(Ano).
dias_no_mes(Mes, _, 30) :- member(Mes, [4, 6, 9, 11]).
dias_no_mes(Mes, _, 31) :- member(Mes, [1, 3, 5, 7, 8, 10, 12]).

data_valida(date(Ano, Mes, Dia)) :-
    integer(Ano), integer(Mes), integer(Dia),
    dias_no_mes(Mes, Ano, Maximo),
    between(1, Maximo, Dia).

hora_valida(Minutos) :-
    integer(Minutos),
    between(0, 1439, Minutos),
    Minutos mod 15 =:= 0.

dias_entre(date(A1, M1, D1), date(A2, M2, D2), Dias) :-
    date_time_stamp(date(A1, M1, D1, 0, 0, 0, 0, -, -), Segundos1),
    date_time_stamp(date(A2, M2, D2, 0, 0, 0, 0, -, -), Segundos2),
    Dias is round((Segundos2 - Segundos1) / 86400).

minutos_ate(Data, Inicio, Falta) :-
    agora(Hoje, MinutoAtual),
    dias_entre(Hoje, Data, Dias),
    Falta is Dias * 1440 + Inicio - MinutoAtual.

cabe_na_jornada(Prof, Data, Inicio, Fim) :-
    day_of_the_week(Data, Dia),
    janela(Prof, Dia, InicioJanela, FimJanela),
    Inicio >= InicioJanela,
    Fim =< FimJanela.

ativo(Id) :-
    agendamento(Id, _, _, _, _, _),
    \+ cancelado(Id).

ocupacao(Id, Cliente, Prof, Data, Inicio, Fim) :-
    agendamento(Id, Cliente, Prof, Servico, Data, Inicio),
    ativo(Id),
    fim(Servico, Inicio, Fim).

choca_com_bloqueio(Prof, Data, Inicio, Fim) :-
    bloqueio(Prof, Data, InicioB, FimB),
    sobrepoe(Inicio, Fim, InicioB, FimB).

choca_com_profissional(Prof, Data, Inicio, Fim, Ignorar) :-
    ocupacao(Id, _, Prof, Data, InicioA, FimA),
    Id \== Ignorar,
    sobrepoe(Inicio, Fim, InicioA, FimA).

choca_com_cliente(Cliente, Data, Inicio, Fim, Ignorar) :-
    ocupacao(Id, Cliente, _, Data, InicioA, FimA),
    Id \== Ignorar,
    sobrepoe(Inicio, Fim, InicioA, FimA).

cliente_valido(nenhum).
cliente_valido(Cliente) :- cliente(Cliente).

motivo(pedido(C, P, S, _, _, _), Motivo) :-
    ( \+ cliente_valido(C) ; \+ profissional(P) ; \+ servico(S, _, _) ), !,
    Motivo = entidade_inexistente.
motivo(pedido(_, _, _, D, I, _), Motivo) :-
    ( \+ data_valida(D) ; \+ hora_valida(I) ), !,
    Motivo = horario_fora_da_grade.
motivo(pedido(_, P, S, _, _, _), Motivo) :-
    \+ executa(P, S), !,
    Motivo = servico_nao_oferecido.
motivo(pedido(_, _, _, D, I, _), Motivo) :-
    minutos_ate(D, I, Falta), Falta < 0, !,
    Motivo = horario_no_passado.
motivo(pedido(_, _, _, D, I, _), Motivo) :-
    minutos_ate(D, I, Falta), Falta < 30, !,
    Motivo = antecedencia_minima_nao_atendida.
motivo(pedido(_, _, _, D, _, _), Motivo) :-
    agora(Hoje, _), dias_entre(Hoje, D, Dias), Dias > 60, !,
    Motivo = alem_da_janela_de_agendamento.
motivo(pedido(_, P, S, D, I, _), Motivo) :-
    fim(S, I, F), \+ cabe_na_jornada(P, D, I, F), !,
    Motivo = fora_da_jornada.
motivo(pedido(_, P, S, D, I, _), Motivo) :-
    fim(S, I, F), choca_com_bloqueio(P, D, I, F), !,
    Motivo = conflito_bloqueio.
motivo(pedido(_, P, S, D, I, Ignorar), Motivo) :-
    fim(S, I, F), choca_com_profissional(P, D, I, F, Ignorar), !,
    Motivo = conflito_profissional.
motivo(pedido(C, _, S, D, I, Ignorar), Motivo) :-
    C \== nenhum, fim(S, I, F), choca_com_cliente(C, D, I, F, Ignorar), !,
    Motivo = conflito_cliente.

aceito(Pedido) :-
    \+ motivo(Pedido, _).

horario_livre(Prof, Servico, Data, Inicio) :-
    day_of_the_week(Data, Dia),
    janela(Prof, Dia, InicioJanela, FimJanela),
    between(InicioJanela, FimJanela, Inicio),
    Inicio mod 15 =:= 0,
    aceito(pedido(nenhum, Prof, Servico, Data, Inicio, nenhum)).

horarios_livres(Prof, Servico, Data, Lista) :-
    findall(Inicio, horario_livre(Prof, Servico, Data, Inicio), Lista).

pode_atender(Prof, Servico, Data, Inicio) :-
    profissional(Prof),
    aceito(pedido(nenhum, Prof, Servico, Data, Inicio, nenhum)).

agenda_do_dia(Prof, Data, Lista) :-
    profissional(Prof),
    findall(item(Inicio, Fim, Id, Cliente, Servico),
            ( agendamento(Id, Cliente, Prof, Servico, Data, Inicio),
              ativo(Id),
              fim(Servico, Inicio, Fim) ),
            Itens),
    msort(Itens, Lista).

agendamentos_do_cliente(Cliente, Lista) :-
    cliente(Cliente),
    findall(item(Data, Inicio, Id, Prof, Servico),
            ( agendamento(Id, Cliente, Prof, Servico, Data, Inicio),
              ativo(Id) ),
            Itens),
    msort(Itens, Lista).

agendar(Cliente, Prof, Servico, Data, Inicio, Resultado) :-
    (   motivo(pedido(Cliente, Prof, Servico, Data, Inicio, nenhum), Motivo)
    ->  Resultado = recusado(Motivo)
    ;   retract(proximo_id(N)),
        Proximo is N + 1,
        assertz(proximo_id(Proximo)),
        assertz(agendamento(ag(N), Cliente, Prof, Servico, Data, Inicio)),
        Resultado = aceito(ag(N))
    ).

cancelar(Id, Resultado) :-
    \+ agendamento(Id, _, _, _, _, _), !,
    Resultado = recusado(entidade_inexistente).
cancelar(Id, Resultado) :-
    cancelado(Id), !,
    Resultado = recusado(agendamento_ja_cancelado).
cancelar(Id, Resultado) :-
    agendamento(Id, _, _, _, Data, Inicio),
    minutos_ate(Data, Inicio, Falta), Falta < 120, !,
    Resultado = recusado(cancelamento_fora_do_prazo).
cancelar(Id, aceito(Id)) :-
    assertz(cancelado(Id)).

remarcar(Id, _, _, Resultado) :-
    \+ agendamento(Id, _, _, _, _, _), !,
    Resultado = recusado(entidade_inexistente).
remarcar(Id, _, _, Resultado) :-
    cancelado(Id), !,
    Resultado = recusado(agendamento_ja_cancelado).
remarcar(Id, Data, Inicio, Resultado) :-
    agendamento(Id, Cliente, Prof, Servico, _, _),
    motivo(pedido(Cliente, Prof, Servico, Data, Inicio, Id), Motivo), !,
    Resultado = recusado(Motivo).
remarcar(Id, Data, Inicio, aceito(Id)) :-
    retract(agendamento(Id, Cliente, Prof, Servico, _, _)),
    assertz(agendamento(Id, Cliente, Prof, Servico, Data, Inicio)).

reiniciar :-
    retractall(agendamento(_, _, _, _, _, _)),
    retractall(cancelado(_)),
    retractall(proximo_id(_)),
    assertz(agendamento(ag(1), c2, p1, s1, date(2026, 10, 5), 540)),
    assertz(proximo_id(2)).

hoje(Data) :- agora(Data, _).

caso('T01', 'Consultar horarios livres',
     ( hoje(D), horarios_livres(p1, s1, D,
         [570, 660, 675, 690, 780, 795, 810, 825, 840, 855, 870, 885,
          900, 915, 930, 945, 960, 975, 990, 1005, 1020, 1035, 1050]) )).
caso('T02', 'Agendar em horario livre',
     ( hoje(D), agendar(c1, p1, s1, D, 840, aceito(ag(2))) )).
caso('T03', 'Agendar servico longo',
     ( hoje(D), agendar(c1, p1, s2, D, 780, aceito(_)),
       horarios_livres(p1, s1, D, L),
       \+ ( member(H, L), H >= 780, H < 870 ) )).
caso('T04', 'Cancelar agendamento',
     ( hoje(D), agendar(c1, p1, s1, D, 840, aceito(Id)), cancelar(Id, aceito(Id)) )).
caso('T05', 'Remarcar agendamento',
     ( hoje(D), remarcar(ag(1), D, 900, aceito(ag(1))),
       agendamento(ag(1), _, _, _, D, 900) )).
caso('T06', 'Consultar a agenda do dia',
     ( hoje(D), agenda_do_dia(p1, D, [item(540, 570, ag(1), c2, s1)]) )).
caso('T07', 'Profissional nao executa o servico',
     ( hoje(D), agendar(c1, p2, s2, D, 900, recusado(servico_nao_oferecido)) )).
caso('T08', 'Servico nao cabe na jornada',
     ( hoje(D), agendar(c1, p1, s2, D, 660, recusado(fora_da_jornada)) )).
caso('T09', 'Horario bloqueado',
     ( hoje(D), agendar(c1, p1, s1, D, 630, recusado(conflito_bloqueio)) )).
caso('T10', 'Cliente com dois atendimentos',
     ( hoje(D), agendar(c1, p1, s1, D, 900, aceito(_)),
       agendar(c1, p2, s3, D, 915, recusado(conflito_cliente)) )).
caso('T11', 'Agendar quando o bloqueio termina',
     ( hoje(D), agendar(c1, p1, s1, D, 660, aceito(_)) )).
caso('T12', 'Atendimento termina no fim da jornada',
     ( hoje(D), agendar(c1, p1, s1, D, 690, aceito(_)) )).
caso('T13', 'Consulta em dia sem expediente',
     ( horarios_livres(p2, s1, date(2026, 10, 6), []) )).
caso('T14', 'Horario fora da grade',
     ( hoje(D), agendar(c2, p1, s1, D, 560, recusado(horario_fora_da_grade)) )).
caso('T15', 'Cliente inexistente',
     ( hoje(D), agendar(c9, p1, s1, D, 840, recusado(entidade_inexistente)) )).

rodar_testes :-
    findall(Id-Descricao-Situacao,
            ( caso(Id, Descricao, Consulta),
              reiniciar,
              ( call(Consulta) -> Situacao = 'PASSOU' ; Situacao = 'FALHOU' ) ),
            Resultados),
    forall(member(Id-Descricao-Situacao, Resultados),
           format("[~w] ~w~t~45|~w~n", [Id, Descricao, Situacao])),
    aggregate_all(count, member(_-_-'PASSOU', Resultados), Passaram),
    length(Resultados, Total),
    format("~nRESULTADO: ~w de ~w casos passaram.~n", [Passaram, Total]),
    reiniciar.