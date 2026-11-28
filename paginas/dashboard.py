import html
import streamlit as st
import pandas as pd
import shared

evento_atual = shared.get_evento_atual()
if not evento_atual:
    st.info("Por favor, selecione ou acesse um evento válido.")
    st.stop()

is_admin = st.session_state.get("tipo_usuario") == "admin"

c_dash_title, c_dash_btn = st.columns([4.2, 1.4])
with c_dash_title:
    st.markdown(f"### Dashboard — {evento_atual['noivos']} &nbsp;·&nbsp; {shared.ICON_CALENDARIO}{evento_atual['data']}", unsafe_allow_html=True)

if is_admin:
    with c_dash_btn:
        with st.popover("✏️ Editar Título", use_container_width=True):
            st.markdown("**Editar Título e Data do Evento**")
            with st.form(f"form_dash_edit_ev_{st.session_state.evento_id}"):
                dash_nome = st.text_input("Título / Noivos", value=evento_atual.get("noivos", ""))
                dash_data = st.text_input("Data", value=evento_atual.get("data", ""), placeholder="DD/MM/AAAA")
                if st.form_submit_button("💾 Salvar", type="primary", use_container_width=True):
                    if dash_nome.strip():
                        evento_atual["noivos"] = dash_nome.strip()
                        if dash_data.strip():
                            data_limpa = "".join(filter(str.isdigit, dash_data))
                            if len(data_limpa) == 8:
                                dash_data = f"{data_limpa[:2]}/{data_limpa[2:4]}/{data_limpa[4:]}"
                            elif len(data_limpa) == 6:
                                dash_data = f"{data_limpa[:2]}/{data_limpa[2:4]}/20{data_limpa[4:]}"
                            evento_atual["data"] = dash_data.strip()
                        shared.salvar_dados(st.session_state.dados)
                        st.toast("✅ Título do evento atualizado com sucesso!", icon="🎉")
                        st.rerun()
                    else:
                        st.warning("O título não pode ficar vazio.")

# 📦 Aviso de evento arquivado
evento_arquivado = shared.evento_esta_arquivado(evento_atual)
if evento_arquivado:
    if is_admin:
        c_arq_msg, c_arq_btn = st.columns([4.2, 1.4])
        with c_arq_msg:
            st.warning("📦 **Este evento está arquivado.**")
        with c_arq_btn:
            if st.button("♻️ Desarquivar", key="dash_btn_desarquivar", use_container_width=True):
                evento_atual["arquivado"] = False
                shared.salvar_dados(st.session_state.dados)
                st.toast("♻️ Evento restaurado para os eventos ativos!", icon="✅")
                st.rerun()
    else:
        st.info("📦 **Este evento está arquivado para consulta.**")

# ⏳ Contagem Regressiva
dias = shared.calcular_dias_restantes_evento(evento_atual)
if dias is not None:
    if dias > 0:
        st.info(f"💍 **Faltam {dias} dias para o grande dia! ({evento_atual['data']})**")
    elif dias == 0:
        st.success(f"🎉 **É hoje! O grande dia chegou! 💍**")
    else:
        if is_admin and not evento_arquivado:
            c_pass_msg, c_pass_btn = st.columns([4.2, 1.4])
            with c_pass_msg:
                st.success(f"✨ **O casamento aconteceu em {evento_atual['data']}! 🎉**")
            with c_pass_btn:
                if st.button("📦 Arquivar Evento", key="dash_btn_arquivar", use_container_width=True):
                    evento_atual["arquivado"] = True
                    shared.salvar_dados(st.session_state.dados)
                    ativos_restantes = shared.ordenar_eventos_por_proximidade(
                        st.session_state.dados.get("eventos", {}), incluir_arquivados=False
                    )
                    if ativos_restantes:
                        st.session_state.sel_ev = ativos_restantes[0]
                        st.session_state.evento_id = ativos_restantes[0]
                        st.session_state.pop("sb_ev", None)
                    st.toast("📦 Evento arquivado com sucesso!", icon="📦")
                    st.rerun()
        else:
            st.success(f"✨ **O casamento aconteceu em {evento_atual['data']}! 🎉**")
else:
    st.warning(f"Data do evento cadastrada: **{evento_atual['data']}** (insira no formato DD/MM/AAAA para habilitar contagem)")

fornecedores_lista = evento_atual.get("fornecedores", [])
if not fornecedores_lista:
    st.info("Nenhum fornecedor cadastrado neste evento ainda.")
    st.stop()

df_f  = pd.DataFrame(fornecedores_lista)
df_f["VALOR CONTRATO"] = pd.to_numeric(df_f.get("VALOR CONTRATO", 0.0), errors="coerce").fillna(0.0)
total = len(df_f)

contratados = int((df_f["STATUS"] == "CONTRATADO").sum())
nao_havera  = int((df_f["STATUS"] == "Não haverá").sum())
em_negoc    = int(df_f["STATUS"].isin([
    "Dados enviados", "Contrato recebido",
    "Análise concluída / liberado para assinatura",
    "Aguardando assinatura do CONTRATADO",
]).sum())
orcando     = int((df_f["STATUS"] == "Orçando").sum())
ativos      = total - nao_havera

# Métricas Financeiras
total_orcado = float(df_f["VALOR CONTRATO"].sum())
pago_contratado = float(df_f[df_f["STATUS"] == "CONTRATADO"]["VALOR CONTRATO"].sum())
valor_negociacao = float(df_f[df_f["STATUS"].isin([
    "Dados enviados", "Contrato recebido",
    "Análise concluída / liberado para assinatura",
    "Aguardando assinatura do CONTRATADO",
])]["VALOR CONTRATO"].sum())

st.markdown("#### 💰 Painel Financeiro & Contratações")
c_fin1, c_fin2, c_fin3, c_fin4 = st.columns(4)
c_fin1.metric("Orçamento Total (Preenchido)", f"R$ {total_orcado:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
c_fin2.metric("✅ Total Contratado (Fechado)", f"R$ {pago_contratado:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
c_fin3.metric("🔄 Em Negociação", f"R$ {valor_negociacao:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
c_fin4.metric("📊 Setores Ativos", f"{contratados} de {ativos}")

# Progresso Geral
st.write("")
pct_geral = contratados / ativos if ativos > 0 else 0
st.markdown(f"**Progresso de contratação:** {contratados} de {ativos} setores ativos  **({pct_geral:.0%})**")
st.progress(pct_geral)

# Gráficos
st.write("")
cg1, cg2 = st.columns(2)
with cg1:
    st.markdown("##### 📊 Quantidade por Status")
    df_status_counts = df_f["STATUS"].value_counts().reset_index()
    df_status_counts.columns = ["Status", "Quantidade"]
    st.bar_chart(df_status_counts.set_index("Status"), height=250)
    
with cg2:
    st.markdown("##### 💸 Maiores Contratos (R$)")
    df_money = df_f[df_f["VALOR CONTRATO"] > 0][["SETOR", "VALOR CONTRATO"]].sort_values(by="VALOR CONTRATO", ascending=False).head(8)
    if not df_money.empty:
        st.bar_chart(df_money.set_index("SETOR"), height=250)
    else:
        st.info("Preencha a coluna 'Valor Contrato' na aba Fornecedores para ver a distribuição financeira.")

# Status por etapa (barras de progresso)
st.write("")
with st.expander("🔍 Ver Acompanhamento Detalhado por Etapa"):
    for opt in shared.STATUS_OPCOES:
        qtd  = int((df_f["STATUS"] == opt).sum())
        pct_s = (qtd / total * 100) if total > 0 else 0
        cor  = shared.STATUS_CORES[opt]
        st.markdown(f"""
        <div style='margin-bottom:10px;'>
            <div style='display:flex; justify-content:space-between; margin-bottom:3px;'>
                <small style='font-weight:600;'>{opt}</small>
                <small style='opacity:0.6;'>{qtd} setor(es)</small>
            </div>
            <div style='background:rgba(100,116,139,0.2); height:10px; border-radius:5px; overflow:hidden;'>
                <div style='background:{cor}; width:{pct_s:.1f}%; height:100%; transition:width .3s;'></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# Lista de urgências
df_urgente = df_f[df_f["STATUS"] == "Orçando"]
if not df_urgente.empty:
    st.write("")
    st.markdown(f"#### ⚠️ Atenção — {len(df_urgente)} setor(es) ainda sem fornecedor definido")
    for _, row in df_urgente.iterrows():
        emp_val = str(row["EMPRESA"]) if pd.notna(row["EMPRESA"]) and row["EMPRESA"] is not None else ""
        emp = emp_val.strip() if emp_val.strip() else "Empresa não definida"
        st.markdown(
            f"<div class='alert-row'>🔴 <b>{html.escape(str(row['SETOR']))}</b> — {html.escape(emp)}</div>",
            unsafe_allow_html=True,
        )
