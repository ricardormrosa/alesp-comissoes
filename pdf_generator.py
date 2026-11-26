import io
from typing import Dict, List
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from data import DEPUTADOS

MAPA_DEPUTADOS = {d["id"]: d for d in DEPUTADOS}

def formatar_nome_deputado(dep_id) -> str:
    if not dep_id or dep_id not in MAPA_DEPUTADOS:
        return " "
    d = MAPA_DEPUTADOS[dep_id]
    return f"{d['nome']} ({d['partido']})"

def gerar_pdf_comissoes(comissoes_estado: List[Dict]) -> bytes:
    """
    Gera um PDF em memória onde cada comissão ocupa exatamente 1 página.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
    )

    styles = getSampleStyleSheet()
    titulo_style = ParagraphStyle(
        "TituloALESP",
        parent=styles["Heading1"],
        fontSize=13,
        textColor=colors.HexColor("#1B365D"),
        spaceAfter=4,
    )
    subtitulo_style = ParagraphStyle(
        "SubtituloComissao",
        parent=styles["Heading2"],
        fontSize=11,
        textColor=colors.HexColor("#333333"),
        spaceAfter=10,
    )
    info_style = ParagraphStyle(
        "InfoStyle",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#555555"),
        spaceAfter=12,
    )

    elementos = []

    for idx, com in enumerate(comissoes_estado):
        elementos.append(Paragraph("ASSEMBLEIA LEGISLATIVA DO ESTADO DE SÃO PAULO", titulo_style))
        elementos.append(Paragraph(f"{com['id']} - {com['nome']}", subtitulo_style))

        vagas_totais = com["vagas"]
        efetivos = com["slots_efetivos"]
        suplentes = com["slots_suplentes"]

        preenchidos_ef = sum(1 for s in efetivos if s.get("deputado_id"))
        preenchidos_sup = sum(1 for s in suplentes if s.get("deputado_id"))

        elementos.append(
            Paragraph(
                f"<b>Composição:</b> {vagas_totais} Membros | "
                f"<b>Efetivos preenchidos:</b> {preenchidos_ef}/{vagas_totais} | "
                f"<b>Suplentes preenchidos:</b> {preenchidos_sup}/{vagas_totais}",
                info_style,
            )
        )

        # Tabela unificada sem a coluna de origem/critério
        dados_tabela = [["#", "Bancada / Federação", "Membro Efetivo", "Membro Suplente"]]

        for i in range(vagas_totais):
            slot_ef = efetivos[i]
            slot_sup = suplentes[i]

            bancada = slot_ef.get("bancada", "-")
            nome_ef = formatar_nome_deputado(slot_ef.get("deputado_id"))
            nome_sup = formatar_nome_deputado(slot_sup.get("deputado_id"))

            dados_tabela.append([str(i + 1), bancada, nome_ef, nome_sup])

        tabela = Table(dados_tabela, colWidths=[24, 130, 185, 185])
        tabela.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 8.5),
                    ("ALIGN", (0, 0), (0, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 1), (-1, -1), 8),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F6F9")]),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )

        elementos.append(tabela)
        elementos.append(Spacer(1, 14))

        # Quebra de página obrigatória após cada comissão (exceto a última)
        if idx < len(comissoes_estado) - 1:
            elementos.append(PageBreak())

    doc.build(elementos)
    buffer.seek(0)
    return buffer.getvalue()