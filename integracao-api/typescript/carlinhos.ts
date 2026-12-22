/**
 * Cliente da skill carlosarthurferraojrprocessocivil pela API do Claude.
 * Variáveis: ANTHROPIC_API_KEY, CARLINHOS_MODELO (ID do modelo) e CARLINHOS_SKILL_ID.
 * Use só no servidor. A chave nunca vai para o navegador.
 */
import Anthropic, { toFile } from "@anthropic-ai/sdk";
import { createReadStream } from "node:fs";

const MAX_RETOMADAS = 15;
const DOMINIOS = ["stf.jus.br", "stj.jus.br", "planalto.gov.br", "trf5.jus.br", "tjpe.jus.br"];

export type Status = "completa" | "com_pendencias" | "dados_insuficientes";
export interface Peca {
  status: Status;
  nome_peca: string;
  dados_faltantes: string[];
  pendencias: { categoria: string; descricao: string; bloqueia_protocolo: boolean }[];
  citacoes: { id: string; referencia: string; verificada: boolean; fonte_url?: string | null }[];
  [campo: string]: unknown;
}
export interface Resultado {
  peca: Peca;
  arquivos: { nome: string; conteudo: Buffer }[];
}

/** Cria a skill; se CARLINHOS_SKILL_ID existir, publica uma nova versão. */
export async function publicar(client: Anthropic, caminhoZip: string): Promise<string> {
  const files = [await toFile(createReadStream(caminhoZip), "carlosarthurferraojrprocessocivil.zip")];
  const id = process.env.CARLINHOS_SKILL_ID;
  if (id) {
    await client.skills.versions.create(id, { files });
    return id;
  }
  return (await client.skills.create({ display_name: "CarlosArthurFerraoJrProcessoCivil", files })).id;
}

export async function gerarPeca(
  client: Anthropic,
  pedido: Record<string, unknown>,
  autos: { nome: string; conteudo: Buffer }[]
): Promise<Resultado> {
  const skillId = process.env.CARLINHOS_SKILL_ID;
  const modelo = process.env.CARLINHOS_MODELO;
  if (!skillId || !modelo) throw new Error("Defina CARLINHOS_SKILL_ID e CARLINHOS_MODELO");
  const enviados: string[] = [];
  const gerados: string[] = [];
  try {
    const conteudo: Anthropic.ContentBlockParam[] = [];
    for (const pdf of autos) {
      const f = await client.files.upload({
        file: await toFile(pdf.conteudo, pdf.nome, { type: "application/pdf" })
      });
      enviados.push(f.id);
      conteudo.push({ type: "document", title: pdf.nome, source: { type: "file", file_id: f.id } });
    }
    conteudo.push({
      type: "text",
      text:
        "Chamada feita por sistema, sem usuário para responder a perguntas. " +
        "Use a skill carlosarthurferraojrprocessocivil para atender ao pedido abaixo e " +
        'grave os arquivos com --saida "$OUTPUT_DIR".\n\n<pedido>\n' +
        JSON.stringify(pedido, null, 2) +
        "\n</pedido>"
    });
    const messages: Anthropic.MessageParam[] = [{ role: "user", content: conteudo }];
    let containerId: string | undefined;
    let parada: string | null = null;

    for (let i = 0; i < MAX_RETOMADAS; i++) {
      const resposta = await client.messages
        .stream({
          model: modelo,
          max_tokens: 64000,
          output_config: { effort: "high" },
          container: {
            ...(containerId ? { id: containerId } : {}),
            skills: [{ type: "custom", skill_id: skillId, version: "latest" }]
          },
          tools: [
            { type: "code_execution_20260521", name: "code_execution" },
            { type: "web_search_20260318", name: "web_search", max_uses: 15, allowed_domains: DOMINIOS },
            { type: "web_fetch_20260318", name: "web_fetch", max_uses: 15, allowed_domains: DOMINIOS }
          ],
          messages
        })
        .finalMessage();
      for (const b of resposta.content) {
        if (b.type === "bash_code_execution_tool_result" && b.content.type === "bash_code_execution_result") {
          gerados.push(...b.content.content.map((a) => a.file_id));
        }
      }
      parada = resposta.stop_reason;
      if (parada !== "pause_turn") break;
      messages.push({ role: "assistant", content: resposta.content as Anthropic.ContentBlockParam[] });
      containerId = resposta.container?.id ?? containerId;
    }
    if (parada !== "end_turn") throw new Error(`geração interrompida: ${parada}`);

    const arquivos: Resultado["arquivos"] = [];
    let peca: Peca | undefined;
    for (const id of gerados) {
      const { filename } = await client.files.retrieveMetadata(id);
      const conteudoArq = Buffer.from(await (await client.files.download(id)).arrayBuffer());
      arquivos.push({ nome: filename, conteudo: conteudoArq });
      if (filename.endsWith(".json")) {
        const dados = JSON.parse(conteudoArq.toString("utf-8")) as Peca;
        if (["completa", "com_pendencias", "dados_insuficientes"].includes(dados?.status)) peca = dados;
      }
    }
    if (!peca) throw new Error("a resposta não trouxe o JSON da peça");
    return { peca, arquivos };
  } finally {
    // Autos e peças têm dados pessoais: não os deixe guardados na API.
    for (const id of [...enviados, ...gerados]) {
      await client.files.delete(id).catch((e) => console.warn(`arquivo ${id} não foi apagado da API:`, e));
    }
  }
}
