import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import json
import os
import io
import re
import random
import string
import secrets
import base64
import copy
import hashlib
import html
from datetime import datetime
from PIL import Image, ImageOps
from supabase import create_client, Client

# ═══════════════════════════════════════════════════════════════════════════════
# CONSTANTES
# ═══════════════════════════════════════════════════════════════════════════════
DB_FILE = "eventos_db.json"

# Ícone de calendário limpo e vetorial (sem numerais que causem confusão em telas móveis)
ICON_CALENDARIO = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" '
    'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
    'style="vertical-align: -2px; display: inline-block; margin-right: 4px;">'
    '<rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect>'
    '<line x1="16" y1="2" x2="16" y2="6"></line>'
    '<line x1="8" y1="2" x2="8" y2="6"></line>'
    '<line x1="3" y1="10" x2="21" y2="10"></line>'
    '</svg>'
)

SETORES_PADRAO = [
    "Ambulância",
    "Banda principal",
    "Bolo fake / maquete do bolo",
    "Brinquedos Espaço Kids",
    "Buffet",
    "Cabine de fotos",
    "Carro da noiva",
    "Celebrante",
    "Cerimonial",
    "Comida Japonesa",
    "Decoração",
    "Dia da noiva",
    "Dia do noivo",
    "Disk Bebidas",
    "DJ",
    "Doces 01",
    "Doces 02",
    "Fotógrafo",
    "Gerador de energia",
    "Hotel Noite de Núpcias",
    "Igreja / local da cerimônia",
    "Iluminação cênica",
    "Instrumento extra",
    "Lembranças (bem casados??)",
    "Limpeza / Vassourinha de ouro",
    "Luz / Som / Pista de dança",
    "Músicos cerimônia religiosa",
    "Recreação Infantil",
    "Salão de festas / sítio",
    "Segurança",
    "Sobremesa",
    "Tenda / palco / tablado",
    "Vans",
]

STATUS_OPCOES = [
    "Orçando", "Dados enviados", "Contrato recebido",
    "Análise concluída / liberado para assinatura",
    "Aguardando assinatura do CONTRATADO", "CONTRATADO", "Não haverá",
]

STATUS_CORES = {
    "Orçando":                                              "#DC2626",
    "Dados enviados":                                       "#2563EB",
    "Contrato recebido":                                    "#D97706",
    "Análise concluída / liberado para assinatura":         "#7C3AED",
    "Aguardando assinatura do CONTRATADO":                  "#0891B2",
    "CONTRATADO":                                           "#16A34A",
    "Não haverá":                                           "#94A3B8",
}

CHECKLIST_CERIMONIAL_PADRAO = [
    {"id": "cc01", "grupo": "12 meses antes", "tarefa": "Reunião inicial de planejamento e cronograma geral"},
    {"id": "cc02", "grupo": "12 meses antes", "tarefa": "Auxílio na definição e controle do orçamento do casamento"},
    {"id": "cc03", "grupo": "9 meses antes",  "tarefa": "Apresentação e validação de propostas de fornecedores essenciais (Buffet, Fotografia, Decoração)"},
    {"id": "cc04", "grupo": "6 meses antes",  "tarefa": "Reunião técnica para alinhamento do layout físico do evento"},
    {"id": "cc05", "grupo": "6 meses antes",  "tarefa": "Verificar documentações exigidas para o casamento civil/religioso com efeitos civis"},
    {"id": "cc06", "grupo": "3 meses antes",  "tarefa": "Revisão geral de todos os contratos de fornecedores fechados até o momento"},
    {"id": "cc07", "grupo": "2 meses antes",  "tarefa": "Início da elaboração do roteiro detalhado do dia do evento"},
    {"id": "cc08", "grupo": "2 meses antes",  "tarefa": "Enviar cronograma macro do evento para alinhamento de fornecedores parceiros"},
    {"id": "cc09", "grupo": "2 meses antes",  "tarefa": "Reunião de alinhamento técnico de som, luz, imagem e decoração"},
    {"id": "cc10", "grupo": "1 mês antes",    "tarefa": "Enviar roteiro oficial final detalhado para todos os fornecedores contratados"},
    {"id": "cc11", "grupo": "1 mês antes",    "tarefa": "Realizar vistoria técnica final no local da cerimônia e recepção"},
    {"id": "cc12", "grupo": "1 semana antes", "tarefa": "Confirmar horários exatos de montagem, chegada e saída de todas as equipes"},
    {"id": "cc13", "grupo": "1 semana antes", "tarefa": "Coordenar o ensaio prático do cortejo com noivos, pais e padrinhos"},
    {"id": "cc14", "grupo": "1 semana antes", "tarefa": "Elaborar o checklist de materiais e itens pessoais da noiva para o dia do casamento"},
    {"id": "cc15", "grupo": "1 semana antes", "tarefa": "Recebimento de cheques/envelopes de pagamentos finais destinados aos fornecedores"},
]

CHECKLIST_NOIVOS_PADRAO = [
    {"id": "cn01", "grupo": "12 meses antes", "tarefa": "Definir a data do casamento e reservar o local da cerimônia/recepção"},
    {"id": "cn02", "grupo": "12 meses antes", "tarefa": "Contratar o cerimonialista / assessoria"},
    {"id": "cn03", "grupo": "12 meses antes", "tarefa": "Definir o orçamento máximo de investimento para o evento"},
    {"id": "cn04", "grupo": "12 meses antes", "tarefa": "Elaborar a primeira lista preliminar de convidados"},
    {"id": "cn05", "grupo": "9 meses antes",  "tarefa": "Contratar fotógrafo e cinegrafista (videomaker)"},
    {"id": "cn06", "grupo": "9 meses antes",  "tarefa": "Escolher buffet, decoração e serviços de bar"},
    {"id": "cn07", "grupo": "9 meses antes",  "tarefa": "Pesquisar roteiros e pacotes para a Lua de Mel"},
    {"id": "cn08", "grupo": "6 meses antes",  "tarefa": "Definir o vestido de noiva e acessórios (véu, grinalda, sapatos)"},
    {"id": "cn09", "grupo": "6 meses antes",  "tarefa": "Escolher o traje do noivo e sapatos"},
    {"id": "cn10", "grupo": "6 meses antes",  "tarefa": "Convidar formalmente os padrinhos, madrinhas, pajens e daminhas"},
    {"id": "cn11", "grupo": "6 meses antes",  "tarefa": "Criar o site dos noivos e definir a lista de presentes virtuais/físicos"},
    {"id": "cn12", "grupo": "6 meses antes",  "tarefa": "Agendar e realizar a sessão fotográfica de pré-wedding"},
    {"id": "cn13", "grupo": "3 meses antes",  "tarefa": "Escolher e encomendar as alianças do casal"},
    {"id": "cn14", "grupo": "3 meses antes",  "tarefa": "Realizar a degustação final de doces, bolo e pratos do buffet"},
    {"id": "cn15", "grupo": "3 meses antes",  "tarefa": "Enviar os convites físicos ou digitais para todos os convidados"},
    {"id": "cn16", "grupo": "2 meses antes",  "tarefa": "Entregar as lembranças/convites especiais dos padrinhos, pajens e daminhas"},
    {"id": "cn17", "grupo": "2 meses antes",  "tarefa": "Contratar maquiagem e cabelo da noiva e noivo (Dia da Noiva/Noivo)"},
    {"id": "cn18", "grupo": "1 mês antes",    "tarefa": "Dar entrada na documentação do casamento civil no Cartório"},
    {"id": "cn19", "grupo": "1 mês antes",    "tarefa": "Acompanhar e atualizar o controle de RSVP (confirmações de presença)"},
    {"id": "cn20", "grupo": "1 mês antes",    "tarefa": "Fazer as últimas provas do vestido de noiva e terno do noivo"},
    {"id": "cn21", "grupo": "1 semana antes", "tarefa": "Preparar as malas e documentos para a viagem de Lua de Mel"},
    {"id": "cn22", "grupo": "1 semana antes", "tarefa": "Retirar o vestido de noiva e traje do noivo nos ateliês"},
    {"id": "cn23", "grupo": "1 semana antes", "tarefa": "Participar do ensaio geral da cerimônia no local reservado"},
]

CHECKLIST_PADRAO = CHECKLIST_CERIMONIAL_PADRAO + CHECKLIST_NOIVOS_PADRAO

ROTEIRO_PADRAO = [
    {"HORÁRIO": "09:00", "MOMENTO": "Início da montagem do salão",               "RESPONSÁVEL": "Decoração",       "LOCAL": "Salão",           "OBSERVAÇÃO": ""},
    {"HORÁRIO": "12:00", "MOMENTO": "Chegada do buffet e montagem da cozinha",   "RESPONSÁVEL": "Buffet",          "LOCAL": "Cozinha",         "OBSERVAÇÃO": ""},
    {"HORÁRIO": "14:00", "MOMENTO": "Instalação de som, luz e pista de dança",   "RESPONSÁVEL": "Luz / Som",       "LOCAL": "Salão",           "OBSERVAÇÃO": ""},
    {"HORÁRIO": "16:00", "MOMENTO": "Ensaio fotográfico pré-cerimônia",          "RESPONSÁVEL": "Fotógrafo",       "LOCAL": "Local cerimônia", "OBSERVAÇÃO": ""},
    {"HORÁRIO": "17:00", "MOMENTO": "Chegada dos padrinhos e madrinhas",         "RESPONSÁVEL": "Cerimonialista",  "LOCAL": "Cerimônia",       "OBSERVAÇÃO": ""},
    {"HORÁRIO": "17:30", "MOMENTO": "Abertura dos portões para convidados",      "RESPONSÁVEL": "Segurança",       "LOCAL": "Entrada",         "OBSERVAÇÃO": ""},
    {"HORÁRIO": "18:00", "MOMENTO": "Início da cerimônia",                       "RESPONSÁVEL": "Celebrante",      "LOCAL": "Cerimônia",       "OBSERVAÇÃO": ""},
    {"HORÁRIO": "18:05", "MOMENTO": "Entrada dos padrinhos",                     "RESPONSÁVEL": "Cerimonialista",  "LOCAL": "Cerimônia",       "OBSERVAÇÃO": ""},
    {"HORÁRIO": "18:15", "MOMENTO": "Entrada da noiva",                          "RESPONSÁVEL": "Cerimonialista",  "LOCAL": "Cerimônia",       "OBSERVAÇÃO": ""},
    {"HORÁRIO": "18:45", "MOMENTO": "Encerramento da cerimônia / saída dos noivos", "RESPONSÁVEL": "Celebrante",  "LOCAL": "Cerimônia",       "OBSERVAÇÃO": ""},
    {"HORÁRIO": "19:00", "MOMENTO": "Início do coquetel",                        "RESPONSÁVEL": "Buffet",          "LOCAL": "Área coquetel",   "OBSERVAÇÃO": ""},
    {"HORÁRIO": "19:30", "MOMENTO": "Sessão de fotos dos noivos",                "RESPONSÁVEL": "Fotógrafo",       "LOCAL": "Jardim",          "OBSERVAÇÃO": ""},
    {"HORÁRIO": "20:30", "MOMENTO": "Abertura do salão / entrada dos convidados","RESPONSÁVEL": "Cerimonialista",  "LOCAL": "Salão",           "OBSERVAÇÃO": ""},
    {"HORÁRIO": "21:00", "MOMENTO": "Entrada dos noivos no salão",               "RESPONSÁVEL": "Cerimonialista",  "LOCAL": "Salão",           "OBSERVAÇÃO": ""},
    {"HORÁRIO": "21:15", "MOMENTO": "Primeira dança dos noivos",                 "RESPONSÁVEL": "DJ / Banda",      "LOCAL": "Pista",           "OBSERVAÇÃO": ""},
    {"HORÁRIO": "21:30", "MOMENTO": "Jantar",                                    "RESPONSÁVEL": "Buffet",          "LOCAL": "Salão",           "OBSERVAÇÃO": ""},
    {"HORÁRIO": "22:30", "MOMENTO": "Corte do bolo",                             "RESPONSÁVEL": "Cerimonialista",  "LOCAL": "Salão",           "OBSERVAÇÃO": ""},
    {"HORÁRIO": "22:45", "MOMENTO": "Animação e música ao vivo",                 "RESPONSÁVEL": "Banda / DJ",      "LOCAL": "Pista",           "OBSERVAÇÃO": ""},
    {"HORÁRIO": "23:00", "MOMENTO": "Jogamento do buquê",                        "RESPONSÁVEL": "Cerimonialista",  "LOCAL": "Pista",           "OBSERVAÇÃO": ""},
    {"HORÁRIO": "00:30", "MOMENTO": "Despedida e encerramento do evento",        "RESPONSÁVEL": "Cerimonialista",  "LOCAL": "Salão",           "OBSERVAÇÃO": ""},
]

BRIEFING_DEFAULTS = {
    "estilo": "",
    "referencias_visuais": [],
    "pinterest_link": "",
    "convidados": 0,
    "lista_convidados": [],
    "cores": "",
    "paleta_cores": [],
    "restricoes_selecionadas": [],
    "alimentar": "",
    "musica": "",
    "obs": "",
    "status": "Rascunho",
    "finalizado_em": "",
}

LARGURAS_PADRAO = {
    "SETOR": 180,
    "EMPRESA": 180,
    "RESPONSÁVEL": 150,
    "CEL/TEL": 120,
    "VALOR CONTRATO": 120,
    "HORA EXTRA": 120,
    "INSTAGRAM": 120,
    "OBSERVAÇÃO": 300,
    "STATUS": 180,
}

# ═══════════════════════════════════════════════════════════════════════════════
# CONEXÃO SUPABASE
# ═══════════════════════════════════════════════════════════════════════════════
try:
    SUPABASE_URL = os.environ.get("SUPABASE_URL") or st.secrets.get("SUPABASE_URL")
    SUPABASE_KEY = os.environ.get("SUPABASE_KEY") or st.secrets.get("SUPABASE_KEY")
except Exception:
    SUPABASE_URL = os.environ.get("SUPABASE_URL")
    SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

supabase_error = None
if SUPABASE_URL and SUPABASE_KEY:
    try:
        supabase_client: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as e:
        supabase_client = None
        supabase_error = str(e)
else:
    supabase_client = None

def _dados_iniciais() -> dict:
    return {
        "usuarios": {
            "atcerimonial": {"senha": "Linhares@26", "tipo": "admin"},
            "maria_joao":  {"senha": "at01",  "tipo": "cliente", "evento_id": "ev_01"},
        },
        "eventos": {
            "ev_01": _novo_evento("Maria & João", "10/10/2026"),
        },
    }

def gerar_link_token() -> str:
    return secrets.token_hex(12)

def _novo_briefing() -> dict:
    return copy.deepcopy(BRIEFING_DEFAULTS)

def _novo_evento(noivos: str, data: str) -> dict:
    return {
        "noivos": noivos,
        "data": data,
        "link_token": gerar_link_token(),
        "fornecedores": [
            {"SETOR": s, "EMPRESA": "", "RESPONSÁVEL": "", "CEL/TEL": "",
             "HORA EXTRA": 0.0, "VALOR CONTRATO": 0.0, "INSTAGRAM": "", "OBSERVAÇÃO": "", "STATUS": "Orçando"}
            for s in SETORES_PADRAO
        ],
        "checklist_cerimonial": [
            {"id": item["id"], "grupo": item["grupo"], "tarefa": item["tarefa"], "feito": False}
            for item in CHECKLIST_CERIMONIAL_PADRAO
        ],
        "checklist_noivos": [
            {"id": item["id"], "grupo": item["grupo"], "tarefa": item["tarefa"], "feito": False}
            for item in CHECKLIST_NOIVOS_PADRAO
        ],
        "briefing": _novo_briefing(),
        "roteiro": [r.copy() for r in ROTEIRO_PADRAO],
        "arquivado": False,
        "_migrated_setor_cerimonial": True,
    }

def carregar_dados() -> dict:
    dados = None
    if supabase_client:
        try:
            response = supabase_client.table("at_cerimonial").select("data").eq("id", "dados_sistema").execute()
            if response.data:
                dados = response.data[0]["data"]
            else:
                if os.path.exists(DB_FILE):
                    try:
                        with open(DB_FILE, "r", encoding="utf-8") as f:
                            dados = json.load(f)
                    except Exception:
                        dados = _dados_iniciais()
                else:
                    dados = _dados_iniciais()
                supabase_client.table("at_cerimonial").insert({"id": "dados_sistema", "data": dados}).execute()
        except Exception as e:
            st.error(f"Erro ao carregar dados do Supabase: {e}")
            dados = None

    if dados is None:
        if not os.path.exists(DB_FILE):
            dados = _dados_iniciais()
            salvar_dados(dados)
            return dados
        with open(DB_FILE, "r", encoding="utf-8") as f:
            dados = json.load(f)
        
    modificado = False
    for ev_id, ev in dados.get("eventos", {}).items():
        for forn in ev.get("fornecedores", []):
            if "VALOR CONTRATO" not in forn:
                forn["VALOR CONTRATO"] = 0.0
                modificado = True

        if not ev.get("_migrated_setor_cerimonial"):
            forns = ev.setdefault("fornecedores", [])
            setores_existentes = {str(f.get("SETOR", "")).strip().lower() for f in forns}
            if "cerimonial" not in setores_existentes:
                forns.append({
                    "SETOR": "Cerimonial",
                    "EMPRESA": "",
                    "RESPONSÁVEL": "",
                    "CEL/TEL": "",
                    "HORA EXTRA": 0.0,
                    "VALOR CONTRATO": 0.0,
                    "INSTAGRAM": "",
                    "OBSERVAÇÃO": "",
                    "STATUS": "Orçando",
                })
            ev["_migrated_setor_cerimonial"] = True
            modificado = True
                
        if "checklist" in ev:
            old_checklist = ev.pop("checklist")
            if isinstance(old_checklist, dict):
                new_list = []
                for item in CHECKLIST_PADRAO:
                    new_list.append({
                        "id": item["id"],
                        "grupo": item["grupo"],
                        "tarefa": item["tarefa"],
                        "feito": old_checklist.get(item["id"], False)
                    })
                old_checklist = new_list
            
            ev["checklist_cerimonial"] = old_checklist
            ev["checklist_noivos"] = [
                {"id": item["id"], "grupo": item["grupo"], "tarefa": item["tarefa"], "feito": False}
                for item in CHECKLIST_NOIVOS_PADRAO
            ]
            modificado = True

        if "checklist_cerimonial" not in ev:
            ev["checklist_cerimonial"] = [
                {"id": item["id"], "grupo": item["grupo"], "tarefa": item["tarefa"], "feito": False}
                for item in CHECKLIST_CERIMONIAL_PADRAO
            ]
            modificado = True

        if "checklist_noivos" not in ev:
            ev["checklist_noivos"] = [
                {"id": item["id"], "grupo": item["grupo"], "tarefa": item["tarefa"], "feito": False}
                for item in CHECKLIST_NOIVOS_PADRAO
            ]
            modificado = True
            
        for key in ["checklist_cerimonial", "checklist_noivos"]:
            if isinstance(ev.get(key), list):
                for item in ev[key]:
                    val = item.get("feito")
                    if pd.isna(val) or val is None:
                        item["feito"] = False
                        modificado = True
                        
        if "link_token" not in ev:
            ev["link_token"] = gerar_link_token()
            modificado = True
            
    if modificado:
        salvar_dados(dados)
        
    return dados

def salvar_dados(dados: dict) -> None:
    if supabase_client:
        try:
            supabase_client.table("at_cerimonial").update({"data": dados}).eq("id", "dados_sistema").execute()
            return
        except Exception as e:
            st.error(f"Erro ao salvar dados no Supabase: {e}")
            
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)

def toggle_checklist_item(ev_id: str, item_id: str, key: str, tipo_ck: str) -> None:
    if "dados" not in st.session_state or st.session_state.dados is None:
        st.session_state.dados = carregar_dados()
    ev = st.session_state.dados["eventos"].get(ev_id)
    if ev:
        lista_nome = "checklist_cerimonial" if tipo_ck == "cerimonial" else "checklist_noivos"
        for item in ev.get(lista_nome, []):
            if item["id"] == item_id:
                item["feito"] = st.session_state[key]
                salvar_dados(st.session_state.dados)
                st.toast("Checklist salvo!", icon="✅")
                break

def update_briefing_field(ev_id: str, field_name: str, key: str) -> None:
    if "dados" not in st.session_state or st.session_state.dados is None:
        st.session_state.dados = carregar_dados()
    ev = st.session_state.dados["eventos"].get(ev_id)
    if ev:
        if "briefing" not in ev:
            ev["briefing"] = {}
        ev["briefing"][field_name] = st.session_state[key]
        salvar_dados(st.session_state.dados)
        st.toast("Briefing atualizado!", icon="📝")

def processar_imagem_referencia(arquivo, max_dim: int = 1400, qualidade: int = 80) -> dict:
    """Processa e otimiza um arquivo de imagem para armazenar de forma compacta (base64 Data URI)."""
    raw_bytes = arquivo.read()
    arquivo.seek(0)
    file_hash = hashlib.md5(raw_bytes).hexdigest()
    nome_original = arquivo.name

    try:
        img = Image.open(io.BytesIO(raw_bytes))
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        elif img.mode != "RGB":
            img = img.convert("RGB")
            
        w, h = img.size
        if w > max_dim or h > max_dim:
            img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
            
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=qualidade, optimize=True)
        img_bytes = buf.getvalue()
        b64_str = base64.b64encode(img_bytes).decode("utf-8")
        data_url = f"data:image/jpeg;base64,{b64_str}"
        
        return {
            "id": secrets.token_hex(6),
            "nome": nome_original,
            "hash": file_hash,
            "data_url": data_url,
            "tamanho": len(img_bytes),
            "largura": img.size[0],
            "altura": img.size[1],
            "legenda": "",
        }
    except Exception:
        b64_str = base64.b64encode(raw_bytes).decode("utf-8")
        mime = getattr(arquivo, "type", "image/jpeg") or "image/jpeg"
        return {
            "id": secrets.token_hex(6),
            "nome": nome_original,
            "hash": file_hash,
            "data_url": f"data:{mime};base64,{b64_str}",
            "tamanho": len(raw_bytes),
            "largura": 0,
            "altura": 0,
            "legenda": "",
        }

def processar_documento_fornecedor(arquivo, tipo: str = "Contrato") -> dict:
    """Processa um arquivo de contrato, recibo ou comprovante e armazena com metadados e base64."""
    raw_bytes = arquivo.read()
    arquivo.seek(0)
    file_hash = hashlib.md5(raw_bytes).hexdigest()
    nome_original = arquivo.name
    b64_str = base64.b64encode(raw_bytes).decode("utf-8")
    mime = getattr(arquivo, "type", "") or "application/octet-stream"
    
    return {
        "id": secrets.token_hex(6),
        "nome": nome_original,
        "tipo": tipo,
        "hash": file_hash,
        "mime": mime,
        "tamanho": len(raw_bytes),
        "data_url": f"data:{mime};base64,{b64_str}",
        "enviado_em": datetime.now().strftime("%d/%m/%Y"),
    }

def obter_bytes_documento(doc: dict) -> bytes:
    """Extrai os bytes puros de um documento armazenado em data_url base64."""
    data_url = doc.get("data_url", "")
    if "," in data_url:
        b64_part = data_url.split(",", 1)[1]
        try:
            return base64.b64decode(b64_part)
        except Exception:
            return b""
    return b""

def adicionar_referencias_visuais(ev_id: str, arquivos: list) -> int:
    """Processa e adiciona novas referências visuais ao evento. Retorna a quantidade adicionada."""
    if "dados" not in st.session_state or st.session_state.dados is None:
        st.session_state.dados = carregar_dados()
        
    ev = st.session_state.dados["eventos"].get(ev_id)
    if not ev:
        return 0
        
    if "briefing" not in ev:
        ev["briefing"] = _novo_briefing()
    if "referencias_visuais" not in ev["briefing"]:
        ev["briefing"]["referencias_visuais"] = []
        
    existentes_hashes = {r.get("hash") for r in ev["briefing"]["referencias_visuais"] if r.get("hash")}
    
    adicionados = 0
    for arq in arquivos:
        ref = processar_imagem_referencia(arq)
        if ref["hash"] not in existentes_hashes:
            ev["briefing"]["referencias_visuais"].append(ref)
            existentes_hashes.add(ref["hash"])
            adicionados += 1
            
    if adicionados > 0:
        salvar_dados(st.session_state.dados)
    return adicionados

def remover_referencia_visual(ev_id: str, ref_id: str) -> bool:
    """Remove uma referência visual pelo seu id."""
    if "dados" not in st.session_state or st.session_state.dados is None:
        st.session_state.dados = carregar_dados()
        
    ev = st.session_state.dados["eventos"].get(ev_id)
    if not ev or "briefing" not in ev or "referencias_visuais" not in ev["briefing"]:
        return False
        
    refs = ev["briefing"]["referencias_visuais"]
    novas_refs = [r for r in refs if r.get("id") != ref_id]
    if len(novas_refs) != len(refs):
        ev["briefing"]["referencias_visuais"] = novas_refs
        salvar_dados(st.session_state.dados)
        return True
    return False

def atualizar_legenda_referencia(ev_id: str, ref_id: str, legenda: str) -> None:
    """Atualiza a legenda/nota de uma referência específica."""
    if "dados" not in st.session_state or st.session_state.dados is None:
        st.session_state.dados = carregar_dados()
        
    ev = st.session_state.dados["eventos"].get(ev_id)
    if ev and "briefing" in ev and "referencias_visuais" in ev["briefing"]:
        for r in ev["briefing"]["referencias_visuais"]:
            if r.get("id") == ref_id:
                r["legenda"] = legenda
                salvar_dados(st.session_state.dados)
                break

def adicionar_cor_paleta(ev_id: str, hex_code: str, nome: str = "") -> bool:
    """Adiciona uma cor na paleta do briefing."""
    try:
        if "dados" not in st.session_state or st.session_state.dados is None:
            st.session_state.dados = carregar_dados()
        dados = st.session_state.dados
    except Exception:
        dados = carregar_dados()

    ev = dados["eventos"].get(ev_id)
    if not ev:
        return False
    if "briefing" not in ev:
        ev["briefing"] = _novo_briefing()
    if "paleta_cores" not in ev["briefing"]:
        ev["briefing"]["paleta_cores"] = []

    hex_norm = hex_code.strip().upper()
    nome_norm = nome.strip() or hex_norm

    # Evita duplicação exata da cor hex
    if any(c.get("hex", "").upper() == hex_norm for c in ev["briefing"]["paleta_cores"]):
        try:
            st.toast(f"A cor {hex_norm} já está na sua paleta!", icon="⚠️")
        except Exception:
            pass
        return False

    ev["briefing"]["paleta_cores"].append({"hex": hex_norm, "nome": nome_norm})
    ev["briefing"]["cores"] = ", ".join(c.get("nome") or c.get("hex") for c in ev["briefing"]["paleta_cores"])
    salvar_dados(dados)
    try:
        st.toast(f"Cor {nome_norm} adicionada à paleta!", icon="🎨")
    except Exception:
        pass
    return True

def remover_cor_paleta(ev_id: str, index: int) -> bool:
    """Remove uma cor da paleta do briefing pelo índice."""
    try:
        if "dados" not in st.session_state or st.session_state.dados is None:
            st.session_state.dados = carregar_dados()
        dados = st.session_state.dados
    except Exception:
        dados = carregar_dados()

    ev = dados["eventos"].get(ev_id)
    if not ev or "briefing" not in ev or "paleta_cores" not in ev["briefing"]:
        return False

    paleta = ev["briefing"]["paleta_cores"]
    if 0 <= index < len(paleta):
        removida = paleta.pop(index)
        ev["briefing"]["cores"] = ", ".join(c.get("nome") or c.get("hex") for c in paleta)
        salvar_dados(dados)
        try:
            st.toast(f"Cor {removida.get('nome')} removida.", icon="🗑️")
        except Exception:
            pass
        return True
    return False

def toggle_restricao_alimentar(ev_id: str, tag: str, key: str) -> None:
    """Ativa ou desativa uma restrição alimentar comum no briefing."""
    try:
        if "dados" not in st.session_state or st.session_state.dados is None:
            st.session_state.dados = carregar_dados()
        dados = st.session_state.dados
    except Exception:
        dados = carregar_dados()

    ev = dados["eventos"].get(ev_id)
    if not ev:
        return
    if "briefing" not in ev:
        ev["briefing"] = _novo_briefing()
    if "restricoes_selecionadas" not in ev["briefing"]:
        ev["briefing"]["restricoes_selecionadas"] = []

    selecionadas = ev["briefing"]["restricoes_selecionadas"]
    marcado = st.session_state.get(key, False)
    if marcado and tag not in selecionadas:
        selecionadas.append(tag)
    elif not marcado and tag in selecionadas:
        selecionadas.remove(tag)

    salvar_dados(dados)
    try:
        st.toast("Restrições alimentares atualizadas!", icon="🍽️")
    except Exception:
        pass

def salvar_briefing_completo(ev_id: str, status: str = "Rascunho") -> bool:
    """Salva explicitamente todos os campos do briefing e atualiza seu status."""
    try:
        if "dados" not in st.session_state or st.session_state.dados is None:
            st.session_state.dados = carregar_dados()
        dados = st.session_state.dados
    except Exception:
        dados = carregar_dados()

    ev = dados["eventos"].get(ev_id)
    if not ev:
        return False
    if "briefing" not in ev:
        ev["briefing"] = _novo_briefing()

    bf = ev["briefing"]
    
    campos_map = {
        "estilo": f"bf_estilo_{ev_id}",
        "convidados": f"bf_convidados_{ev_id}",
        "cores": f"bf_cores_{ev_id}",
        "pinterest_link": f"bf_pinterest_{ev_id}",
        "alimentar": f"bf_alimentar_{ev_id}",
        "musica": f"bf_musica_{ev_id}",
        "obs": f"bf_obs_{ev_id}",
    }
    
    for campo, ss_key in campos_map.items():
        if hasattr(st, "session_state") and ss_key in st.session_state:
            bf[campo] = st.session_state[ss_key]

    if hasattr(st, "session_state") and f"bf_lista_convidados_{ev_id}" in st.session_state:
        bf["lista_convidados"] = st.session_state[f"bf_lista_convidados_{ev_id}"]

    bf["status"] = status
    if status == "Concluído":
        try:
            from zoneinfo import ZoneInfo
            fuso = ZoneInfo("America/Sao_Paulo")
            bf["finalizado_em"] = datetime.now(fuso).strftime("%d/%m/%Y às %H:%M")
        except Exception:
            bf["finalizado_em"] = datetime.now().strftime("%d/%m/%Y às %H:%M")
            
    salvar_dados(dados)
    
    try:
        if status == "Concluído":
            st.toast("🎉 Briefing finalizado com sucesso!", icon="✅")
        else:
            st.toast("💾 Rascunho salvo com sucesso!", icon="💾")
    except Exception:
        pass
        
    return True

def parse_data_evento(data_str):
    """Converte strings de datas de eventos para objeto date, suportando múltiplos formatos."""
    if not data_str:
        return None
    s = str(data_str).strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%y", "%d.%m.%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except Exception:
            pass
    dig = "".join(filter(str.isdigit, s))
    if len(dig) == 8:
        try:
            return datetime(int(dig[4:]), int(dig[2:4]), int(dig[:2])).date()
        except Exception:
            pass
    return None

def evento_esta_arquivado(evento: dict) -> bool:
    """Retorna True se o evento estiver marcado como arquivado."""
    return bool(evento.get("arquivado", False)) if isinstance(evento, dict) else False

def evento_ja_passou(evento: dict) -> bool:
    """Retorna True se a data do evento já tiver passado (anterior a hoje)."""
    dias = calcular_dias_restantes_evento(evento)
    return dias is not None and dias < 0

def ordenar_eventos_por_proximidade(
    eventos_dict: dict,
    incluir_arquivados: bool = True,
    apenas_arquivados: bool = False,
) -> list:
    """Retorna as chaves dos eventos ordenadas pela proximidade da data em relação a hoje:
    1. Eventos futuros mais próximos (de hoje em diante, em ordem cronológica crescente)
    2. Eventos passados (dos mais recentes aos mais antigos)
    3. Eventos sem data válida (ao final)
    """
    if not eventos_dict:
        return []

    if apenas_arquivados:
        chaves = [k for k, v in eventos_dict.items() if evento_esta_arquivado(v)]
    elif not incluir_arquivados:
        chaves = [k for k, v in eventos_dict.items() if not evento_esta_arquivado(v)]
    else:
        chaves = list(eventos_dict.keys())

    try:
        from zoneinfo import ZoneInfo
        fuso = ZoneInfo("America/Sao_Paulo")
        hoje = datetime.now(fuso).date()
    except Exception:
        try:
            import pytz
            hoje = datetime.now(pytz.timezone("America/Sao_Paulo")).date()
        except Exception:
            hoje = datetime.now().date()

    def chave_proximidade(ev_id):
        ev = eventos_dict.get(ev_id, {})
        dt = parse_data_evento(ev.get("data"))
        if dt is None:
            return (2, 999999, str(ev.get("noivos", "")))
        
        diff = (dt - hoje).days
        if diff >= 0:
            # Futuros: mais próximos primeiro (diff = 0, 1, 2, ...)
            return (0, diff, str(ev.get("noivos", "")))
        else:
            # Passados: mais recentes primeiro (abs(diff) = 1, 2, ...)
            return (1, abs(diff), str(ev.get("noivos", "")))

    return sorted(chaves, key=chave_proximidade)

def get_ev(dados: dict, ev_id: str) -> dict:
    return dados["eventos"][ev_id]

def gerar_ev_id(eventos: dict = None) -> str:
    existentes = set(eventos.keys()) if eventos else set()
    while True:
        ev_id = "ev_" + "".join(random.choices(string.digits, k=6))
        if ev_id not in existentes:
            return ev_id

def sanitizar_nome_arquivo(nome: str) -> str:
    s = str(nome or "evento").replace("&", "e").replace(" ", "_")
    s = re.sub(r'[^A-Za-z0-9_\-À-ÿ]+', '_', s).strip('_')
    return s or "evento"

def gerar_senha(n: int = 6) -> str:
    return "".join(random.choices(string.ascii_lowercase + string.digits, k=n))

def obter_link_acesso(ev_id: str) -> str:
    token = ev_id
    try:
        if "dados" in st.session_state and st.session_state.dados:
            dados = st.session_state.dados
            if ev_id in dados["eventos"]:
                token = dados["eventos"][ev_id].get("link_token", ev_id)
    except Exception:
        pass

    try:
        headers = getattr(getattr(st, "context", None), "headers", None)
        if not headers:
            from streamlit.web.server.websocket_headers import _get_websocket_headers
            headers = _get_websocket_headers()
        if headers:
            host = headers.get("Host") or headers.get("host")
            if host and "localhost" not in host and "127.0.0.1" not in host:
                proto = headers.get("X-Forwarded-Proto") or headers.get("x-forwarded-proto") or ("https" if "streamlit.app" in host else "http")
                return f"{proto}://{host}/?ev={token}"
    except Exception:
        pass
    
    if os.name == 'nt':
        return f"http://localhost:8501/?ev={token}"
    return f"https://sistema-atcerimonial.streamlit.app/?ev={token}"

def exportar_excel(evento: dict) -> bytes:
    buf = io.BytesIO()
    forn_limpos = []
    for f in evento.get("fornecedores", []):
        f_copy = {k: v for k, v in f.items() if k not in ("fotos", "documentos")}
        f_copy["FOTOS"] = len(f.get("fotos", []))
        f_copy["DOCUMENTOS"] = len(f.get("documentos", []))
        forn_limpos.append(f_copy)
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        pd.DataFrame(forn_limpos).to_excel(
            writer, sheet_name="Fornecedores", index=False
        )
        pd.DataFrame(evento.get("roteiro", ROTEIRO_PADRAO)).to_excel(
            writer, sheet_name="Roteiro", index=False
        )
    buf.seek(0)
    return buf.getvalue()

def get_checklist_cerimonial(evento: dict) -> list:
    return evento.get("checklist_cerimonial", [])

def get_checklist_noivos(evento: dict) -> list:
    return evento.get("checklist_noivos", [])

def get_briefing(evento: dict) -> dict:
    bf = _novo_briefing()
    bf.update(evento.get("briefing", {}))
    if "referencias_visuais" not in bf or not isinstance(bf["referencias_visuais"], list):
        bf["referencias_visuais"] = []
    if "pinterest_link" not in bf:
        bf["pinterest_link"] = ""
    if "paleta_cores" not in bf or not isinstance(bf["paleta_cores"], list):
        bf["paleta_cores"] = []
    if "restricoes_selecionadas" not in bf or not isinstance(bf["restricoes_selecionadas"], list):
        bf["restricoes_selecionadas"] = []
    if "lista_convidados" not in bf or not isinstance(bf["lista_convidados"], list):
        bf["lista_convidados"] = []
    if "status" not in bf:
        bf["status"] = "Rascunho"
    if "finalizado_em" not in bf:
        bf["finalizado_em"] = ""
    return bf

def formatar_telefone(raw: str) -> str:
    """Formata sequências numéricas em formatos telefônicos legíveis do Brasil."""
    if not raw:
        return ""
    nums = re.sub(r'\D', '', str(raw))
    if nums.startswith('55') and len(nums) in (12, 13):
        nums = nums[2:]
    if len(nums) == 11:
        return f"({nums[:2]}) {nums[2:7]}-{nums[7:]}"
    elif len(nums) == 10:
        return f"({nums[:2]}) {nums[2:6]}-{nums[6:]}"
    elif len(nums) == 9:
        return f"{nums[:5]}-{nums[5:]}"
    elif len(nums) == 8:
        return f"{nums[:4]}-{nums[4:]}"
    return str(raw).strip()

def parse_convidados_texto(texto: str) -> list:
    """Analisa um texto bruto (copiado de WhatsApp, bloco de notas, Word, etc.)
    e extrai automaticamente:
    - Nome do convidado
    - Contato/telefone identificado e formatado
    - Discriminação de categoria: 'Adulto' ou 'Criança'
    """
    if not texto:
        return []

    linhas = str(texto).strip().splitlines()
    resultado = []

    padrao_tel = re.compile(
        r'(?:(?:tel|cel|whatsapp|zap|contato|fone)[\s:]*)?'
        r'(\+?55\s*)?(?:\(?\s*\d{2}\s*\)?[\s.-]*)?'
        r'(?:9\s*)?\d{4}[\s.-]?\d{4}',
        re.IGNORECASE
    )

    padrao_crianca = re.compile(
        r'\b(?:crian[çc]a|crian[çc]as|infantil|filh[oa]|filh[oa]s|kids?|beb[eê]|beb[eê]s|baby|menor|menores)\b',
        re.IGNORECASE
    )
    padrao_idade_crianca = re.compile(r'\b([0-9]{1,2})\s*(?:anos|ano|mês|meses)\b', re.IGNORECASE)
    padrao_adulto = re.compile(r'\b(?:adult[oa]|adult[oa]s|maior|maiores)\b', re.IGNORECASE)
    padrao_marcador = re.compile(r'^\s*(?:\d+[\.\)\-:]|\*|\-|\•)\s*')

    for l in linhas:
        l = l.strip()
        if not l:
            continue

        # Remove marcadores de lista como '1.', '-', '•'
        l_clean = padrao_marcador.sub('', l).strip()

        # Discriminação: Criança vs Adulto
        cat = "Adulto"
        if padrao_crianca.search(l_clean):
            cat = "Criança"
        else:
            m_idade = padrao_idade_crianca.search(l_clean)
            if m_idade:
                try:
                    idade = int(m_idade.group(1))
                    if idade <= 12:
                        cat = "Criança"
                except Exception:
                    pass
            elif padrao_adulto.search(l_clean):
                cat = "Adulto"

        # Extração de contato / telefone
        m_tel = padrao_tel.search(l_clean)
        contato = ""
        if m_tel:
            raw_tel = m_tel.group(0)
            contato = formatar_telefone(raw_tel)
            l_clean = l_clean[:m_tel.start()] + ' ' + l_clean[m_tel.end():]

        # Limpeza do nome do convidado
        l_clean = padrao_crianca.sub('', l_clean)
        l_clean = padrao_idade_crianca.sub('', l_clean)
        l_clean = padrao_adulto.sub('', l_clean)
        l_clean = re.sub(r'\b(?:tel|cel|whatsapp|zap|contato|fone)[\s:]*', '', l_clean, flags=re.IGNORECASE)
        l_clean = re.sub(r'[\(\)\[\]]', ' ', l_clean)
        l_clean = re.sub(r'[\t;,|]', ' ', l_clean)
        l_clean = re.sub(r'\s*-\s*', ' ', l_clean)
        l_clean = re.sub(r'\s+', ' ', l_clean).strip(' -–—,;:|')

        nome = l_clean.strip()
        if nome:
            resultado.append({
                "id": secrets.token_hex(4),
                "nome": nome,
                "contato": contato,
                "categoria": cat
            })

    return resultado

def salvar_lista_convidados(ev_id: str, lista: list) -> None:
    """Atualiza a lista de convidados do evento no banco e no session_state."""
    if "dados" not in st.session_state or st.session_state.dados is None:
        st.session_state.dados = carregar_dados()
    ev = st.session_state.dados["eventos"].get(ev_id)
    if ev:
        if "briefing" not in ev:
            ev["briefing"] = _novo_briefing()
        ev["briefing"]["lista_convidados"] = lista
        st.session_state[f"bf_lista_convidados_{ev_id}"] = lista
        salvar_dados(st.session_state.dados)

def bf_field(label: str, valor) -> None:
    val_str = str(valor) if pd.notna(valor) and valor is not None else ""
    conteudo = html.escape(val_str.strip()).replace("\n", "<br>") if val_str.strip() else "<em style='opacity:0.45;'>Não informado</em>"
    st.markdown(
        f"<div class='bf-field'><div class='bf-label'>{html.escape(label)}</div>{conteudo}</div>",
        unsafe_allow_html=True,
    )

def get_evento_atual():
    if "dados" not in st.session_state or st.session_state.dados is None:
        st.session_state.dados = carregar_dados()
    ev_id = st.session_state.get("evento_id")
    if ev_id and ev_id in st.session_state.dados.get("eventos", {}):
        return get_ev(st.session_state.dados, ev_id)
    return None

def obter_nome_noivos_por_token(token: str) -> str:
    # 0. Usa dados já carregados em sessão para evitar re-download do banco a cada rerun
    try:
        if "dados" in st.session_state and st.session_state.dados:
            for ev in st.session_state.dados.get("eventos", {}).values():
                if ev.get("link_token") == token:
                    return ev.get("noivos", "")
    except Exception:
        pass
    # 1. Tenta carregar do Supabase sem chamar st.error
    if supabase_client:
        try:
            response = supabase_client.table("at_cerimonial").select("data").eq("id", "dados_sistema").execute()
            if response.data:
                dados = response.data[0]["data"]
                for ev in dados.get("eventos", {}).values():
                    if ev.get("link_token") == token:
                        return ev.get("noivos", "")
        except Exception:
            pass
    # 2. Tenta carregar do arquivo local
    try:
        if os.path.exists(DB_FILE):
            with open(DB_FILE, "r", encoding="utf-8") as f:
                dados = json.load(f)
                for ev in dados.get("eventos", {}).values():
                    if ev.get("link_token") == token:
                        return ev.get("noivos", "")
    except Exception:
        pass
    return ""

def limpar_nome_slug(nome: str) -> str:
    import re
    import unicodedata
    nome = nome.lower().replace("casamento", "")
    nome = "".join(c for c in unicodedata.normalize('NFD', nome) if unicodedata.category(c) != 'Mn')
    nome = nome.replace("&", "-")
    nome = re.sub(r'\b(e)\b', '-', nome)
    slug = re.sub(r'[^a-z0-9]+', '-', nome).strip('-')
    slug = re.sub(r'-+', '-', slug)
    return slug

def gerar_slug_token(noivos: str, eventos: dict) -> str:
    base_slug = limpar_nome_slug(noivos)
    if not base_slug:
        base_slug = "evento"
    
    tokens_existentes = {ev.get("link_token") for ev in eventos.values() if ev.get("link_token")}
    while True:
        # Sufixo criptográfico aleatório seguro (ex: maria-joao-8a4b2c1d)
        suffix = secrets.token_hex(4)
        slug = f"{base_slug}-{suffix}"
        if slug not in tokens_existentes:
            return slug


# ═══════════════════════════════════════════════════════════════════════════════
# AUTOMAÇÃO DE WHATSAPP PARA FORNECEDORES
# ═══════════════════════════════════════════════════════════════════════════════

def calcular_dias_restantes_evento(evento: dict):
    """Retorna o número de dias restantes para o evento ou None se inválido."""
    data_str = evento.get("data")
    data_evento = parse_data_evento(data_str)
    if data_evento is None:
        return None
    try:
        try:
            from zoneinfo import ZoneInfo
            hoje = datetime.now(ZoneInfo("America/Sao_Paulo")).date()
        except Exception:
            try:
                import pytz
                hoje = datetime.now(pytz.timezone("America/Sao_Paulo")).date()
            except Exception:
                hoje = datetime.now().date()
        return (data_evento - hoje).days
    except Exception:
        return None


def formatar_texto_dias_restantes(dias):
    """Retorna descrição textual amigável da contagem de dias."""
    if dias is None:
        return "data a definir"
    if dias > 1:
        return f"faltam {dias} dias"
    elif dias == 1:
        return "falta apenas 1 dia (é amanhã!)"
    elif dias == 0:
        return "é HOJE o grande dia!"
    elif dias == -1:
        return "o evento ocorreu ontem"
    else:
        return f"o evento ocorreu há {abs(dias)} dias"


def limpar_telefone_whatsapp(tel: str) -> str:
    """Higieniza número de telefone para o padrão internacional do WhatsApp."""
    if not tel:
        return ""
    digitos = re.sub(r'\D', '', str(tel)).lstrip('0')
    if not digitos:
        return ""
    # Se tem 10 ou 11 dígitos (DDD + número), prefixa com 55 (Brasil)
    if len(digitos) in (10, 11):
        return f"55{digitos}"
    # Se já tem 12 ou 13 dígitos e começa com 55
    if len(digitos) in (12, 13) and digitos.startswith("55"):
        return digitos
    return digitos


def gerar_mensagem_whatsapp_fornecedor(fornecedor: dict, evento: dict, modelo: str = "padrao") -> str:
    """Gera texto de mensagem pronto e formatado para o WhatsApp do fornecedor."""
    setor = fornecedor.get("SETOR", "") or "Fornecedor"
    empresa = fornecedor.get("EMPRESA", "") or ""
    resp = fornecedor.get("RESPONSÁVEL", "") or ""
    nome_destinatario = resp if resp else (empresa if empresa else f"Equipe {setor}")
    
    noivos = evento.get("noivos", "Casamento")
    data_ev = evento.get("data", "")
    dias = calcular_dias_restantes_evento(evento)
    dias_txt = formatar_texto_dias_restantes(dias)
    
    if modelo == "horarios":
        msg = (
            f"Olá, {nome_destinatario}! Tudo bem? ✨\n\n"
            f"Aqui é da equipe de assessoria e cerimonial do *{noivos}*.\n\n"
            f"Passando para lembrar que *{dias_txt}* para o grande evento (Data: *{data_ev}*)! 💍📅\n\n"
            f"Estamos alinhando o roteiro técnico e a logística do setor *{setor}*. Gostaríamos de confirmar com você:\n"
            f"• Horário previsto de chegada e início da montagem\n"
            f"• Quantidade de profissionais da sua equipe que estarão presentes\n"
            f"• Alguma necessidade técnica de energia, espaço ou logística no local\n\n"
            f"Assim que possível, nos dê esse retorno para integrarmos ao roteiro oficial. Muito obrigado pela parceria e dedicação! 🤝✨"
        )
    elif modelo == "pendencias":
        msg = (
            f"Olá, {nome_destinatario}! Tudo bem? 📝\n\n"
            f"Aqui é da equipe de assessoria do *{noivos}*.\n\n"
            f"Lembrando que *{dias_txt}* para a data do casamento (*{data_ev}*)! 💍\n\n"
            f"Estamos realizando a conferência final dos contratos, dados e comprovantes do setor *{setor}*. "
            f"Caso haja alguma pendência documental ou contratual para regularizarmos, favor nos enviar por aqui.\n\n"
            f"Estamos à disposição para o que precisar! 🤝"
        )
    else:  # padrao
        msg = (
            f"Olá, {nome_destinatario}! Tudo bem? ✨\n\n"
            f"Aqui é da equipe de assessoria e cerimonial do *{noivos}*.\n\n"
            f"Passando para avisar que *{dias_txt}* para o grande dia! 💍📅\n\n"
            f"🗓️ *Data do Evento:* {data_ev}\n"
            f"🏢 *Setor / Serviço:* {setor}\n\n"
            f"Estamos alinhando todos os detalhes para garantir que tudo ocorra com perfeição e pontualidade. "
            f"Se você precisar de qualquer informação, apoio ou alinhamento com a nossa equipe, estamos à total disposição!\n\n"
            f"Contamos com você para tornar esse momento mágico e inesquecível! 🌟"
        )
    return msg


def gerar_link_whatsapp(telefone: str, mensagem: str) -> str:
    """Gera o link universal da API do WhatsApp com mensagem pré-codificada."""
    import urllib.parse
    num_limpo = limpar_telefone_whatsapp(telefone)
    if not num_limpo:
        return ""
    texto_encoded = urllib.parse.quote(mensagem)
    return f"https://api.whatsapp.com/send?phone={num_limpo}&text={texto_encoded}"


