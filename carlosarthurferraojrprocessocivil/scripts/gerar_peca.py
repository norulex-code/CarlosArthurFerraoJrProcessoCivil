#!/usr/bin/env python3
"""Valida peca.json e gera DOCX, checklist e JSON.

Uso: python gerar_peca.py peca.json --saida PASTA [--nome NOME] [--so-validar]
Saída: 0 = ok; 1 = erros de conteúdo; 2 = arquivo ilegível.
"""
import argparse
import datetime as dt
import json
import re
import sys
import unicodedata
from pathlib import Path

ESQUEMA = Path(__file__).resolve().parent.parent / "assets" / "peca.schema.json"
AVISO = "[CITAÇÃO NÃO VERIFICADA: CONFERIR ANTES DO PROTOCOLO]"
FECHO = {"local": "", "advogado": "", "oab": ""}  # sem padrão: quem assina vem sempre do pedido
MESES = ("janeiro fevereiro março abril maio junho julho agosto setembro "
         "outubro novembro dezembro").split()
# Lei 15.484/2026, arts. 4º e 7º.
INICIO_RELEVANCIA = "2026-09-03"

RE_MARCA = re.compile(r"\{\{(cit|pendente):([^{}]+)\}\}")
# Campo de modelo esquecido; "[...]" e "[sic]" são usos legítimos em citação.
RE_CAMPO = re.compile(r"\[(?!\s*(?:\.\.\.|…|sic)\s*\])[^\[\]\n]{1,80}\]")
RE_CNJ = re.compile(r"\b(\d{7})-(\d{2})\.(\d{4})\.(\d)\.(\d{2})\.(\d{4})\b")
RE_JULGADO = re.compile(
    r"\b(?:REsp|AREsp|EREsp|EAREsp|AgInt|AgRg|EDcl|RE|ARE|ADI|ADC|ADPF|HC|RHC|RMS|MS|Rcl|"
    r"Recurso Especial|Recurso Extraordinário)\b[^\d\n]{0,30}(\d{1,3}(?:\.\d{3})+|\d{4,8})(?!\d)")
RE_SUMULA_TEMA = re.compile(
    r"\b(Súmulas?(?:\s+Vinculantes?)?|Temas?(?:\s+Repetitivos?)?)\s+(?:n[º°.]*\s*)?(\d[\d.]*)", re.I)


def digitos(s):
    return re.sub(r"\D", "", s or "")


def sem_acento(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


def nome_pje(s):
    return re.sub(r"[^A-Za-z0-9]+", "_", sem_acento(s)).strip("_")[:80] or "peca"


def cnj_valido(m):
    n, dv, ano, j, tr, orig = m.groups()
    return int(n + ano + j + tr + orig + dv) % 97 == 1


def textos(peca):
    """Percorre (local, texto) de tudo que vai impresso; em transcrição, o local termina em '(citação)'."""
    for i, parte in enumerate(peca["partes"], 1):
        for t in parte["vocativo"]:
            yield f"parte {i}, vocativo", t
        for t in parte.get("identificacao", []):
            yield f"parte {i}, identificação", t
        yield f"parte {i}, abertura", parte["abertura"]
        for s in parte["secoes"]:
            yield f"parte {i}, título", s["titulo"]
            for b in s["blocos"]:
                yield f"parte {i}, {s['titulo']}" + (" (citação)" if b["tipo"] == "citacao" else ""), b["texto"]


def validar_esquema(peca):
    try:
        import jsonschema
    except ImportError:
        falta = [c for c in json.loads(ESQUEMA.read_text("utf-8"))["required"] if c not in peca]
        return ([f"campo obrigatório ausente: {c}" for c in falta],
                ["biblioteca jsonschema ausente: só os campos principais foram conferidos"])
    v = jsonschema.Draft202012Validator(json.loads(ESQUEMA.read_text("utf-8")))
    return ([f"{'/'.join(map(str, e.absolute_path)) or 'raiz'}: {e.message[:200]}"
             for e in v.iter_errors(peca)], [])


def validar(peca):
    erros, avisos = validar_esquema(peca)
    if erros:
        return erros, avisos

    status = peca["status"]
    if status == "dados_insuficientes":
        if not peca["dados_faltantes"]:
            erros.append("status dados_insuficientes exige a lista dados_faltantes")
        if peca["partes"]:
            erros.append("status dados_insuficientes exige partes vazia")
        return erros, avisos
    if not peca["partes"]:
        return ["a peça não tem partes"], avisos

    faltam = [k for k, v in fecho_da(peca).items() if k in FECHO and not v.strip()]
    if faltam:
        erros.append("fecho sem " + ", ".join(faltam) + ": informe quem assina e o local em 'fecho'")

    cits = {c["id"]: c for c in peca["citacoes"]}
    if len(cits) != len(peca["citacoes"]):
        erros.append("há citações com id repetido")

    # Citações: registro, uso e verificação
    usados, pendentes = set(), []
    for parte in peca["partes"]:
        for s in parte["secoes"]:
            for b in s["blocos"]:
                if b.get("citacao_id"):
                    usados.add(b["citacao_id"])
                elif b["tipo"] == "citacao" and "{{cit:" not in b["texto"]:
                    avisos.append(f"citação sem registro em '{s['titulo']}': "
                                  f"\"{b['texto'][:60]}...\" (dispensável se for trecho dos autos ou de lei)")
    for local, t in textos(peca):
        for tipo, valor in RE_MARCA.findall(t):
            if tipo == "cit":
                usados.add(valor.strip())
            else:
                pendentes.append((local, valor.strip()))
        limpo = RE_MARCA.sub("", t)
        if "{{" in limpo or "}}" in limpo:
            erros.append(f"{local}: marcador {{{{...}}}} malformado")
        for campo in RE_CAMPO.findall(limpo):
            if local.endswith("(citação)"):
                avisos.append(f"{local}: confira se {campo} é interpolação do original ou campo esquecido")
            else:
                erros.append(f"{local}: campo não preenchido {campo}")
    for i in sorted(usados - set(cits)):
        erros.append(f"citação '{i}' usada no texto, mas não registrada em citacoes")
    for i in sorted(set(cits) - usados):
        erros.append(f"citação '{i}' registrada, mas não ligada ao texto (use citacao_id ou {{{{cit:{i}}}}})")
    for c in peca["citacoes"]:
        if c["verificada"] and not c.get("fonte_url") and c["tipo"] != "doutrina":
            erros.append(f"citação '{c['id']}' marcada como verificada sem fonte_url")
        if c["tipo"] == "jurisprudencia":
            falta = [k for k in ("tribunal", "numero", "orgao_julgador", "relator", "data_julgamento") if not c.get(k)]
            if falta:
                (erros if c["verificada"] else avisos).append(
                    f"citação '{c['id']}' incompleta: falta {', '.join(falta)}")

    # Julgados mencionados sem registro
    registro = [digitos(c.get("numero")) for c in peca["citacoes"]]
    registro += [digitos(n) for c in peca["citacoes"]
                 for n in re.findall(r"\d[\d.\-]*", c["referencia"])]
    proprio = digitos(peca["processo"].get("numero"))
    for local, t in textos(peca):
        for m in RE_JULGADO.finditer(t):
            if digitos(m[1]) not in registro and digitos(m[1]) != proprio:
                erros.append(f"{local}: julgado '{m[0]}' sem registro em citacoes")
        for m in RE_SUMULA_TEMA.finditer(t):
            if digitos(m[2]) not in registro:
                avisos.append(f"{local}: '{m[0]}' sem registro em citacoes")

    # Número CNJ
    vistos = set()
    for local, t in [("processo.numero", peca["processo"].get("numero") or "")] + list(textos(peca)):
        for m in RE_CNJ.finditer(t):
            if m[0] not in vistos and not cnj_valido(m):
                erros.append(f"{local}: dígito verificador do processo {m[0]} não confere")
            vistos.add(m[0])

    # Tópicos obrigatórios
    titulos = sem_acento(" | ".join(s["titulo"] for p in peca["partes"] for s in p["secoes"])).upper()
    if peca["tipo_peca"] == "recurso_especial" and "RELEVANCIA" not in titulos:
        data = peca["processo"].get("data_publicacao_acordao")
        if data and data < INICIO_RELEVANCIA:
            avisos.append("sem tópico de relevância: acórdão anterior à vigência da Lei 15.484/2026; confirme a data")
        else:
            erros.append("REsp sem tópico específico de relevância (CPC, art. 1.035-A, §§ 2º e 3º)")
    if peca["tipo_peca"] == "recurso_extraordinario" and "REPERCUSSAO GERAL" not in titulos:
        erros.append("RE sem tópico de repercussão geral (CPC, art. 1.035)")
    if peca["tipo_peca"] in {"apelacao", "contrarrazoes_apelacao", "recurso_especial", "recurso_extraordinario",
                             "contrarrazoes_resp", "contrarrazoes_re"} and len(peca["partes"]) < 2:
        avisos.append("esta peça costuma ter duas partes: petição de interposição ou juntada, e razões")

    # Coerência do status
    motivos = []
    if any(not c["verificada"] for c in peca["citacoes"]):
        motivos.append("citação não verificada")
    if any(p["bloqueia_protocolo"] for p in peca["pendencias"]):
        motivos.append("pendência que bloqueia o protocolo")
    if pendentes:
        motivos.append("dado pendente no texto")
    if peca["dados_faltantes"]:
        motivos.append("dados faltantes")
    if status == "completa" and motivos:
        erros.append("status 'completa' incompatível com: " + ", ".join(motivos) + "; use 'com_pendencias'")
    return erros, avisos


def data_extenso(d):
    return f"{d.day}{'º' if d.day == 1 else ''} de {MESES[d.month - 1]} de {d.year}"


def fecho_da(peca):
    f = {**FECHO, **{k: v for k, v in peca.get("fecho", {}).items() if v}}
    f.setdefault("data", data_extenso(dt.date.today()))
    return f


def gerar_docx(peca, destino):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH as AL, WD_COLOR_INDEX
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    fmt = peca.get("formatacao", {})
    fonte, tam = fmt.get("fonte", "Calibri"), fmt.get("tamanho", 11)
    recuo = Cm(fmt.get("recuo_primeira_linha_cm", 0))
    verificada = {c["id"]: c["verificada"] for c in peca["citacoes"]}

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin, sec.top_margin = Cm(3), Cm(3)
    sec.right_margin, sec.bottom_margin = Cm(2), Cm(2)
    f = fecho_da(peca)
    doc.core_properties.title = peca["nome_peca"]
    doc.core_properties.author = f["advogado"]
    doc.core_properties.language = "pt-BR"
    doc.core_properties.comments = ""

    def ajustar_fonte(estilo, tamanho):
        estilo.font.name, estilo.font.size = fonte, Pt(tamanho)
        rf = estilo.element.get_or_add_rPr().get_or_add_rFonts()
        for a in list(rf.attrib):
            if "Theme" in a or "theme" in a:
                del rf.attrib[a]
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(a), fonte)

    normal = doc.styles["Normal"]
    ajustar_fonte(normal, tam)
    idioma = OxmlElement("w:lang")
    idioma.set(qn("w:val"), "pt-BR")
    normal.element.get_or_add_rPr().append(idioma)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(8)
    for nivel, antes in ((1, 18), (2, 10)):
        h = doc.styles[f"Heading {nivel}"]
        ajustar_fonte(h, tam)
        h.font.bold, h.font.italic, h.font.color.rgb = True, False, RGBColor(0, 0, 0)
        h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(antes), Pt(8)
        h.paragraph_format.keep_with_next = True
        h.paragraph_format.line_spacing = 1.5

    def destaque(p, texto):
        r = p.add_run(texto)
        r.bold = True
        r.font.highlight_color = WD_COLOR_INDEX.YELLOW

    def escrever(p, texto, negrito=False):
        pos = 0
        padrao = re.compile(r"\{\{(cit|pendente):([^{}]+)\}\}|\*\*(.+?)\*\*|\*([^*\s](?:[^*]*[^*\s])?)\*", re.S)
        for m in padrao.finditer(texto):
            if m.start() > pos:
                p.add_run(texto[pos:m.start()]).bold = negrito or None
            if m[1] == "cit":
                if not verificada.get(m[2].strip(), False):
                    destaque(p, " " + AVISO)
            elif m[1]:
                destaque(p, f"[PENDENTE: {m[2].strip()}]")
            elif m[3]:
                p.add_run(m[3]).bold = True
            else:
                r = p.add_run(m[4])
                r.italic, r.bold = True, negrito or None
            pos = m.end()
        if pos < len(texto):
            p.add_run(texto[pos:]).bold = negrito or None

    def fio(p):
        b = OxmlElement("w:pBdr")
        x = OxmlElement("w:bottom")
        for k, v in (("val", "single"), ("sz", "6"), ("space", "2"), ("color", "808080")):
            x.set(qn(f"w:{k}"), v)
        b.append(x)
        # O esquema do Word exige pBdr antes de espaçamento, recuo e alinhamento.
        pPr = p._p.get_or_add_pPr()
        depois = [e for e in pPr if e.tag in {qn(t) for t in (
            "w:shd", "w:tabs", "w:spacing", "w:ind", "w:jc", "w:rPr")}]
        depois[0].addprevious(b) if depois else pPr.append(b)

    for i, parte in enumerate(peca["partes"]):
        for j, linha in enumerate(parte["vocativo"]):
            p = doc.add_paragraph()
            p.alignment = AL.CENTER
            p.paragraph_format.page_break_before = i > 0 and j == 0
            escrever(p, linha.upper() if "{{" not in linha else linha, negrito=True)
        numero = peca["processo"].get("numero")
        if numero:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(24)
            escrever(p, f"Processo nº {numero}")
        for linha in parte.get("identificacao", []):
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(0)
            escrever(p, linha)
        p = doc.add_paragraph()
        p.alignment = AL.JUSTIFY
        p.paragraph_format.space_before = Pt(24)
        p.paragraph_format.first_line_indent = recuo
        escrever(p, parte["abertura"])

        for s in parte["secoes"]:
            p = doc.add_paragraph(style="Heading 1")
            escrever(p, s["titulo"].upper(), negrito=True)
            fio(p)
            for b in s["blocos"]:
                p = doc.add_paragraph(style="Heading 2" if b["tipo"] == "subtitulo" else None)
                texto = b["texto"]
                if b.get("citacao_id") and "{{cit:" + b["citacao_id"] not in texto:
                    texto += "{{cit:" + b["citacao_id"] + "}}"
                if b["tipo"] != "subtitulo":
                    p.alignment = AL.JUSTIFY
                if b["tipo"] == "paragrafo":
                    p.paragraph_format.first_line_indent = recuo
                elif b["tipo"] == "citacao":
                    p.paragraph_format.left_indent = Cm(4)
                    p.paragraph_format.line_spacing = 1.0
                elif b["tipo"] == "item":
                    p.paragraph_format.left_indent = Cm(1)
                    p.paragraph_format.first_line_indent = Cm(-0.75)
                    p.paragraph_format.tab_stops.add_tab_stop(Cm(1))
                    texto = (b.get("rotulo") or "•") + "\t" + texto
                escrever(p, texto, negrito=b["tipo"] == "subtitulo")
                if b["tipo"] == "citacao":
                    for r in p.runs:
                        r.font.size = Pt(tam - 1)

        if parte["secoes"]:  # evita fecho sozinho na última página
            p.paragraph_format.keep_with_next = True
        linhas = (("Nestes termos,", 12, 0), ("Pede deferimento.", 0, 12),
                  (f"{f['local']}, {f['data'].rstrip('.')}.", 0, 24),
                  (f["advogado"], 0, 0), (f["oab"], 0, 0))
        for n, (t, antes, depois) in enumerate(linhas):
            p = doc.add_paragraph()
            p.alignment = AL.CENTER if n >= 3 else AL.LEFT
            p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(antes), Pt(depois)
            p.paragraph_format.keep_with_next = n < len(linhas) - 1
            escrever(p, t, negrito=n == 3)
    doc.save(destino)


def checklist(peca, avisos):
    pr = peca["processo"]
    L = [f"# Checklist pré-protocolo: {peca['nome_peca']}", "",
         f"- **Processo:** {pr.get('numero') or 'ainda sem número'}",
         f"- **Autor:** {pr['autor']}", f"- **Réu:** {pr['reu']}",
         f"- **Representamos:** {peca['parte_representada']['nome']} (polo {peca['parte_representada']['polo']})",
         f"- **Status:** {peca['status']}", ""]

    def bloco(titulo, itens, vazio=None):
        if itens or vazio:
            L.extend([f"## {titulo}", ""] + ([f"- [ ] {i}" for i in itens] or [vazio]) + [""])

    bloco("Dados que faltam", peca["dados_faltantes"])
    bloco("Resolver antes de protocolar", [p["descricao"] for p in peca["pendencias"] if p["bloqueia_protocolo"]]
          + [f"Preencher: {v.strip()} ({local})" for local, t in textos(peca)
             for tipo, v in RE_MARCA.findall(t) if tipo == "pendente"])
    bloco("Citações não verificadas", [c["referencia"] + (f" ({c['observacao']})" if c.get("observacao") else "")
                                       for c in peca["citacoes"] if not c["verificada"]])
    if peca["partes"]:
        bloco("Citações marcadas como verificadas (reconferir por amostragem)",
              [f"{c['referencia']} {c.get('fonte_url') or ''}".strip() for c in peca["citacoes"] if c["verificada"]],
              "Nenhuma.")
    bloco("Outros pontos de atenção", [p["descricao"] for p in peca["pendencias"] if not p["bloqueia_protocolo"]])
    bloco("Avisos do validador", avisos)
    if peca["partes"]:
        bloco("Sempre", ["Prazo contado e tempestividade conferida", "Preparo ou gratuidade",
                         "Procuração e substabelecimento", "Anexos com nome sem acento, espaço ou símbolo",
                         "Leitura integral da peça pelo advogado que assina"])
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="Valida e gera a peça processual")
    ap.add_argument("json")
    ap.add_argument("--saida", default=".")
    ap.add_argument("--nome")
    ap.add_argument("--so-validar", action="store_true")
    a = ap.parse_args()
    try:
        peca = json.loads(Path(a.json).read_text("utf-8"))
    except (OSError, ValueError) as e:
        print(f"ERRO: não foi possível ler {a.json}: {e}", file=sys.stderr)
        return 2
    erros, avisos = validar(peca)
    for x in avisos:
        print("AVISO:", x)
    for x in erros:
        print("ERRO:", x)
    if erros:
        print(f"{len(erros)} erro(s). Nenhum arquivo gerado.")
        return 1
    if a.so_validar:
        print("Validação sem erros.")
        return 0
    pasta = Path(a.saida)
    pasta.mkdir(parents=True, exist_ok=True)
    base = nome_pje(a.nome or peca["nome_peca"])
    gerados = []
    if peca["partes"]:
        gerar_docx(peca, pasta / f"{base}.docx")
        gerados.append(f"{base}.docx")
        peca["fecho"] = fecho_da(peca)
    (pasta / f"{base}_checklist.md").write_text(checklist(peca, avisos), "utf-8")
    (pasta / f"{base}.json").write_text(json.dumps(peca, ensure_ascii=False, indent=2), "utf-8")
    gerados += [f"{base}_checklist.md", f"{base}.json"]
    print("Gerados em", pasta, ":", ", ".join(gerados))
    return 0


if __name__ == "__main__":
    sys.exit(main())
