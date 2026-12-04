# Projeto P4 — Um Problema, Quatro Paradigmas

**Disciplina:** Paradigmas de Programação — PUC-GO

**Aluno:** Guilherme José Miranda Santos

Este repositório reúne as soluções de um mesmo problema — **agendamento de
atendimentos com múltiplos profissionais** — implementadas nos paradigmas
imperativo, orientado a objetos, funcional e lógico.

O objetivo não é traduzir um programa de uma linguagem para outra, e sim
reformular a solução segundo o modelo de programação de cada paradigma.

---

## O problema em uma frase

Dado um cadastro de serviços, profissionais e suas jornadas de trabalho, além
dos agendamentos e bloqueios existentes, determinar quais horários são válidos
para um novo atendimento e validar as operações de agendar, cancelar e remarcar
— sempre com justificativa da decisão.

Descrição completa: [`docs/problema.md`](docs/problema.md)

Especificação formal: [`docs/especificacao.md`](docs/especificacao.md)

---

## Etapas

- `[P4-ETAPA-01]` — Proposta do problema
- `[P4-ETAPA-02]` — Contrato semântico e testes ([`testes/casos.md`](testes/casos.md))
- `[P4-ETAPA-03]` — Implementação imperativa ([`imperativo/`](imperativo/))
- `[P4-ETAPA-04]` — Implementação orientada a objetos ([`poo/`](poo/))
- `[P4-ETAPA-05]` — Comparação entre imperativo e POO ([`docs/comparacao-final.md`](docs/comparacao-final.md))
- `[P4-ETAPA-06]` — Implementação funcional ([`funcional/`](funcional/))
- `[P4-ETAPA-07]` — Implementação lógica ([`logico/`](logico/))

---

## Estrutura do repositório

```
├── README.md
├── docs/
│   ├── problema.md
│   ├── especificacao.md
│   ├── decisoes.md
│   └── comparacao-final.md
├── testes/
│   └── casos.md
├── imperativo/
├── poo/
├── funcional/
├── logico/
└── integrado/
```

---

## Como executar

### Imperativo (C)

Dentro da pasta `imperativo/`:

```
gcc -Wall -Wextra -std=c99 -pedantic agenda.c imperativo.c -o agenda   compila
./agenda            abre o menu em modo texto
./agenda --testes   roda os 15 casos de teste da Etapa 02
```

Arquivos: `agenda.h` (structs, constantes e assinaturas), `agenda.c` (datas e
horas, cadastro, regras e operações) e `imperativo.c` (telas e casos de teste).
As decisões de implementação estão em
[`imperativo/decisoes.md`](imperativo/decisoes.md).

### Orientado a objetos (Java)

Dentro da pasta `poo/`:

```
javac -d bin src/agenda/*.java          compila
java -cp bin agenda.Aplicacao           abre o menu em modo texto
java -cp bin agenda.Aplicacao --testes  roda os 15 casos da Etapa 02
```

São 8 arquivos, com as classes agrupadas por conceito. A reflexão sobre a
mudança de modelagem está em [`poo/reflexão.md`](poo/reflexão.md).

### Funcional (Python)

Dentro da pasta `funcional/`:

```
python3 app.py              abre o menu em modo texto
python3 app.py --testes     roda os 15 casos da Etapa 02
```

Arquivos: `nucleo.py` (núcleo puro: tipos, regras e operações), `cenario.py`
(situação inicial) e `app.py` (os 15 casos e a única parte impura). A reflexão
está em [`funcional/reflexao.md`](funcional/reflexao.md).

### Lógico (Prolog)

Dentro da pasta `logico/`:

```
swipl agenda.pl          carrega a base de conhecimento
?- rodar_testes.         pra rodar os cados de teste
```

Arquivos: `agenda.pl` (fatos, regras, consultas e os 15 casos) e
`consultas.md` (as consultas com resultado esperado e explicação).

---

## Paradigmas e linguagens

- **Imperativo** — C
- **Orientado a objetos** — Java
- **Funcional** — Python
- **Lógico** — Prolog (SWI-Prolog)

**Mudança de linguagem no funcional:** na Etapa 01, a linguagem prevista para o
paradigma funcional era Elixir. Na Etapa 06, ela foi trocada por Python, por
ser mais fácil de entender e, com isso, facilitar a implementação.