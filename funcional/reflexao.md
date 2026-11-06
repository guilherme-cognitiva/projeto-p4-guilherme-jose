# [P4-ETAPA-06] Implementação funcional

## Como o raciocínio mudou

No C e no Java, a gente pensava em qual estado modificar. Para agendar, a gente escrevia um agendamento novo no vetor ou adicionava na lista da agenda. A agenda ficava num lugar só e as operações mexiam nela.

Aqui a gente passou a pensar em qual transformação aplicar. Agendar recebe uma agenda e devolve outra agenda, com um agendamento a mais. A agenda que entrou não muda.

Com isso, a remarcação ficou mais simples, porque se ela for recusada não tem nada para desfazer. E o menu também não guarda a agenda numa variável: cada vez que volta para o menu, ele recebe a agenda nova como parâmetro.