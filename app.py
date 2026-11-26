import json
import os
import streamlit as st
from data import DEPUTADOS, COMISSOES_PERMANENTES, calcular_tamanho_bancadas
from engine import calcular_proporcionalidade_art26, listar_deputados_da_bancada
from pdf_generator import gerar_pdf_comissoes

ARQUIVO_ESTADO = "estado_comissoes.json"

st.set_page_config(page_title="Comissões Permanentes - ALESP", layout="wide")

def criar_estado_inicial():
    estado = []
    for com in COMISSOES_PERMANENTES:
        calc = calcular_proporcionalidade_art26(com["vagas"])
        slots_ef = []
        slots_sup = []

        # Preenche primeiro as vagas garantidas pelo quociente partidário
        for bancada, qtd in calc["vagas_garantidas"].items():
            for _ in range(qtd):
                slots_ef.append({"bancada": bancada, "origem": "Proporcional", "deputado_id": None})
                slots_sup.append({"bancada": bancada, "origem": "Proporcional", "deputado_id": None})

        # Adiciona as vagas remanescentes (Acordo - § 2º)
        for _ in range(calc["vagas_para_acordo"]):
            slots_ef.append({"bancada": "", "origem": "Acordo", "deputado_id": None})
            slots_sup.append({"bancada": "", "origem": "Acordo", "deputado_id": None})

        estado.append({
            "id": com["id"],
            "nome": com["nome"],
            "vagas": com["vagas"],
            "slots_efetivos": slots_ef,
            "slots_suplentes": slots_sup,
        })
    return estado

def carregar_estado():
    if os.path.exists(ARQUIVO_ESTADO):
        with open(ARQUIVO_ESTADO, "r", encoding="utf-8") as f:
            return json.load(f)
    return criar_estado_inicial()

def salvar_estado(estado):
    with open(ARQUIVO_ESTADO, "w", encoding="utf-8") as f:
        json.dump(estado, f, ensure_ascii=False, indent=2)

if "comissoes" not in st.session_state:
    st.session_state.comissoes = carregar_estado()

st.title("🏛️ Distribuição de Comissões Permanentes — ALESP")

# Indicador Global no Topo
total_vagas_ef = sum(c["vagas"] for c in st.session_state.comissoes)
preenchidas_ef = sum(
    1 for c in st.session_state.comissoes for s in c["slots_efetivos"] if s.get("deputado_id")
)
preenchidas_sup = sum(
    1 for c in st.session_state.comissoes for s in c["slots_suplentes"] if s.get("deputado_id")
)

col1, col2, col3 = st.columns(3)
col1.metric("Comissões Permanentes", "21 (94 Deputados)")
col2.metric("Efetivos Preenchidos", f"{preenchidas_ef} / {total_vagas_ef}", f"Faltam {total_vagas_ef - preenchidas_ef}")
col3.metric("Suplentes Preenchidos", f"{preenchidas_sup} / {total_vagas_ef}", f"Faltam {total_vagas_ef - preenchidas_sup}")

aba1, aba2, aba3, aba4 = st.tabs([
    "📐 Cálculo Regimental (Art. 26)",
    "✍️ Preencher Comissões",
    "📊 Controle Geral & Alertas",
    "📄 Gerar PDF (1 por página)"
])

# ---------------------------------------------------------
# ABA 1: CÁLCULO REGIMENTAL (11 E 13 MEMBROS)
# ---------------------------------------------------------
with aba1:
    st.subheader("Simulação Oficial de Proporcionalidade (Art. 26 do Regimento Interno)")
    tamanho_sel = st.radio("Selecione o tamanho da Comissão:", [13, 11], horizontal=True)
    resultado = calcular_proporcionalidade_art26(tamanho_sel)

    st.info(
        f"**Quociente Partidário (§ 1º):** `94 / {tamanho_sel} = {resultado['quociente']}` | "
        f"**Mínimo de 1/4 do Quociente (§ 2º):** `{resultado['um_quarto_quociente']}` parlamentares | "
        f"**Vagas Garantidas:** `{resultado['total_garantidas']}` | "
        f"**Vagas para Acordo:** `{resultado['vagas_para_acordo']}`"
    )

    tabela_calc = []
    for bancada, info in resultado["detalhes"].items():
        tabela_calc.append({
            "Bancada / Federação": bancada,
            "Deputados": info["deputados"],
            "Vagas Garantidas": info["vagas_garantidas"],
            "Resto (Deputados)": info["resto_deputados"],
            "Apto ao Acordo (§ 2º)?": "✅ Sim" if info["apto_acordo"] else "❌ Não",
            "Critério": info["motivo_acordo"],
        })
    st.dataframe(tabela_calc, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# ABA 2: PREENCHIMENTO POR COMISSÃO
# ---------------------------------------------------------
with aba2:
    nomes_comissoes = [f"{c['id']} - {c['nome']} ({c['vagas']} vagas)" for c in st.session_state.comissoes]
    idx_com = st.selectbox("Selecione a Comissão para editar:", range(len(nomes_comissoes)), format_func=lambda i: nomes_comissoes[i])

    com_atual = st.session_state.comissoes[idx_com]
    calc_com = calcular_proporcionalidade_art26(com_atual["vagas"])
    todas_bancadas = [""] + list(calcular_tamanho_bancadas().keys())

    st.markdown(
        f"**Bancadas aptas ao acordo direto (§ 2º):** "
        f"`{', '.join(calc_com['aptos_acordo'])}` *(Demais bancadas podem ser indicadas por nomeação da Presidência — § 3º)*"
    )

    # Identifica deputados já alocados nesta comissão para evitar duplicidade
    ids_usados_nesta_comissao = set()
    for s in com_atual["slots_efetivos"] + com_atual["slots_suplentes"]:
        if s.get("deputado_id"):
            ids_usados_nesta_comissao.add(s["deputado_id"])

    st.divider()
    for i in range(com_atual["vagas"]):
        slot_ef = com_atual["slots_efetivos"][i]
        slot_sup = com_atual["slots_suplentes"][i]

        c1, c2, c3 = st.columns([1.4, 1.8, 1.8])

        with c1:
            if slot_ef["origem"] == "Proporcional":
                st.markdown(f"**Vaga {i+1}** *(Proporcional)*")
                st.success(slot_ef["bancada"])
            else:
                st.markdown(f"**Vaga {i+1}** *(Acordo / Presidência)*")
                bancada_atual = slot_ef.get("bancada", "")
                chave_pendente = f"pendente_{idx_com}_{i}"
                chave_select = f"bancada_{idx_com}_{i}"

                # Se houver uma seleção pendente de confirmação, mantém o valor pendente visível no selectbox
                valor_exibido = st.session_state.get(chave_pendente, bancada_atual)
                idx_b = todas_bancadas.index(valor_exibido) if valor_exibido in todas_bancadas else 0

                nova_bancada = st.selectbox(
                    f"Partido/Federação Vaga {i+1}",
                    todas_bancadas,
                    index=idx_b,
                    key=chave_select,
                    label_visibility="collapsed",
                )

                # Verifica mudança na seleção
                if nova_bancada != bancada_atual:
                    if nova_bancada == "" or nova_bancada in calc_com["aptos_acordo"]:
                        # Apto ao acordo ou limpeza de campo: salva imediatamente
                        st.session_state.pop(chave_pendente, None)
                        slot_ef["bancada"] = nova_bancada
                        slot_sup["bancada"] = nova_bancada
                        slot_ef["deputado_id"] = None
                        slot_sup["deputado_id"] = None
                        salvar_estado(st.session_state.comissoes)
                        st.rerun()
                    else:
                        # Não participa do acordo (resto < 1/4): pede confirmação
                        st.session_state[chave_pendente] = nova_bancada

                # Exibe caixa de confirmação caso haja bancada não apta aguardando aceite
                if chave_pendente in st.session_state:
                    bancada_cand = st.session_state[chave_pendente]
                    st.warning(
                        f"**{bancada_cand}**: Partido não participa do acordo (resto inferior a 1/4 do quociente). Deseja Continuar?"
                    )
                    col_sim, col_nao = st.columns(2)
                    if col_sim.button("Sim", key=f"sim_{idx_com}_{i}", use_container_width=True):
                        slot_ef["bancada"] = bancada_cand
                        slot_sup["bancada"] = bancada_cand
                        slot_ef["deputado_id"] = None
                        slot_sup["deputado_id"] = None
                        st.session_state.pop(chave_pendente, None)
                        salvar_estado(st.session_state.comissoes)
                        st.rerun()
                    if col_nao.button("Não", key=f"nao_{idx_com}_{i}", use_container_width=True):
                        st.session_state.pop(chave_pendente, None)
                        st.rerun()

        bancada_vaga = slot_ef.get("bancada", "")
        elegiveis = listar_deputados_da_bancada(bancada_vaga) if bancada_vaga else []

        # Seletor de Efetivo
        with c2:
            st.caption("Membro Efetivo")
            if not bancada_vaga:
                st.info("Defina o partido/federação")
            else:
                opcoes_ef = [None] + [
                    d["id"] for d in elegiveis
                    if d["id"] == slot_ef.get("deputado_id") or d["id"] not in ids_usados_nesta_comissao
                ]
                mapa_nomes = {None: "-- Selecione o Efetivo --"}
                for d in elegiveis:
                    mapa_nomes[d["id"]] = f"{d['nome']} ({d['partido']})"

                atual_ef = slot_ef.get("deputado_id")
                idx_ef = opcoes_ef.index(atual_ef) if atual_ef in opcoes_ef else 0
                escolhido_ef = st.selectbox(
                    f"Efetivo {i+1}",
                    opcoes_ef,
                    index=idx_ef,
                    format_func=lambda x: mapa_nomes[x],
                    key=f"ef_{idx_com}_{i}",
                    label_visibility="collapsed",
                )
                if escolhido_ef != atual_ef:
                    slot_ef["deputado_id"] = escolhido_ef
                    salvar_estado(st.session_state.comissoes)
                    st.rerun()

        # Seletor de Suplente
        with c3:
            st.caption("Membro Suplente")
            if not bancada_vaga:
                st.info("Defina o partido/federação")
            else:
                opcoes_sup = [None] + [
                    d["id"] for d in elegiveis
                    if d["id"] == slot_sup.get("deputado_id") or d["id"] not in ids_usados_nesta_comissao
                ]
                mapa_nomes_sup = {None: "-- Selecione o Suplente --"}
                for d in elegiveis:
                    mapa_nomes_sup[d["id"]] = f"{d['nome']} ({d['partido']})"

                atual_sup = slot_sup.get("deputado_id")
                idx_sup = opcoes_sup.index(atual_sup) if atual_sup in opcoes_sup else 0
                escolhido_sup = st.selectbox(
                    f"Suplente {i+1}",
                    opcoes_sup,
                    index=idx_sup,
                    format_func=lambda x: mapa_nomes_sup[x],
                    key=f"sup_{idx_com}_{i}",
                    label_visibility="collapsed",
                )
                if escolhido_sup != atual_sup:
                    slot_sup["deputado_id"] = escolhido_sup
                    salvar_estado(st.session_state.comissoes)
                    st.rerun()

# ---------------------------------------------------------
# ABA 3: CONTROLE GERAL E ALERTAS
# ---------------------------------------------------------
with aba3:
    col_esq, col_dir = st.columns([1, 1.4])

    with col_esq:
        st.subheader("⚠️ Alerta de Vagas Faltantes")
        alertas = []
        for c in st.session_state.comissoes:
            faltam_ef = sum(1 for s in c["slots_efetivos"] if not s.get("deputado_id"))
            faltam_sup = sum(1 for s in c["slots_suplentes"] if not s.get("deputado_id"))
            sem_partido = sum(1 for s in c["slots_efetivos"] if not s.get("bancada"))
            alertas.append({
                "Comissão": f"{c['id']} - {c['nome'][:32]}...",
                "Sem Partido": sem_partido,
                "Faltam Efetivos": faltam_ef,
                "Faltam Suplentes": faltam_sup,
                "Status": "✅ Completa" if (faltam_ef == 0 and faltam_sup == 0) else "⏳ Pendente",
            })
        st.dataframe(alertas, use_container_width=True, hide_index=True)

    with col_dir:
        st.subheader("👤 Ocupação por Parlamentar (94 Deputados)")
        filtro_bancada = st.selectbox("Filtrar por Bancada / Federação:", ["Todas"] + list(calcular_tamanho_bancadas().keys()))

        mapa_ocupacao = {d["id"]: {"efetivo": [], "suplente": []} for d in DEPUTADOS}
        for c in st.session_state.comissoes:
            for s in c["slots_efetivos"]:
                if s.get("deputado_id"):
                    mapa_ocupacao[s["deputado_id"]]["efetivo"].append(c["id"])
            for s in c["slots_suplentes"]:
                if s.get("deputado_id"):
                    mapa_ocupacao[s["deputado_id"]]["suplente"].append(c["id"])

        relatorio_deps = []
        for d in DEPUTADOS:
            if filtro_bancada != "Todas" and d["bancada"] != filtro_bancada:
                continue
            efs = mapa_ocupacao[d["id"]]["efetivo"]
            sups = mapa_ocupacao[d["id"]]["suplente"]
            relatorio_deps.append({
                "Deputado(a)": d["nome"],
                "Partido": d["partido"],
                "Bancada": d["bancada"],
                "Qtd Efetivo": len(efs),
                "Qtd Suplente": len(sups),
                "Total": len(efs) + len(sups),
                "Comissões (Efetivo)": ", ".join(efs) if efs else "-",
                "Comissões (Suplente)": ", ".join(sups) if sups else "-",
            })

        relatorio_deps.sort(key=lambda x: (-x["Total"], x["Deputado(a)"]))
        st.dataframe(relatorio_deps, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# ABA 4: EXPORTAÇÃO PARA PDF (1 COMISSÃO POR PÁGINA)
# ---------------------------------------------------------
with aba4:
    st.subheader("Exportação Oficial das 21 Comissões")
    st.write("O arquivo gerado conterá **exatamente 21 páginas** (1 comissão permanente por página), indicando os membros efetivos, suplentes, seus respectivos partidos e eventuais vagas ainda em aberto.")

    pdf_bytes = gerar_pdf_comissoes(st.session_state.comissoes)
    st.download_button(
        label="📥 Baixar PDF das Comissões (21 páginas)",
        data=pdf_bytes,
        file_name="composicao_comissoes_alesp.pdf",
        mime="application/pdf",
        type="primary",
    )