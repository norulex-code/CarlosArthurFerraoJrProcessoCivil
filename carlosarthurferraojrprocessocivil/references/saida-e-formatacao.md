# Saída e formatação

Sumário: Gerar o documento · Estrutura do JSON · Status · Uso por sistema · Padrão visual · Conferência

## Gerar o documento

Escreva a peça em `peca.json` e rode, a partir da pasta da skill:

```bash
python scripts/gerar_peca.py peca.json --saida <pasta>
```

O script valida o conteúdo e, se não houver erro, grava três arquivos, com nomes aceitos pelo PJe (sem acento, espaço ou símbolo):

- `<nome>.docx`: a peça;
- `<nome>_checklist.md`: checklist pré-protocolo;
- `<nome>.json`: os dados da peça, para sistemas.

Com `--so-validar`, apenas confere. Se houver erro, corrija o JSON e rode de novo; não contorne o validador. Precisa de `python-docx`.

O validador confere formato, campos não preenchidos, dígito do número CNJ, tópicos obrigatórios de REsp e RE e processos citados sem registro. **Ele não confere se o precedente existe nem se o argumento está certo**; isso é com você e com o advogado.

## Estrutura do JSON

O esquema está em `assets/peca.schema.json`; há um exemplo fictício em `assets/exemplo-peca.json`. Pontos principais:

- `partes`: uma ou duas folhas, cada uma com `vocativo`, `abertura`, `secoes` e, se quiser, `identificacao` (por exemplo, "Apelante: ..."). Cada parte começa em página nova e recebe o fecho.
- `secoes[].blocos[].tipo`: `paragrafo`, `subtitulo`, `citacao` (recuada) ou `item` (pedidos, com `rotulo` "a)").
- No texto, `**negrito**` e `*itálico*`.
- `citacoes`: registre toda jurisprudência e doutrina, com `id`. Ligue o texto ao registro pelo campo `citacao_id` do bloco ou escrevendo `{{cit:ID}}` logo após a citação no parágrafo. O marcador some se a citação estiver verificada; se não, vira o aviso destacado "[CITAÇÃO NÃO VERIFICADA: CONFERIR ANTES DO PROTOCOLO]".
- `pendencias`: datas, fatos e conferências que cabem ao advogado, cada uma com `bloqueia_protocolo`.
- Dado de preenchimento ausente: escreva `{{pendente:descrição}}` no texto. Ele aparece destacado no documento. Não deixe campos entre colchetes.

## Status

| Status | Quando |
|---|---|
| `completa` | Sem citação não verificada e sem pendência que bloqueie o protocolo |
| `com_pendencias` | Peça redigida, mas o advogado precisa resolver algo antes de protocolar |
| `dados_insuficientes` | Não dá para redigir com segurança. Preencha `dados_faltantes` e deixe `partes` vazia |

Nenhum status significa "pode protocolar sem ler". A revisão do advogado é sempre necessária.

## Uso por sistema

Quando a chamada vier de um sistema (o pedido diz isso ou traz os dados em JSON):

- não faça perguntas: registre pendências ou devolva `dados_insuficientes`;
- use o advogado, o local e a data recebidos no pedido;
- rode o script com `--saida "$OUTPUT_DIR"`, se essa variável existir, para que os arquivos sejam devolvidos pela API. Em `dados_insuficientes`, o script grava só o JSON e o checklist;
- termine com uma frase de status. O sistema lê o JSON, não o texto do chat.

## Padrão visual

O script já aplica: A4, Calibri 11, justificado, entrelinha 1,5; títulos em caixa alta com fio inferior; subtítulos em negrito; citação recuada. Sem logo, timbre, QR code, tabela na folha de rosto ou numeração de parágrafos.

Outra fonte: `"formatacao": {"fonte": "Times New Roman", "tamanho": 12, "recuo_primeira_linha_cm": 1.27}`. Use só a pedido.

Não faça cópia automática das peças no Google Drive.

## Conferência

Se houver LibreOffice, converta para PDF e veja as páginas antes de entregar:

```bash
soffice --headless --convert-to pdf <nome>.docx && pdftoppm -r 60 -png <nome>.pdf pagina
```
