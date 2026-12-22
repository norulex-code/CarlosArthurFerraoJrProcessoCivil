# Modelos de peça

Sumário: Regras comuns · A Petição inicial · B Petição intermediária · C Apelação · D Contrarrazões à apelação · E REsp e RE · F Contrarrazões a REsp e RE · G Agravo interno · H Embargos de declaração · I Memoriais · Outras peças

## Regras comuns

Os modelos dão a estrutura, não o texto. Ajuste os títulos ao caso e elimine seção sem conteúdo.

- Vocativos: `instancias.md`.
- Títulos em caixa alta, sem numeração. Parágrafos sem numeração.
- Remissões aos autos por ID (PJe) ou folhas.
- **Folha de rosto:** vocativo, número do processo e um único parágrafo de abertura, com o nome da parte e o nome da peça em negrito.
- **Fecho**, inserido pelo script no fim de cada parte:

```
Nestes termos,
Pede deferimento.

[Local/UF], [data por extenso].

[Nome do advogado]
OAB/[UF] [número]
```

Advogado, inscrição e local vêm do usuário, do sistema ou da procuração nos autos e vão no campo `fecho` do JSON. Não os presuma: sem eles o script recusa a peça. Se faltarem, use `{{pendente:nome do advogado}}` e registre a pendência.

- Peça interposta em um juízo e julgada em outro tem **duas partes**: petição de interposição ou juntada, e razões.

## A. Petição inicial

Abertura: qualificação completa (CPC, art. 319, II), procuração, nome da ação, réu qualificado.

1. DOS FATOS: narração objetiva, sem qualificação jurídica prematura
2. DO DIREITO: norma, princípio ancorado, precedente, subsunção; um subtítulo por tese
3. DA TUTELA PROVISÓRIA, se houver: probabilidade do direito e perigo de dano, cada um com prova
4. DOS PEDIDOS E REQUERIMENTOS: principal; subsidiários em cascata; citação; provas (art. 319, VI); audiência de conciliação (VII); custas e honorários (art. 85); gratuidade, se for o caso
5. DO VALOR DA CAUSA: em algarismos e por extenso (V)

## B. Petição intermediária

1. DA SÍNTESE PROCESSUAL
2. DOS FUNDAMENTOS
3. DOS PEDIDOS: principal e subsidiários

## C. Apelação

**Parte 1, ao juízo de 1º grau:** interposição, preparo ou gratuidade, pedido de remessa.

**Parte 2, ao Tribunal:**
1. DA TEMPESTIVIDADE E DO PREPARO
2. DA SÍNTESE DA DEMANDA E DA SENTENÇA
3. DAS PRELIMINARES, inclusive as questões não preclusas do art. 1.009, § 1º
4. DAS RAZÕES PARA REFORMA: um subtítulo para cada fundamento da sentença
5. DOS DISPOSITIVOS PREQUESTIONADOS
6. DOS PEDIDOS: nulidade ou reforma, em ordem sucessiva; honorários

## D. Contrarrazões à apelação

**Parte 1, ao juízo de 1º grau:** juntada, com base no art. 1.010, § 1º, c/c art. 1.003, § 5º, do CPC.

**Parte 2, ao Tribunal** (apelante e apelado identificados):
1. DA TEMPESTIVIDADE
2. DA SÍNTESE DA DEMANDA
3. DO NÃO CONHECIMENTO, se couber
4. DOS FUNDAMENTOS PARA MANUTENÇÃO DA SENTENÇA: resposta a cada fundamento recursal
5. DOS DISPOSITIVOS PREQUESTIONADOS, se aplicável
6. DO PEDIDO: não conhecimento, se arguido; no mérito, desprovimento; majoração de honorários (art. 85, § 11)

## E. Recurso especial ou extraordinário

**Parte 1, ao presidente ou vice-presidente do tribunal recorrido:** interposição com a alínea constitucional, preparo e pedido de admissão e remessa.

**Parte 2, ao STJ ou STF:**
1. DA TEMPESTIVIDADE E DO PREPARO
2. DA SÍNTESE DO CASO
3. DO CABIMENTO
4. **REsp:** DA RELEVÂNCIA DA QUESTÃO DE DIREITO FEDERAL INFRACONSTITUCIONAL (CPC, art. 1.035-A, § 2º). **RE:** DA REPERCUSSÃO GERAL (CPC, art. 1.035)
5. DO PREQUESTIONAMENTO: trecho do acórdão para cada dispositivo
6. DA INAPLICABILIDADE DOS ÓBICES SUMULARES
7. DO MÉRITO: um subtítulo por violação
8. DO DISSÍDIO JURISPRUDENCIAL, na alínea "c": cotejo analítico
9. DOS PEDIDOS: conhecimento; provimento; subsidiários

Mantenha a palavra "RELEVÂNCIA" ou "REPERCUSSÃO GERAL" no título do tópico 4: o tópico é requisito de admissibilidade, e o validador o procura.

## F. Contrarrazões a REsp ou RE

**Parte 1, ao presidente ou vice-presidente do tribunal recorrido:** juntada (art. 1.030, *caput*).

**Parte 2, ao STJ ou STF:**
1. DA TEMPESTIVIDADE
2. DA SÍNTESE DO CASO
3. DO NÃO CONHECIMENTO: falta do tópico de relevância ou de repercussão geral, irrelevância, súmulas, falta de prequestionamento ou de cotejo
4. DO MÉRITO: ausência de violação, inaplicabilidade do paradigma, distinção
5. DO PEDIDO: inadmissão ou não conhecimento; subsidiariamente, desprovimento; honorários

## G. Agravo interno

Dirigido ao relator, com razões ao colegiado:
1. DA DECISÃO AGRAVADA: dispositivo e cada fundamento
2. DO CABIMENTO E DA TEMPESTIVIDADE
3. DAS RAZÕES PARA REFORMA: um subtítulo para cada fundamento impugnado
4. DO PEDIDO: retratação (art. 1.021, § 2º); subsidiariamente, julgamento colegiado e provimento

## H. Embargos de declaração

Ao órgão prolator:
1. DA TEMPESTIVIDADE
2. DA DECISÃO EMBARGADA
3. DO VÍCIO: omissão, contradição, obscuridade ou erro material, com o trecho
4. DO PREQUESTIONAMENTO, se for o caso
5. DOS PEDIDOS: saneamento do vício e, se decorrência lógica, efeito infringente

## I. Memoriais

Em 1º grau, razões finais escritas (CPC, art. 364, § 2º). Em tribunal, memoriais ao relator ou aos julgadores, sem invocar esse artigo.
1. DA SÍNTESE DOS FATOS RELEVANTES: só o provado, com remissão
2. DAS QUESTÕES JURÍDICAS CENTRAIS
3. DO PEDIDO FINAL

## Outras peças

Contestação, agravo de instrumento, AREsp, impugnação, embargos à execução e peças penais: monte a estrutura a partir do dispositivo que rege a peça, confira-o na fonte oficial e siga as regras comuns.
