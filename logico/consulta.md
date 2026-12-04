# [P4-ETAPA-07] Consultas

## 1. Quem faz corte?

?- executa(P, s1).

P = p1 ;
P = p2.

A gente deixa o profissional em aberto e o Prolog procura quem faz o serviço s1. O ; pede a próxima resposta, que vem pelo backtracking.

## 2. O que o p1 faz?

?- executa(p1, S).

S = s1 ;
S = s2.

Segue a mesma logica da primeira consulta, so que aqui ele pergunta por outro lado. Não foi preciso escrever outra regra.

## 3. Um atendimento que termina às 10:00 bate com um que começa às 10:00?

?- sobrepoe(570, 600, 600, 660).

false.

Aqui ele não daria conflito porque usamos uma regra que define que o horario tem que ser < do que o proximo horario e não <=, por isso ele não daria conflito aqui.

## 4. O p2 atende das 15:00 às 15:30 na terça?

?- cabe_na_jornada(p2, date(2026, 10, 6), 900, 930).

false.

O Prolog descobre que 06/10 é terça e procura uma janela do p2 nesse dia. Como não existe nada na janela para o p2 na terça, a consulta acaba dando uma falha.

## 5. O agendamento ag(1) está ativo?

?- ativo(ag(1)).

true.

Essa regra ela diz que o agendamento vai permanecer ativo se ele existir e se ele também não for cancelado! E pra cancelar deve seguir as regras de cancelamento.

## 6. Quais horários o p1 tem livres para corte na segunda?

?- horario_livre(p1, s1, date(2026, 10, 5), H).

H = 570 ;
H = 660 ;
H = 675 ;
entre outros, um exemplo dos primeiros 3 horarios.

Aqui nos temos 23 horarios pro p1 na segunda feira, as regras gera os profissionais dentro das janelas do dia a dia e testa cada um.

## 7. A mesma coisa, numa lista só

?- horarios_livres(p1, s1, date(2026, 10, 5), L).

L = [570, 660, 675, 690, 780, 795, 810, 825, 840, 855, 870, 885, 900, 915, 930, 945, 960, 975, 990, 1005, 1020, 1035, 1050].

Temos a função de findall que junta todas as respostas da consulta tudo em uma unica lista, e o SWI pode abreviar a lista.

## 8. Quem pode fazer um corte às 15:00 na segunda?

?- pode_atender(P, s1, date(2026, 10, 5), 900).

P = p1 ;
P = p2.

No prolog a gente tenta todos os profissionais que existem e devolve os que profissionais que passam em todas as regras.

## 9. Por que não dá para marcar coloração às 11:00 com o p1?

?- motivo(pedido(c1, p1, s2, date(2026, 10, 5), 660, nenhum), M).

M = fora_da_jornada.

No caso do T8 a gente usa o exemplo de disponibilidade. A coloração ela tem uma demora de 90 minutos o que daria 1 hora e meia e o profissional t1, a jornada da manha se encerra as 12:00, pelo trabalho ele passaria da jornada da manha, por isso não pode marcar.

## 10. Um pedido às 07:00 tem dois problemas. Qual o Prolog informa?

?- motivo(pedido(c1, p1, s1, date(2026, 10, 5), 420, nenhum), M).

M = horario_no_passado.

Esse horario ele ja passou do horario e também ele esta fora do inicio da jornada dos profissionais.