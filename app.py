import json
import os
import streamlit as st
from data import DEPUTADOS, COMISSOES_PERMANENTES, calcular_tamanho_bancadas
from engine import calcular_proporcionalidade_art26, listar_deputados_da_bancada
from pdf_generator import gerar_pdf_comissoes

ARQUIVO_ESTADO = "estado_comissoes.json"
MAPA_DEPUTADOS = {d["id"]: d for d in DEPUTADOS}
MAPA_COMISSOES = {c["id"]: c for c in COMISSOES_PERMANENTES}

st.set_page_config(page_title="Comissões Permanentes - ALESP", layout="wide")


def criar_estado_inicial():
    comissoes = []
    for com in COMISSOES_PERMANENTES:
        calc = calcular_proporcionalidade_art26(com["vagas"])
        slots_ef = []
        slots_sup = []

        # Preenche primeiro as vagas garantidas pelo quociente partidário
        for bancada, qtd in calc["vagas_garantidas"].items():
            for _ in range(qtd):
                slots_ef.append({"bancada": bancada, "origem": "Proporcional", "deputado_id": None})
                slots_sup.append({"bancada": bancada, "origem": "Proporcional", "deputado_id": None})

        # Adiciona as vagas remanescentes (Acordo / Presidência - § 2º e § 3º)
        for _ in range(calc["vagas_para_acordo"]):
            slots_ef.append({"bancada": "", "origem": "Acordo", "deputado_id": None})
            slots_sup.append({"bancada": "", "origem": "Acordo", "deputado_id": None})

        comissoes.append({
            "id": com["id"],
            "sigla": com["sigla"],
            "nome": com["nome"],
            "vagas": com["vagas"],
            "slots_efetivos": slots_ef,
            "slots_suplentes": slots_sup,
        })

    return {
        "comissoes": comissoes,
        "indicacoes": [],
    }


def carregar_estado():
    if os.path.exists(ARQUIVO_ESTADO):
        with open(ARQUIVO_ESTADO, "r", encoding="utf-8") as f:
            dados = json.load(f)
            if isinstance(dados, list):
                # Migração caso o JSON antigo não tenha a sigla salva
                novo_comissoes = []
                for idx, c in enumerate(dados):
                    sigla_original = COMISSOES_PERMANENTES[idx]["sigla"] if idx < len(COMISSOES_PERMANENTES) else c["id"]
                    c["sigla"] = sigla_original
                    novo_comissoes.append(c)
                return {"comissoes": novo_comissoes, "indicacoes": []}
            if "indicacoes" not in dados:
                dados["indicacoes"] = []
            # Garante que toda comissão carregada possui a sigla
            for c in dados["comissoes"]:
                if "sigla" not in c:
                    match_comp = MAPA_COMISSOES.get(c["id"])
                    c["sigla"] = match_comp["sigla"] if match_comp else c["id"]
            return dados
    return criar_estado_inicial()


def salvar_estado(dados):
    with open(ARQUIVO_ESTADO, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


if "dados" not in st.session_state:
    st.session_state.dados = carregar_estado()

comissoes_estado = st.session_state.dados["comissoes"]
indicacoes_estado = st.session_state.dados["indicacoes"]

st.title("🏛️ Distribuição de Comissões Permanentes — ALESP")

# Indicador Global no Topo
total_vagas_ef = sum(c["vagas"] for c in comissoes_estado)
preenchidas_ef = sum(
    1 for c in comissoes_estado for s in c["slots_efetivos"] if s.get("deputado_id")
)
preenchidas_sup = sum(
    1 for c in comissoes_estado for s in c["slots_suplentes"] if s.get("deputado_id")
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Comissões Permanentes", "21 (94 Deputados)")
col2.metric("Efetivos Preenchidos", f"{preenchidas_ef} / {total_vagas_ef}", f"Faltam {total_vagas_ef - preenchidas_ef}")
col3.metric("Suplentes Preenchidos", f"{preenchidas_sup} / {total_vagas_ef}", f"Faltam {total_vagas_ef - preenchidas_sup}")
col4.metric("Pedidos de Lideranças", f"{len(indicacoes_estado)} registrados")

aba1, aba_lid, aba2, aba3, aba4 = st.tabs([
    "📐 Cálculo Regimental (Art. 26)",
    "📋 Indicação das Lideranças",
    "✍️ Preencher Comissões",
    "📊 Controle Geral & Alertas",
    "📄 Gerar PDF & Backup"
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
        f"**Vagas para Acordo/Presidência:** `{resultado['vagas_para_acordo']}`"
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
# ABA 2: INDICAÇÃO DAS LIDERANÇAS
# ---------------------------------------------------------
with aba_lid:
    st.subheader("Solicitações e Indicações das Lideranças Partidárias")
    st.caption(
        "Registre aqui os pedidos feitos pelos líderes de partido/federação para cada comissão. "
        "Eles aparecerão automaticamente como sugestão na aba 'Preencher Comissões'."
    )

    bancadas_disponiveis = list(calcular_tamanho_bancadas().keys())

    with st.container(border=True):
        c_b, c_c, c_t = st.columns([1.3, 1.8, 1])
        with c_b:
            bancada_ped = st.selectbox("1. Partido / Federação:", bancadas_disponiveis, key="lid_bancada")
        with c_c:
            opcoes_com = [c["id"] for c in COMISSOES_PERMANENTES]
            com_ped_id = st.selectbox(
                "2. Comissão Solicitada:",
                opcoes_com,
                format_func=lambda cid: f"{MAPA_COMISSOES[cid]['sigla']} - {MAPA_COMISSOES[cid]['nome']}",
                key="lid_comissao",
            )
        with c_t:
            tipo_ped = st.selectbox("3. Tipo de Vaga:", ["Efetivo", "Suplente", "Indiferente"], key="lid_tipo")

        deps_bancada = listar_deputados_da_bancada(bancada_ped)
        mapa_deps_bancada = {d["id"]: f"{d['nome']} ({d['partido']})" for d in deps_bancada}

        c_d, c_obs, c_btn = st.columns([2, 1.5, 0.8])
        with c_d:
            deps_selecionados = st.multiselect(
                "4. Deputado(s) Indicado(s):",
                options=list(mapa_deps_bancada.keys()),
                format_func=lambda did: mapa_deps_bancada[did],
                placeholder="Selecione um ou mais deputados...",
                key="lid_deps",
            )
        with c_obs:
            obs_ped = st.text_input("Observação / Prioridade (opcional):", placeholder="Ex: 1ª opção do líder", key="lid_obs")
        with c_btn:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("➕ Adicionar", type="primary", use_container_width=True):
                if not deps_selecionados:
                    st.error("Selecione pelo menos um deputado.")
                else:
                    for did in deps_selecionados:
                        indicacoes_estado.append({
                            "bancada": bancada_ped,
                            "comissao_id": com_ped_id,
                            "tipo": tipo_ped,
                            "deputado_id": did,
                            "obs": obs_ped.strip(),
                        })
                    salvar_estado(st.session_state.dados)
                    st.rerun()

    st.divider()
    st.markdown("### Pedidos Registrados")

    if not indicacoes_estado:
        st.info("Nenhuma indicação de liderança cadastrada ainda.")
    else:
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            filtro_lid_b = st.selectbox("Filtrar por Partido/Federação:", ["Todos"] + bancadas_disponiveis, key="f_lid_b")
        with col_f2:
            filtro_lid_c = st.selectbox(
                "Filtrar por Comissão:",
                ["Todas"] + [c["id"] for c in COMISSOES_PERMANENTES],
                format_func=lambda x: "Todas" if x == "Todas" else f"{MAPA_COMISSOES[x]['sigla']} - {MAPA_COMISSOES[x]['nome']}",
                key="f_lid_c",
            )

        for idx_ind, item in enumerate(indicacoes_estado):
            if filtro_lid_b != "Todos" and item["bancada"] != filtro_lid_b:
                continue
            if filtro_lid_c != "Todas" and item["comissao_id"] != filtro_lid_c:
                continue

            dep_info = MAPA_DEPUTADOS.get(item["deputado_id"], {"nome": "Desconhecido", "partido": "?"})
            com_info = MAPA_COMISSOES.get(item["comissao_id"], {"sigla": "", "nome": ""})

            r1, r2, r3, r4, r5 = st.columns([1.2, 2, 1.5, 1.2, 0.5])
            r1.write(f"**{item['bancada']}**")
            r2.write(f"**{com_info['sigla']}** - {com_info['nome']}")
            r3.write(f"👤 {dep_info['nome']} ({dep_info['partido']})")
            obs_txt = f" — _{item['obs']}_" if item.get("obs") else ""
            r4.write(f"Vaga: **{item['tipo']}**{obs_txt}")
            if r5.button("🗑️", key=f"del_ind_{idx_ind}", help="Remover indicação"):
                indicacoes_estado.pop(idx_ind)
                salvar_estado(st.session_state.dados)
                st.rerun()

# ---------------------------------------------------------
# ABA 3: PREENCHIMENTO POR COMISSÃO
# ---------------------------------------------------------
with aba2:
    nomes_comissoes = [f"{c['sigla']} - {c['nome']} ({c['vagas']} vagas)" for c in comissoes_estado]
    idx_com = st.selectbox("Selecione a Comissão para editar:", range(len(nomes_comissoes)), format_func=lambda i: nomes_comissoes[i])

    com_atual = comissoes_estado[idx_com]
    calc_com = calcular_proporcionalidade_art26(com_atual["vagas"])
    todas_bancadas = [""] + list(calcular_tamanho_bancadas().keys())

    indicacoes_desta_comissao = [
        ind for ind in indicacoes_estado if ind["comissao_id"] == com_atual["id"]
    ]

    st.markdown(
        f"**Bancadas aptas ao acordo direto (§ 2º):** "
        f"`{', '.join(calc_com['aptos_acordo'])}` *(Demais bancadas podem ser indicadas por nomeação da Presidência — § 3º)*"
    )

    if indicacoes_desta_comissao:
        resumo_pedidos = []
        for ind in indicacoes_desta_comissao:
            d = MAPA_DEPUTADOS[ind["deputado_id"]]
            resumo_pedidos.append(f"**{ind['bancada']}**: {d['nome']} ({ind['tipo']})")
        st.info("📋 **Resumo de pedidos para esta comissão:** " + " | ".join(resumo_pedidos))

    ids_usados_nesta_comissao = set()
    for s in com_atual["slots_efetivos"] + com_atual["slots_suplentes"]:
        if s.get("deputado_id"):
            ids_usados_nesta_comissao.add(s["deputado_id"])

    st.divider()
    for i in range(com_atual["vagas"]):
        slot_ef = com_atual["slots_efetivos"][i]
        slot_sup = com_atual["slots_suplentes"][i]

        c1, c2, c3, c4 = st.columns([1.3, 1.6, 1.6, 1.6])

        with c1:
            if slot_ef["origem"] == "Proporcional":
                st.markdown(f"**Vaga {i+1}** *(Proporcional)*")
                st.success(slot_ef["bancada"])
            else:
                st.markdown(f"**Vaga {i+1}** *(Acordo / Presidência)*")
                bancada_atual = slot_ef.get("bancada", "")
                chave_pendente = f"pendente_{idx_com}_{i}"
                chave_select = f"bancada_{idx_com}_{i}"

                valor_exibido = st.session_state.get(chave_pendente, bancada_atual)
                idx_b = todas_bancadas.index(valor_exibido) if valor_exibido in todas_bancadas else 0

                nova_bancada = st.selectbox(
                    f"Partido/Federação Vaga {i+1}",
                    todas_bancadas,
                    index=idx_b,
                    key=chave_select,
                    label_visibility="collapsed",
                )

                if nova_bancada != bancada_atual:
                    if nova_bancada == "" or nova_bancada in calc_com["aptos_acordo"]:
                        st.session_state.pop(chave_pendente, None)
                        slot_ef["bancada"] = nova_bancada
                        slot_sup["bancada"] = nova_bancada
                        slot_ef["deputado_id"] = None
                        slot_sup["deputado_id"] = None
                        salvar_estado(st.session_state.dados)
                        st.rerun()
                    else:
                        st.session_state[chave_pendente] = nova_bancada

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
                        salvar_estado(st.session_state.dados)
                        st.rerun()
                    if col_nao.button("Não", key=f"nao_{idx_com}_{i}", use_container_width=True):
                        st.session_state.pop(chave_pendente, None)
                        st.rerun()

        bancada_vaga = slot_ef.get("bancada", "")
        elegiveis = listar_deputados_da_bancada(bancada_vaga) if bancada_vaga else []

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
                    salvar_estado(st.session_state.dados)
                    st.rerun()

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
                    salvar_estado(st.session_state.dados)
                    st.rerun()

        with c4:
            st.caption("📌 Sugestão da Liderança")
            if not bancada_vaga:
                bancadas_pediram = sorted(set(ind["bancada"] for ind in indicacoes_desta_comissao))
                if bancadas_pediram:
                    st.caption(f"Pedidos na comissão: {', '.join(bancadas_pediram)}")
                else:
                    st.caption("—")
            else:
                sugestoes_bancada = [
                    ind for ind in indicacoes_desta_comissao if ind["bancada"] == bancada_vaga
                ]
                if not sugestoes_bancada:
                    st.caption("Sem pedido registrado")
                else:
                    for sug in sugestoes_bancada:
                        dep_sug = MAPA_DEPUTADOS[sug["deputado_id"]]
                        ja_atendido = (
                            slot_ef.get("deputado_id") == sug["deputado_id"]
                            or slot_sup.get("deputado_id") == sug["deputado_id"]
                        )
                        icone = "✅" if ja_atendido else "🔹"
                        obs_sug = f" ({sug['obs']})" if sug.get("obs") else ""
                        st.markdown(f"{icone} **{sug['tipo']}:** {dep_sug['nome']}{obs_sug}")

# ---------------------------------------------------------
# ABA 4: CONTROLE GERAL E ALERTAS (COM AS SIGLAS)
# ---------------------------------------------------------
with aba3:
    col_esq, col_dir = st.columns([1, 1.4])

    with col_esq:
        st.subheader("⚠️ Alerta de Vagas Faltantes")
        alertas = []
        for c in comissoes_estado:
            faltam_ef = sum(1 for s in c["slots_efetivos"] if not s.get("deputado_id"))
            faltam_sup = sum(1 for s in c["slots_suplentes"] if not s.get("deputado_id"))
            sem_partido = sum(1 for s in c["slots_efetivos"] if not s.get("bancada"))
            alertas.append({
                "Comissão": f"{c['sigla']} - {c['nome'][:30]}...",
                "Sem Partido": sem_partido,
                "Faltam Efetivos": faltam_ef,
                "Faltam Suplentes": faltam_sup,
                "Status": "✅ Completa" if (faltam_ef == 0 and faltam_sup == 0) else "⏳ Pendente",
            })
        st.dataframe(alertas, use_container_width=True, hide_index=True)

    with col_dir:
        st.subheader("👤 Ocupação por Parlamentar (94 Deputados)")
        filtro_bancada = st.selectbox("Filtrar por Bancada / Federação:", ["Todas"] + list(calcular_tamanho_bancadas().keys()))

        # Mapeia ID da comissão para a respectiva sigla
        mapa_id_para_sigla = {c["id"]: c["sigla"] for c in comissoes_estado}

        mapa_ocupacao = {d["id"]: {"efetivo": [], "suplente": []} for d in DEPUTADOS}
        for c in comissoes_estado:
            sigla_com = c["sigla"]
            for s in c["slots_efetivos"]:
                if s.get("deputado_id"):
                    mapa_ocupacao[s["deputado_id"]]["efetivo"].append(sigla_com)
            for s in c["slots_suplentes"]:
                if s.get("deputado_id"):
                    mapa_ocupacao[s["deputado_id"]]["suplente"].append(sigla_com)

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
# ABA 5: EXPORTAÇÃO PARA PDF & BACKUP DE SEGURANÇA
# ---------------------------------------------------------
with aba4:
    st.subheader("Exportação Oficial das 21 Comissões")
    st.write("O arquivo gerado conterá **exatamente 21 páginas** (1 comissão permanente por página), indicando os membros efetivos, suplentes e seus respectivos partidos.")

    pdf_bytes = gerar_pdf_comissoes(comissoes_estado)
    st.download_button(
        label="📥 Baixar PDF das Comissões (21 páginas)",
        data=pdf_bytes,
        file_name="composicao_comissoes_alesp.pdf",
        mime="application/pdf",
        type="primary",
    )

    st.divider()
    st.subheader("💾 Backup dos Dados (Recomendado para uso na Nuvem)")
    st.caption(
        "Como o servidor gratuito do Streamlit Cloud pode reiniciar após inatividade, "
        "baixe o arquivo de backup ao final do trabalho e restaure-o aqui quando voltar."
    )

    col_b1, col_b2 = st.columns(2)
    with col_b1:
        json_backup = json.dumps(st.session_state.dados, ensure_ascii=False, indent=2)
        st.download_button(
            label="⬇️ Baixar Backup (.json)",
            data=json_backup,
            file_name="backup_comissoes_alesp.json",
            mime="application/json",
        )
    with col_b2:
        arquivo_upload = st.file_uploader("⬆️ Restaurar Backup (.json)", type=["json"])
        if arquivo_upload is not None:
            dados_restaurados = json.load(arquivo_upload)
            if isinstance(dados_restaurados, list):
                dados_restaurados = {"comissoes": dados_restaurados, "indicacoes": []}
            st.session_state.dados = dados_restaurados
            salvar_estado(st.session_state.dados)
            st.success("Backup restaurado com sucesso!")
            st.rerun()
