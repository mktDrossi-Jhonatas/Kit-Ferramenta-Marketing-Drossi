# Melhorias do flow de ambiente (p8MVehwnQz) — ideias anotadas em 2026-11-16

Contexto: o flow recebe `foto` + `meta_prompt`; o agente (Haiku 4.5) escreve o prompt e o Nano Banana 2.1 gera em 2K (138 créditos).
Nos testes do 103043 (kit 2, Bouclê Bege) o agente respeitou bem quantidade de peças, composição e posição, mas **ignorou de forma repetida** (v3 e v4)
as regras de "nada sobre o estofado" (saíram manta e almofada sobre as poltronas) e a cor de parede pedida (saiu creme claro mesmo com "taupe" fixado).
Por isso o padrão voltou para a v2 (receitas/ambiente_meta-prompt_v2.txt).

## 1. Campo `regras_finais` (texto) no flow  — prioridade
Segundo campo de texto, com as frases de proibição/fixação, que vai DIRETO para o prompt do gerador, sem passar pelo agente.
O app já sabe preencher (peças, tom do tecido, parede escolhida). Exemplos do que iria ali:
- "Bare, uncovered upholstery on every piece: no throw blanket, no cushions, no clothes on or in front of the chairs."
- "Smooth plain <cor da parede> wall, no paneling, no moldings, not <cor do tecido>."
- "No object repeats the gold metal of the chair legs; no gold floor lamp."
O que fazer no flow: adicionar a entrada de texto (api_key sugerida `regras_finais`) e ligá-la ao nó gerador, concatenada ao prompt do agente.
No app: ler o campo da v4 (receitas/ambiente_meta-prompt_v4.txt tem as regras) e enviar junto, com confirmação de créditos como sempre.

## 2. Saída de texto com o prompt do agente
Expor, como saída do flow, o texto que o agente escreveu. O app guardaria esse prompt em cada geração (`run.promptAgente`), e dá para comparar por que uma versão sai mais bonita (a v3 foi achada mais bonita sem sabermos o motivo).

## 3. Biblioteca de cenas (linha `CENA:`)
Cenas aprovadas com etiquetas (cômodo, tom da parede, luz, tecidos), filtradas pelo tom do tecido; o app escolhe e preenche. Só depois de decidir o item 1.

## 4. Alternativa barata se o item 1 não resolver
Uma segunda edição curta (flow aberto, 50 créditos) para remover manta/almofada do resultado. Altera um pouco a cena.

## Observações dos testes (para lembrar)
- Posição preferida: peças em ângulo de conversa, uma de frente para a outra (v2/v4). Poltrona espelhada não é problema.
- Não gostou: manta/roupa/objeto sobre ou na frente da poltrona; luminária dourada (repete o metal da base); parede com molduras em relevo (quer parede lisa).
- Achou a v3 mais bonita em qualidade (sem saber o porquê).
