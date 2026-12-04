# Correção de Fotos Antigas: guia para o agente que continuar o trabalho

Refazemos as fotos dos anúncios antigos das linhas **Elisa** e **Marisa** (D'Rossi), anúncio por anúncio, com aprovação do usuário em cada etapa. Responder **sempre em português**.

## 1. Antes de começar (obrigatório)

1. Ler este arquivo inteiro.
2. Ler a memória do projeto, fora do repositório: `C:\Users\USER\.claude\projects\C--Users-USER-Downloads-d-Rossi---Studio-files\memory\`
   - `MEMORY.md` é o índice.
   - `marisa-suede-inicio.md` é o diário da Marisa (receitas, erros, créditos, o que está pendente). **Ler o final primeiro.**
   - Os arquivos `feedback-*`, `padrao-*`, `corino-vs-corano.md`, `app-correcao-final-auto-usar-como.md` são regras.
3. Continuar anotando no mesmo diário a cada etapa (acrescentar no fim, com a data).
4. Conferir o estado real no app (`GET /api/produtos`, `GET /api/produto/:id`) antes de confiar em anotação. Outro chat pode estar mexendo no mesmo anúncio.

## 2. Regras que não podem ser quebradas

- **Nunca gastar crédito Magnific sem confirmação.** Dizer o que será gerado e quantos créditos, e esperar o "pode". Uma confirmação vale para aquela geração.
- Se o classificador do modo automático bloquear um comando, **não contornar**: parar, explicar e pedir autorização explícita com o valor.
- **Pastas `W:`**: só adicionar arquivo novo (`_v2`, `_v3`...). Nunca apagar, sobrescrever ou renomear.
- **FTP**: só listar, criar pasta e enviar arquivo novo.
- Limpar apenas caminhos exatos que você mesmo criou; nunca curinga em pasta de dados.
- Antes de reiniciar o servidor 3700, conferir pedidos em andamento (reiniciar mata os pedidos).
- Download de arquivo da internet: pedir antes.
- Nada vai para a produção final sem aprovação.
- Chaves ficam só no `.env` (`../gerador-imagens-ia/.env`); nunca no repositório nem no chat.

## 3. Como trabalhar com o usuário

- O usuário escolhe o anúncio com **"ref. N"**.
- "pode", "aprovo", "sim" aprovam (inclusive com erro de digitação: "aprov", "aprob", "aproc"). A aprovação vale só para o passo apresentado.
- Mensagens curtas, uma etapa por vez, dizendo o próximo passo e o custo.
- **Sempre comparar com o que já temos e com o banco de cores** antes de pedir aprovação (folha com banco, aprovados e site atual).
- Só mandar imagem da versão **atual**; nunca zoom de versão anterior ao retoque.
- Preferir processamento **local e grátis** a crédito.
- **Croqui**: não perguntar por anúncio; será um lote no fim de todos.

## 4. Fluxo de um anúncio

1. Olhar o anúncio: peça, base, tecido, cores, descrição, fotos do site; procurar o que dá para reaproveitar. Conferir cor em linha (`tecidos-em-linha-drossi.md`).
2. Identificação (Tipo / Modelo / Base / Tecido).
3. **Foto mestre**: frente 45°, depois costas 45° (cor-base, normalmente Bege). Aprovar.
4. Demais cores (grátis sempre que possível). Aprovar. Pôr na final.
5. Detalhes (arte por cor). Aprovar.
6. Ambiente (sala padrão 2K). Aprovar.
7. Kit, quando o anúncio for conjunto (produzir nas peças avulsas e reaproveitar).
8. Final conferida e etapas aprovadas: `fotos, ident, fundo, cores, detalhes, ambiente, final` (não o croqui). Informar total de fotos e créditos.

## 5. Padrão de qualidade

- **Fundo das fotos de estúdio é sempre branco** (infinito, 100% branco), mantendo sombra e reflexo suaves no chão, sem cara de recorte. Já pedir assim na geração por IA.
- Melhorar a mestre antes de espalhar cores; nunca remendar cor por cor.
- Sem aparência artificial: transição de luz suave, borda lisa e antisserrilhada, sem sobras de cor ou filetes (conferir de longe e com zoom).
- Para mudar **só a base**: partir da foto aprovada com o tecido certo, trocar a base por IA e repor o estofado original localmente. Não trocar o tecido por IA para isso.
- Foto gerada por IA precisa de **máscara própria** (`/mascara/gerar` com `refazer:true`).
- Cores escuras recoloridas de raiz clara saem foscas (PU): usar raiz escura (ex.: Whisky por IA).
- Marisa não tem capitonê: estofado liso, só as costuras.
- Ambiente de poltrona: produto como 1ª referência e a sala só como cenário.
- Base giratória MM30 tem mecanismo preto no centro; descer o estofado com discrição, nunca esticar.
- Texto de detalhe: curto, sem frase de peso; na base metálica industrial só "Base Industrial". Espuma conforme a descrição do anúncio (avisar se divergir).
- Nozes = Whisky. Corino (fosco) é diferente de Corano (PU com brilho).

## 6. Técnica

**App**: `node server.js`, `http://localhost:3700` (`iniciar.cmd`, ou `.claude/launch.json` na raiz com o nome `correcao-fotos-antigas`).

| Onde | O que é |
|---|---|
| `server.js`, `public/index.html`, `reuso.js` | app e reaproveitamento |
| `data/` (fora do git) | `estado.json`, máscaras, prompts dos flows |
| `receitas/` | scripts e prompts de cada anúncio (copiar o mais parecido e adaptar caminhos) |
| `W:\2026\Dmov\Correções de Fotos\<Linha>\<ref> - <nome>\` | fotos originais do site (uma pasta por cor), `_novas` e `_final` |
| `Downloads\d Rossi · Studio_files\recolor-estofado\` | recolor, `.venv` e `banco\banco_cores.json` |

**API** (principal): `GET /api/produtos`, `GET /api/produto/:id`, `POST /api/produto/:id/estado` (`escolhas, coresOrigem, final, etapas, ident, detalhes`), e as rotas do produto `/mascara/gerar|salvar|aprovar`, `/recolor`, `/tecido-outro` (+`/aprovar`), `/base-outra-cor`, `/flow-aberto` (as geradas pelo app custam 50). Conferir o caminho exato em `server.js`.

**Flow direto**: Magnific `8fwxIrUjeZ` (entradas `imagem_4` e `prompt_3`, 65 créditos, 2K). Modelo de script: `receitas/ambiente_sala46929_111439/gerar.mjs`; gravar o `run_*.json` para não repetir pedido.

**Final**: item `{rel, tipo, cor}`. Ao substituir foto, atualizar `escolhas` e `final.removidos`, senão a antiga volta. No navegador, `escolhidasFora(false)` tem que vir vazio. Modelo: `receitas/ambiente_sala46929_111439/final.mjs`.

**Ambiente**: gerar a mestre, máscara, compor as outras cores localmente. Referências aprovadas: `receitas/ambiente_padrao_46929`, `_47375`, `_112056`.

**Detalhes**: artes geradas na própria página (`salvarDetPk`, `detalheCor`); carregar a fonte Poppins antes e rodar a primeira cor duas vezes.

**Windows**: caminhos `W:` têm acentos (localizar por prefixo da ref); Python com `PYTHONIOENCODING=utf-8`.

## 7. Situação em 2026-12-03

**Pasta**: as fotos saíram de `W:\2026\Correção Fotos Antigas\_site` para `W:\2026\Dmov\Correções de Fotos` (sem o nível `_site`) em 2026-12-03. Cópia dos arquivos de configuração anteriores: `data\historico\backup_migracao_20261203`.

Marisa concluídos (falta só croqui): 37010, 36974, 45165, 47375, 46929, 46950, 50354, 50376, 50504, 50741, 50990, 90003, 90049, 96222, 96265, 112056, 111439, 92034, 92020, 60464, 60504, 60477, 60533.

**Base X, Suede** (7 cores cada):

| Anúncio | Peça | Base | Fotos na final |
|---|---|---|---|
| 60464 | poltrona | dourada | 28 |
| 60504 | kit 2 | dourada | 35 |
| 60477 | poltrona | preta | 28 |
| 60533 | kit 2 | preta | 35 |

Em aberto nesses quatro:
- **Croqui**: a descrição da 60477 diz 65 cm do chão ao braço e a da 60464 diz 61 cm. Esperando o usuário confirmar a medida; não fazer antes disso.
- **Rose e Verde**: existem no site da 60477 e da 60533 e não foram produzidas.

Pendentes: demais anúncios Marisa (Sintético PU: usar 92034/92020 como origem; Bouclê: 112056/111439) e alguns Elisa. 50482: deixado para depois. Corino: pausado, só retomar se pedido. Em aberto, sem pedido: divergência de espuma D-23 x D-26 em 46929/46950/90049.

A lista atual sempre vem de `GET /api/produtos`.
