# Integração da skill CarlosArthurFerraoJrProcessoCivil

O sistema envia o pedido e os autos em PDF para a API do Claude, que executa a skill e devolve três arquivos: a peça em DOCX, o checklist e um JSON com os dados.

## Preparar

1. Crie uma chave em platform.claude.com e guarde-a no servidor como `ANTHROPIC_API_KEY`. O uso da API é cobrado à parte da assinatura do claude.ai.
2. Instale o SDK: `pip install anthropic` ou `npm install @anthropic-ai/sdk`.
3. Na raiz do repositório, compacte a skill (`zip -r carlosarthurferraojrprocessocivil.zip carlosarthurferraojrprocessocivil`) e publique-a: `python integracao-api/python/carlinhos.py publicar carlosarthurferraojrprocessocivil.zip`.
4. Guarde o ID devolvido como `CARLINHOS_SKILL_ID`. Com essa variável definida, o mesmo comando publica uma nova versão.
5. Defina `CARLINHOS_MODELO` com o ID do modelo a usar (lista em platform.claude.com/docs).

A skill salva no claude.ai e a publicada na API são cópias separadas. Ao mudar uma, atualize a outra.

## Usar

- Python: `python python/carlinhos.py gerar pedido-exemplo.json autos.pdf --saida saida`
- TypeScript: `gerarPeca(new Anthropic(), pedido, [{ nome, conteudo }])`, em `typescript/carlinhos.ts`

O pedido é livre; `pedido-exemplo.json` mostra os campos úteis. A geração pode levar vários minutos: rode em fila ou tarefa de segundo plano, não dentro da requisição do navegador.

## O que o sistema faz com o status

| `status` | Ação |
|---|---|
| `completa` | Enviar para revisão do advogado |
| `com_pendencias` | Mostrar `pendencias` e as citações com `verificada: false` antes de liberar o DOCX |
| `dados_insuficientes` | Pedir ao usuário os itens de `dados_faltantes` e chamar de novo |

Não ligue a saída ao protocolo automático. A peça depende da leitura de quem assina.

## Sigilo e segurança

- Só usuários autenticados do escritório devem acionar a geração. Registre quem pediu e quando.
- O cliente apaga da API os arquivos que enviou e recebeu, mas o contêiner de execução pode reter dados por até 30 dias. Skills e execução de código não aceitam retenção zero, e alguns modelos exigem retenção de 30 dias. Avalie isso antes de enviar processo em segredo de justiça ou com dados de saúde.
- Skills são visíveis a todo o workspace da API. Use um workspace só do escritório.
- A pesquisa se limita aos domínios de `DOMINIOS`. Acrescente os tribunais em que atuar.
