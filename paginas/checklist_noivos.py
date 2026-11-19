import streamlit as st
import pandas as pd
import random
import string
import shared

evento_atual = shared.get_evento_atual()
if not evento_atual:
    st.info("Por favor, selecione ou acesse um evento válido.")
    st.stop()

is_admin = st.session_state.tipo_usuario == "admin"

st.markdown(f"### Checklist Noivos — {evento_atual['noivos']}")

if is_admin:
    sub_checklist_noivos = st.radio("Seção", ["📊 Acompanhar Checklist", "⚙️ Gerenciar Tarefas"], horizontal=True, label_visibility="collapsed", key="sub_ck_noivos")
else:
    sub_checklist_noivos = "📊 Acompanhar Checklist"
    
checklist_noivos_items = shared.get_checklist_noivos(evento_atual)

if sub_checklist_noivos == "📊 Acompanhar Checklist":
    grupos = {}
    for item in checklist_noivos_items:
        grupos.setdefault(item["grupo"], []).append(item)

    states = {}
    for grupo, itens in grupos.items():
        feitos_g = sum(1 for i in itens if i["feito"])
        all_done = feitos_g == len(itens)
        label    = f"{'✅' if all_done else '📋'}  {grupo}  —  {feitos_g}/{len(itens)} concluídos"

        with st.expander(label, expanded=not all_done):
            for item in itens:
                val = item["feito"]
                if is_admin or st.session_state.tipo_usuario == "cliente":
                    key_name = f"ck_noivos_{st.session_state.evento_id}_{item['id']}"
                    states[item["id"]] = st.checkbox(
                        item["tarefa"],
                        value=val,
                        key=key_name,
                        on_change=shared.toggle_checklist_item,
                        args=(st.session_state.evento_id, item["id"], key_name, "noivos")
                    )
                else:
                    states[item["id"]] = val
                    icone = "✅" if val else "⬜"
                    st.markdown(f"{icone} &nbsp; {item['tarefa']}")

    total_ck  = len(checklist_noivos_items)
    feitos_ck = sum(1 for i in checklist_noivos_items if i["feito"])
    st.write("")
    st.progress(feitos_ck / total_ck if total_ck else 0)
    st.markdown(f"**{feitos_ck} de {total_ck} tarefas concluídas**")

    if is_admin or st.session_state.tipo_usuario == "cliente":
        st.caption("✨ As alterações no checklist são salvas automaticamente.")
            
else:
    st.markdown("#### ⚙️ Gerenciar Tarefas")
    st.markdown("Adicione novas tarefas, exclua ou altere as categorias do checklist dos noivos.")
    
    df_ck_tasks = pd.DataFrame(checklist_noivos_items)
    if df_ck_tasks.empty:
        df_ck_tasks = pd.DataFrame(columns=["id", "grupo", "tarefa", "feito"])
    else:
        df_ck_tasks["grupo"] = df_ck_tasks["grupo"].fillna("").astype(str)
        df_ck_tasks["tarefa"] = df_ck_tasks["tarefa"].fillna("").astype(str)
        df_ck_tasks["feito"] = df_ck_tasks["feito"].fillna(False).astype(bool)

    df_ck_edit = st.data_editor(
        df_ck_tasks,
        column_config={
            "grupo": st.column_config.SelectboxColumn(
                "Grupo / Período",
                options=[
                    "12 meses antes", "9 meses antes", "6 meses antes",
                    "3 meses antes", "2 meses antes", "1 mês antes",
                    "1 semana antes", "No dia", "Pós-evento"
                ],
                required=True,
                width="medium"
            ),
            "tarefa": st.column_config.TextColumn("Tarefa / Descrição", required=True, width="large"),
            "feito": st.column_config.CheckboxColumn("Concluído", width="small")
        },
        column_order=["grupo", "tarefa", "feito"],
        hide_index=True,
        use_container_width=True,
        num_rows="dynamic",
        key=f"df_ck_noivos_editor_{st.session_state.evento_id}"
    )

    df_ck_edit_norm = df_ck_edit.copy()
    if not df_ck_edit_norm.empty:
        df_ck_edit_norm["grupo"] = df_ck_edit_norm["grupo"].fillna("").astype(str)
        df_ck_edit_norm["tarefa"] = df_ck_edit_norm["tarefa"].fillna("").astype(str)
        df_ck_edit_norm["feito"] = df_ck_edit_norm["feito"].fillna(False).astype(bool)

    if not df_ck_edit_norm.equals(df_ck_tasks):
        new_tasks = []
        for i, row in df_ck_edit_norm.iterrows():
            row_dict = row.to_dict()
            if not row_dict.get("id") or pd.isna(row_dict.get("id")) or str(row_dict.get("id")).strip() == "":
                row_dict["id"] = "cn_" + "".join(random.choices(string.digits, k=6))
            row_dict["grupo"] = str(row_dict.get("grupo") or "").strip()
            row_dict["tarefa"] = str(row_dict.get("tarefa") or "").strip()
            row_dict["feito"] = bool(row_dict.get("feito", False))
            new_tasks.append(row_dict)
            
        evento_atual["checklist_noivos"] = new_tasks
        shared.salvar_dados(st.session_state.dados)
        st.toast("Checklist Noivos atualizado!", icon="⚙️")
        st.rerun()
        
    st.caption("✨ As alterações nas tarefas são salvas automaticamente.")
