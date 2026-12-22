"""Cliente da skill carlosarthurferraojrprocessocivil pela API do Claude.

    python carlinhos.py publicar carlosarthurferraojrprocessocivil.zip
    python carlinhos.py gerar pedido.json autos.pdf --saida ./saida

Variáveis: ANTHROPIC_API_KEY, CARLINHOS_MODELO (ID do modelo) e CARLINHOS_SKILL_ID (devolvido por "publicar").
Use só no servidor. A chave nunca vai para o navegador.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any

import anthropic

MAX_RETOMADAS = 15
DOMINIOS = ["stf.jus.br", "stj.jus.br", "planalto.gov.br", "trf5.jus.br", "tjpe.jus.br"]
STATUS = {"completa", "com_pendencias", "dados_insuficientes"}


class ErroCarlinhos(RuntimeError):
    pass


def publicar(client: anthropic.Anthropic, zip_skill: Path) -> str:
    """Cria a skill; se CARLINHOS_SKILL_ID existir, publica uma nova versão."""
    skill_id = os.environ.get("CARLINHOS_SKILL_ID")
    with open(zip_skill, "rb") as f:
        if skill_id:
            client.skills.versions.create(skill_id=skill_id, files=[f])
            return skill_id
        return client.skills.create(display_name="CarlosArthurFerraoJrProcessoCivil", files=[f]).id


def gerar_peca(client: anthropic.Anthropic, pedido: dict[str, Any], autos: list[Path], saida: Path) -> dict[str, Any]:
    """Gera a peça, grava os arquivos em `saida` e devolve o JSON da peça."""
    skill_id, modelo = os.environ["CARLINHOS_SKILL_ID"], os.environ["CARLINHOS_MODELO"]
    saida.mkdir(parents=True, exist_ok=True)
    temporarios: list[str] = []
    try:
        conteudo: list[Any] = []
        for pdf in autos:
            with open(pdf, "rb") as f:
                enviado = client.files.upload(file=(pdf.name, f, "application/pdf"))
            temporarios.append(enviado.id)
            conteudo.append({"type": "document", "title": pdf.name, "source": {"type": "file", "file_id": enviado.id}})
        conteudo.append({"type": "text", "text": (
            "Chamada feita por sistema, sem usuário para responder a perguntas. "
            "Use a skill carlosarthurferraojrprocessocivil para atender ao pedido abaixo e "
            'grave os arquivos com --saida "$OUTPUT_DIR".\n\n<pedido>\n'
            + json.dumps(pedido, ensure_ascii=False, indent=2) + "\n</pedido>")})
        mensagens: list[Any] = [{"role": "user", "content": conteudo}]
        container: dict[str, Any] = {"skills": [{"type": "custom", "skill_id": skill_id, "version": "latest"}]}

        parada: str | None = None
        for _ in range(MAX_RETOMADAS):
            with client.messages.stream(
                model=modelo,
                max_tokens=64000,
                output_config={"effort": "high"},
                container=container,  # type: ignore[arg-type]
                tools=[
                    {"type": "code_execution_20260521", "name": "code_execution"},
                    {"type": "web_search_20260318", "name": "web_search", "max_uses": 15, "allowed_domains": DOMINIOS},
                    {"type": "web_fetch_20260318", "name": "web_fetch", "max_uses": 15, "allowed_domains": DOMINIOS},
                ],
                messages=mensagens,
            ) as stream:
                resposta = stream.get_final_message()
            for bloco in resposta.content:
                if bloco.type == "bash_code_execution_tool_result" and bloco.content.type == "bash_code_execution_result":
                    temporarios += [arq.file_id for arq in bloco.content.content]
            parada = resposta.stop_reason
            if parada != "pause_turn":
                break
            mensagens.append({"role": "assistant", "content": resposta.content})
            if resposta.container:
                container["id"] = resposta.container.id
        if parada != "end_turn":
            raise ErroCarlinhos(f"geração interrompida: {parada}")

        peca: dict[str, Any] | None = None
        for file_id in temporarios[len(autos):]:
            nome = Path(client.files.retrieve_metadata(file_id).filename).name
            destino = saida / nome
            client.files.download(file_id).write_to_file(destino)
            if destino.suffix == ".json":
                dados = json.loads(destino.read_text("utf-8"))
                if isinstance(dados, dict) and dados.get("status") in STATUS:
                    peca = dados
        if peca is None:
            raise ErroCarlinhos("a resposta não trouxe o JSON da peça")
        return peca
    finally:
        # Autos e peças têm dados pessoais: não os deixe guardados na API.
        for file_id in temporarios:
            try:
                client.files.delete(file_id)
            except anthropic.APIError as e:
                print(f"aviso: arquivo {file_id} não foi apagado da API: {e}")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="acao", required=True)
    p = sub.add_parser("publicar")
    p.add_argument("zip", type=Path)
    g = sub.add_parser("gerar")
    g.add_argument("pedido", type=Path)
    g.add_argument("autos", type=Path, nargs="*")
    g.add_argument("--saida", type=Path, default=Path("saida"))
    a = ap.parse_args()
    client = anthropic.Anthropic()
    if a.acao == "publicar":
        print("CARLINHOS_SKILL_ID =", publicar(client, a.zip))
        return
    peca = gerar_peca(client, json.loads(a.pedido.read_text("utf-8")), a.autos, a.saida)
    print("status:", peca["status"])
    for item in peca["dados_faltantes"]:
        print("falta:", item)
    for item in peca["pendencias"]:
        print("pendência:", item["descricao"])


if __name__ == "__main__":
    main()
