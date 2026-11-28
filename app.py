import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import os
import json
import html
import shared

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE CONFIG (DINÂMICO PARA PREVIEW DE NOIVOS)
# ═══════════════════════════════════════════════════════════════════════════════
noivos_nome = ""
try:
    ev_param = st.query_params.get("evento") or st.query_params.get("ev") or st.query_params.get("token") or st.query_params.get("acesso")
    if ev_param:
        noivos_nome = shared.obter_nome_noivos_por_token(ev_param)
except Exception:
    pass

if noivos_nome:
    if "casamento" in noivos_nome.lower():
        titulo_final = f"💍 {noivos_nome} — AT Cerimonial"
    else:
        titulo_final = f"💍 Casamento {noivos_nome} — AT Cerimonial"
else:
    titulo_final = "💍 AT Cerimonial — Portal dos Noivos"

st.set_page_config(
    page_title=titulo_final,
    page_icon="💍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════════════════════════════════════
# PREVENIR TRADUÇÃO AUTOMÁTICA (CHROME/EDGE/SAFARI)
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<meta name="google" content="notranslate">', unsafe_allow_html=True)
components.html("""
<script>
    const desativarTraducao = () => {
        const html = window.parent.document.documentElement;
        const body = window.parent.document.body;
        if (html) {
            html.setAttribute('translate', 'no');
            html.classList.add('notranslate');
        }
        if (body) {
            body.setAttribute('translate', 'no');
            body.classList.add('notranslate');
        }
    };
    desativarTraducao();
    window.parent.addEventListener('DOMContentLoaded', desativarTraducao);
    setTimeout(desativarTraducao, 500);
    setTimeout(desativarTraducao, 1500);

    // MÁSCARA DE DATA AUTOMÁTICA
    const aplicarMascaraData = () => {
        const labels = window.parent.document.querySelectorAll('label');
        for (const label of labels) {
            if (label.textContent.trim() === 'Data') {
                const container = label.closest('[data-testid="stTextInput"]');
                if (container) {
                    const input = container.querySelector('input');
                    if (input && !input.dataset.masked) {
                        input.dataset.masked = "true";
                        input.placeholder = "DD/MM/AAAA";
                        
                        const nativeInputValueSetter = Object.getOwnPropertyDescriptor(window.parent.HTMLInputElement.prototype, "value").set;
                        
                        input.addEventListener('input', function(e) {
                            let value = e.target.value.replace(/\D/g, '');
                            if (value.length > 8) {
                                value = value.slice(0, 8);
                            }
                            let formatted = '';
                            if (value.length > 0) {
                                formatted += value.slice(0, 2);
                            }
                            if (value.length > 2) {
                                formatted += '/' + value.slice(2, 4);
                            }
                            if (value.length > 4) {
                                formatted += '/' + value.slice(4, 8);
                            }
                            
                            if (e.target.value === formatted) {
                                return;
                            }
                            
                            nativeInputValueSetter.call(e.target, formatted);
                            e.target.dispatchEvent(new Event('input', { bubbles: true }));
                        });
                    }
                }
            }
        }
    };

    aplicarMascaraData();
    const observer = new MutationObserver(aplicarMascaraData);
    observer.observe(window.parent.document.body, { childList: true, subtree: true });

    // OCULTAR BADGES DE DEPLOY E AVATAR DO COMMUNITY CLOUD NO DOCUMENTO PAI
    const ocultarBadgesCC = () => {
        try {
            const doc = window.parent.document;
            const badges = doc.querySelectorAll('.viewerBadge_container__1QSob, .styles_viewerBadge__1yB5_, .viewerBadge_link__1S137, [class*="viewerBadge"], [class*="ViewerBadge"], [id*="ViewerBadge"]');
            for (const b of badges) {
                b.style.display = 'none';
                b.style.visibility = 'hidden';
            }
            const deployBtn = doc.querySelector('[data-testid="stAppDeployButton"], button[class*="deploy"]');
            if (deployBtn) {
                deployBtn.style.display = 'none';
                deployBtn.style.visibility = 'hidden';
            }
        } catch(e) {}
    };
    ocultarBadgesCC();
    const observerBadges = new MutationObserver(ocultarBadgesCC);
    observerBadges.observe(window.parent.document.body, { childList: true, subtree: true });

    // CORREÇÃO DO ESPAÇO EM BRANCO NO TOPO (funciona em modo embed e normal)
    // Usa inline styles que têm prioridade máxima sobre qualquer CSS
    const fixarEspacoTopo = () => {
        try {
            const doc = window.parent.document;
            
            // Reduz o padding do block-container principal
            const blockContainer = doc.querySelector('.block-container');
            if (blockContainer) {
                blockContainer.style.setProperty('padding-top', '0px', 'important');
                blockContainer.style.setProperty('margin-top', '0px', 'important');
            }
            
            // Zera padding do wrapper stAppViewBlockContainer
            const appViewBlockContainer = doc.querySelector('[data-testid="stAppViewBlockContainer"]');
            if (appViewBlockContainer) {
                appViewBlockContainer.style.setProperty('padding-top', '0px', 'important');
                appViewBlockContainer.style.setProperty('margin-top', '0px', 'important');
            }
            
            // Zera padding do stMain (presente no modo embed)
            const stMain = doc.querySelector('[data-testid="stMain"]');
            if (stMain) {
                stMain.style.setProperty('padding-top', '0px', 'important');
            }
            
            // Zera padding do stAppView
            const stAppView = doc.querySelector('[data-testid="stAppView"]');
            if (stAppView) {
                stAppView.style.setProperty('padding-top', '0px', 'important');
            }
        } catch(e) {}
    };
    fixarEspacoTopo();
    setTimeout(fixarEspacoTopo, 500);
    setTimeout(fixarEspacoTopo, 1500);
    const observerEspaco = new MutationObserver(fixarEspacoTopo);
    observerEspaco.observe(window.parent.document.body, { childList: true, subtree: true });
</script>
""", height=0, width=0)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

.stApp { background: #F1F5F9; font-family: 'Inter', sans-serif; }

/* Remove o grande espaço em branco no topo gerado pelo Streamlit (modo normal e embed) */
.block-container,
[data-testid="stAppViewBlockContainer"] > div,
[data-testid="stAppViewBlockContainer"] > div > div,
[data-testid="stMainBlockContainer"],
div.block-container {
    padding-top: 0px !important;
    margin-top: 0 !important;
}

/* Modo embed (painel dos clientes) — o header some mas o Streamlit deixa padding extra no stAppView */
[data-testid="stAppView"],
[data-testid="stMain"],
[data-testid="stMainContent"],
.stApp > .stMain,
.stApp > [data-testid="stMain"] {
    padding-top: 0 !important;
    margin-top: 0 !important;
}

/* Garante que o stAppViewBlockContainer também não adicione espaço */
[data-testid="stAppViewBlockContainer"] {
    padding-top: 0 !important;
    margin-top: 0 !important;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div,
section[data-testid="stSidebar"] [data-testid="stSidebarContent"],
section[data-testid="stSidebar"] .block-container {
    background-color: #0B2545 !important;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] small,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] li,
section[data-testid="stSidebar"] a {
    color: #FFFFFF !important;
}

section[data-testid="stSidebar"] .stMarkdown,
section[data-testid="stSidebar"] .stMarkdown > div,
section[data-testid="stSidebar"] .element-container,
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"],
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div,
section[data-testid="stSidebar"] .stCheckbox {
    background-color: transparent !important;
    background:       transparent !important;
}

section[data-testid="stSidebar"] [data-testid="stExpander"],
section[data-testid="stSidebar"] details summary {
    background-color: rgba(255,255,255,0.08) !important;
    border-color: rgba(255,255,255,0.15) !important;
}

/* Selectbox e Inputs na Sidebar */
section[data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="select-control"],
section[data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="select-control"] * {
    background-color: #FFFFFF !important;
    color: #0F172A !important;
}

section[data-testid="stSidebar"] [data-testid="stSelectbox"] svg {
    fill: #0F172A !important;
    color: #0F172A !important;
}

section[data-testid="stSidebar"] input {
    background-color: #FFFFFF !important;
    color: #0F172A !important;
}

/* 1. Alvo exato: O texto do primeiro elemento de cabeçalho do menu (Título Principal) */
[data-testid="stSidebarNav"] div[data-anchored="true"],
[data-testid="stSidebarNav"] span[data-anchored="true"],
[data-testid="stSidebarNav"] div:first-child[data-anchored="true"] {
    font-size: 24px !important;       /* Aumentado de 22px para 24px */
    font-weight: 700 !important;      /* Negrito forte e destacado */
    color: #ffffff !important;        /* Branco puro */
    letter-spacing: 0.5px !important; /* Espaçamento premium */
    padding-bottom: 12px !important;  /* Espaço interno acima da linha */
    border-bottom: 1px solid rgba(255, 255, 255, 0.2) !important; /* Divisor de seção elegante */
    margin-bottom: 8px !important;
}

/* 2. Cria o espaçamento elegante separando o título das abas */
[data-testid="stSidebarNavItems"] {
    margin-top: 20px !important;      /* Afasta a lista de abas para baixo */
}

/* Aumenta o tamanho e espaçamento dos botões/abas da navegação lateral */
[data-testid="stSidebarNavItems"] li a {
    padding-top: 10px !important;     /* Mais espaçoso verticalmente */
    padding-bottom: 10px !important;  
    margin-bottom: 6px !important;    /* Espaçamento elegante entre botões */
    border-radius: 8px !important;    /* Cantos arredondados modernos */
    transition: background-color 0.2s ease !important;
}

/* 3. Aumenta e destaca a fonte dos nomes das abas */
[data-testid="stSidebarNavItems"] span {
    font-size: 16px !important;       /* Fonte ampliada para melhor leitura (antes 14px) */
    font-weight: 500 !important;       /* Texto médio/semi-bold */
    color: rgba(255, 255, 255, 0.9) !important; /* Branco suave de alta visibilidade */
}
/* Força o botão do menu lateral no celular a ficar destacado e visível */
button[data-testid="stSidebarCollapseButton"] {
    background-color: #3b82f6 !important; /* Deixa o botão azul */
    color: white !important;               /* Deixa a seta branca */
    border-radius: 50% !important;         /* Transforma em um círculo */
    width: 45px !important;
    height: 45px !important;
    box-shadow: 0px 4px 10px rgba(0, 0, 0, 0.3) !important; /* Dá relevo */
    position: fixed !important;
    top: 15px !important;
    left: 15px !important;
    z-index: 999999 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
}

button[data-testid="stSidebarCollapseButton"] svg {
    color: white !important;
    fill: white !important;
    width: 22px !important;
    height: 22px !important;
    transform: scale(1.3) !important;
}


div.stButton > button, div.stFormSubmitButton > button {
    background-color: #134074 !important;
    color: #FFFFFF !important;
    border-radius: 6px !important;
    border: none !important;
    font-weight: 600 !important;
    width: 100%;
    transition: background 0.2s;
}
div.stButton > button:hover, div.stFormSubmitButton > button:hover {
    background-color: #0B2545 !important;
}
div.stButton > button *, div.stFormSubmitButton > button * {
    color: #FFFFFF !important;
}

/* Proteção estrita: garante que controles dentro do selectbox nunca herdem estilos de botão */
section[data-testid="stSidebar"] [data-baseweb="select"] button,
section[data-testid="stSidebar"] [data-testid="stSelectbox"] button {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    width: auto !important;
    padding: 0 !important;
    min-height: unset !important;
}

/* Estilo elegante para botões reais do Streamlit na Sidebar */
section[data-testid="stSidebar"] button[data-testid="baseButton-secondary"],
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"],
section[data-testid="stSidebar"] [data-testid="stButton"] button,
section[data-testid="stSidebar"] div.stButton button {
    background-color: #1E293B !important;
    background: #1E293B !important;
    color: #FFFFFF !important;
    border: 1px solid #334155 !important;
    border-radius: 8px !important;
    padding: 8px 12px !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2) !important;
    width: 100% !important;
}

section[data-testid="stSidebar"] button[data-testid="baseButton-secondary"]:hover,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover,
section[data-testid="stSidebar"] [data-testid="stButton"] button:hover,
section[data-testid="stSidebar"] div.stButton button:hover {
    background-color: #334155 !important;
    background: #334155 !important;
    border-color: #475569 !important;
}

section[data-testid="stSidebar"] button[data-testid="baseButton-secondary"] *,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] *,
section[data-testid="stSidebar"] [data-testid="stButton"] button *,
section[data-testid="stSidebar"] div.stButton button * {
    color: #FFFFFF !important;
    font-size: 13px !important;
    font-weight: 600 !important;
}

.alert-row {
    background: #FFF7ED;
    border-left: 4px solid #F97316;
    border-radius: 4px;
    padding: 8px 14px;
    margin-bottom: 6px;
    font-size: 14px;
    color: #0F172A;
}

.bf-field {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 10px 14px;
    margin-bottom: 10px;
    font-size: 14px;
    color: #0F172A;
}
.bf-label { font-size: 11px; font-weight: 700; color: #64748B; text-transform: uppercase; margin-bottom: 4px; }

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 12px 16px;
}

/* Oculta especificamente os botões do canto superior direito do cabeçalho (Fork, GitHub, menu de 3 pontos) */
header[data-testid="stHeader"] a,
header[data-testid="stHeader"] [data-testid="stHeaderOverflowButton"],
header[data-testid="stHeader"] [data-testid="stActionButton"] {
    display: none !important;
    visibility: hidden !important;
}

/* Mantém o cabeçalho no tamanho padrão, mas deixa-o totalmente transparente */
header[data-testid="stHeader"] {
    height: 3.75rem !important;
    min-height: 3.75rem !important;
    overflow: visible !important;
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
}

/* Oculta o selo "Hosted with Streamlit", o avatar de desenvolvedor, o botão Deploy e rodapé do Streamlit no canto inferior direito */
a[class*="viewerBadge"],
a[href*="streamlit.io/cloud"],
a[href*="share.streamlit.io/user"],
[data-testid="stAppDeployButton"],
.stAppDeployButton,
.stDeployButton,
[data-testid="stConnectionStatus"],
div[data-testid="stDecoration"],
footer {
    display: none !important;
    visibility: hidden !important;
}
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# DADOS & SESSION STATE
# ═══════════════════════════════════════════════════════════════════════════════
if "dados" not in st.session_state:
    st.session_state.dados = shared.carregar_dados()
    
    # Garante tokens únicos e seguros para todos os eventos
    _updated = False
    for _ev_id, _ev in st.session_state.dados.get("eventos", {}).items():
        _tok = _ev.get("link_token", "")
        # Se o token for vazio, começar com "ev_" ou for igual ao ev_id
        if not _tok or _tok == _ev_id or _tok.startswith("ev_"):
            _ev["link_token"] = shared.gerar_slug_token(_ev.get("noivos", "evento"), st.session_state.dados["eventos"])
            _updated = True
            
    if _updated:
        shared.salvar_dados(st.session_state.dados)

_ss_defaults = {
    "logado": False, "usuario": None, "tipo_usuario": None, "evento_id": None,
    "edit_forn_ver": 0, "edit_rot_ver": 0, "novo_ev_cred": None, "sel_ev": None,
    "perfil": None,
}
for k, v in _ss_defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# Recupera sessão por link direto do evento (Magic Link com token seguro)
if not st.session_state.logado:
    ev_id_url = st.query_params.get("evento") or st.query_params.get("ev") or st.query_params.get("token") or st.query_params.get("acesso")
    if ev_id_url:
        evento_encontrado_id = None
        for ev_id, ev in st.session_state.dados.get("eventos", {}).items():
            if ev.get("link_token") and ev.get("link_token") == ev_id_url:
                evento_encontrado_id = ev_id
                break
        
        if evento_encontrado_id:
            st.session_state.update(
                logado=True,
                usuario=f"noivos_{evento_encontrado_id}",
                tipo_usuario="cliente",
                perfil="CLIENTE",
                evento_id=evento_encontrado_id,
            )
            st.rerun()
        else:
            st.warning("⚠️ Link de acesso não encontrado ou expirado. Por favor, verifique com o cerimonial.")
else:
    if "session" in st.query_params:
        del st.query_params["session"]

# ═══════════════════════════════════════════════════════════════════════════════
# TELA DE LOGIN
# ═══════════════════════════════════════════════════════════════════════════════
if not st.session_state.logado:
    st.markdown("""
    <style>
    section[data-testid="stSidebar"] { display: none !important; }
    header[data-testid="stHeader"]   { display: none !important; }
    
    /* Fundo degradê sofisticado em tela cheia */
    .stApp {
        background: radial-gradient(circle at 50% 28%, #134074 0%, #0B2545 60%, #06182E 100%) !important;
        background-attachment: fixed !important;
        min-height: 100vh !important;
    }
    
    /* Centralização perfeita vertical e horizontal no viewport */
    .block-container,
    [data-testid="stAppViewBlockContainer"] {
        min-height: 94vh !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        align-items: center !important;
        max-width: 440px !important;
        margin: auto !important;
        padding: 24px 16px !important;
    }

    div[data-testid="stVerticalBlock"] {
        width: 100% !important;
        max-width: 440px !important;
    }

    /* Cabeçalho do Login */
    .login-header {
        text-align: center;
        margin-bottom: 24px;
    }
    .login-logo {
        font-size: 42px;
        line-height: 1;
        margin-bottom: 10px;
        filter: drop-shadow(0 4px 12px rgba(0, 0, 0, 0.4));
    }
    .login-title {
        color: #FFFFFF !important;
        font-size: 28px !important;
        font-weight: 700 !important;
        letter-spacing: 0.5px !important;
        margin: 0 !important;
        padding: 0 !important;
        text-shadow: 0 2px 8px rgba(0,0,0,0.35);
    }
    .login-subtitle {
        color: rgba(255, 255, 255, 0.75) !important;
        font-size: 14px !important;
        margin-top: 6px !important;
        margin-bottom: 0 !important;
        letter-spacing: 0.2px !important;
    }

    /* Card com Glassmorphism elegante (caixa única) */
    form[data-testid="stForm"] {
        background: rgba(15, 23, 42, 0.65) !important;
        backdrop-filter: blur(20px) !important;
        -webkit-backdrop-filter: blur(20px) !important;
        border: 1px solid rgba(255, 255, 255, 0.14) !important;
        border-radius: 16px !important;
        padding: 28px 24px 24px 24px !important;
        box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5) !important;
        width: 100% !important;
    }

    .form-header-title {
        color: #FFFFFF !important;
        font-size: 18px !important;
        font-weight: 600 !important;
        margin: 0 0 4px 0 !important;
        text-align: center !important;
    }
    .form-header-sub {
        color: rgba(255, 255, 255, 0.65) !important;
        font-size: 13px !important;
        margin: 0 0 18px 0 !important;
        text-align: center !important;
    }

    /* Labels dos campos: Branco 100% opaco, nítido e em destaque */
    label,
    label p,
    label div,
    label span,
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] div,
    [data-testid="stWidgetLabel"] span,
    [data-testid="stTextInput"] label,
    [data-testid="stTextInput"] label p {
        color: #FFFFFF !important;
        opacity: 1 !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        margin-bottom: 4px !important;
        text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4) !important;
    }

    /* Caixa dos inputs 100% branca e nítida */
    form[data-testid="stForm"] div[data-baseweb="input"],
    form[data-testid="stForm"] div[data-baseweb="base-input"],
    form[data-testid="stForm"] div[data-baseweb="input"] > div,
    form[data-testid="stForm"] input {
        background-color: #FFFFFF !important;
        background: #FFFFFF !important;
        color: #0F172A !important;
        border-radius: 8px !important;
    }

    form[data-testid="stForm"] div[data-baseweb="input"] {
        border: 1px solid #CBD5E1 !important;
    }

    form[data-testid="stForm"] div[data-baseweb="input"]:focus-within {
        border-color: #3B82F6 !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.25) !important;
    }

    form[data-testid="stForm"] input {
        border: none !important;
        padding: 10px 14px !important;
        font-size: 14px !important;
    }

    /* Ícone de mostrar/ocultar senha */
    form[data-testid="stForm"] div[data-baseweb="input"] button,
    form[data-testid="stForm"] div[data-baseweb="input"] svg {
        color: #64748B !important;
        fill: #64748B !important;
        background: transparent !important;
        box-shadow: none !important;
    }

    /* Botão Entrar no Painel com alto destaque */
    div.stFormSubmitButton > button,
    form button,
    form button[kind="primaryFormSubmit"],
    form button[kind="secondaryFormSubmit"],
    form button[data-testid="stBaseButton-primary"],
    form button[data-testid="stBaseButton-secondary"],
    form button[data-testid="baseButton-secondary"] {
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
        background-color: #2563EB !important;
        color: #FFFFFF !important;
        opacity: 1 !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 12px 16px !important;
        font-size: 15px !important;
        font-weight: 700 !important;
        letter-spacing: 0.3px !important;
        margin-top: 16px !important;
        width: 100% !important;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.45) !important;
        transition: all 0.2s ease !important;
        cursor: pointer !important;
    }
    div.stFormSubmitButton > button:hover,
    form button:hover {
        background: linear-gradient(135deg, #1D4ED8 0%, #1E40AF 100%) !important;
        box-shadow: 0 6px 20px rgba(37, 99, 235, 0.65) !important;
        transform: translateY(-1px) !important;
    }
    div.stFormSubmitButton > button *,
    form button * {
        color: #FFFFFF !important;
        font-size: 15px !important;
        font-weight: 700 !important;
    }

    /* Rodapé */
    .login-footer {
        text-align: center;
        font-size: 12px;
        color: rgba(255, 255, 255, 0.5) !important;
        margin-top: 22px;
        letter-spacing: 0.2px;
    }
    </style>
    """, unsafe_allow_html=True)

    st.html("""
    <script>
    function obterToken() {
        let token = null;
        try {
            token = localStorage.getItem('at_ev_token');
        } catch(e) {}
        if (!token) {
            try {
                const name = "at_ev_token=";
                const ca = document.cookie.split(';');
                for(let i = 0; i < ca.length; i++) {
                    let c = ca[i].trim();
                    if (c.indexOf(name) == 0) {
                        token = c.substring(name.length, c.length);
                        break;
                    }
                }
            } catch(e) {}
        }
        return token;
    }

    function limparToken() {
        try {
            localStorage.removeItem('at_ev_token');
        } catch(e) {}
        try {
            document.cookie = "at_ev_token=;expires=Thu, 01 Jan 1970 00:00:00 UTC;path=/;SameSite=Lax;Secure";
        } catch(e) {}
    }

    const urlParams = new URLSearchParams(window.location.search);
    
    // Remove embed=true da URL se estiver presente (limpeza do modo antigo)
    if (urlParams.has('embed')) {
        urlParams.delete('embed');
        urlParams.delete('embed_options');
        const newUrl = window.location.pathname + (urlParams.toString() ? '?' + urlParams.toString() : '');
        window.history.replaceState({}, document.title, newUrl);
        window.location.href = newUrl;
    }
    
    if (urlParams.get('logout') === '1') {
        limparToken();
        const cleanUrl = window.location.protocol + "//" + window.location.host + window.location.pathname;
        window.history.replaceState({}, document.title, cleanUrl);
    } else if (urlParams.has('ev') || urlParams.has('evento') || urlParams.has('token') || urlParams.has('acesso')) {
        // Se a URL contém o token de evento mas caiu aqui na tela de login, significa que o token é inválido
        // Limpamos o token salvo para evitar loop de redirecionamento infinito.
        limparToken();
    } else {
        const savedToken = obterToken();
        if (savedToken) {
            window.location.href = window.location.pathname + "?ev=" + savedToken;
        }
    }
    </script>
    """, unsafe_allow_javascript=True)

    st.markdown(
        "<div class='login-header'>"
        "<div class='login-logo'>💍</div>"
        "<h1 class='notranslate login-title'>AT Cerimonial</h1>"
        "<p class='login-subtitle'>Gestão Integrada de Eventos</p>"
        "</div>",
        unsafe_allow_html=True,
    )

    with st.form("form_login"):
        st.markdown(
            "<div class='form-header-title'>Acesso Restrito</div>"
            "<div class='form-header-sub'>Entre com suas credenciais para continuar</div>",
            unsafe_allow_html=True
        )
        u = st.text_input("Usuário", key="li_user", placeholder="Digite seu usuário")
        s = st.text_input("Senha", type="password", key="li_pass", placeholder="Digite sua senha")
        submitted = st.form_submit_button("Entrar no Painel", use_container_width=True, type="primary")

    if submitted:
        usr = st.session_state.dados["usuarios"].get(u)
        if usr and usr["senha"] == s:
            st.query_params.clear()
            st.session_state.update(
                logado=True, usuario=u,
                tipo_usuario=usr["tipo"],
                perfil=usr["tipo"].upper(),
                evento_id=usr.get("evento_id"),
            )
            st.rerun()
        else:
            st.error("Usuário ou senha inválidos.")

    st.markdown(
        "<p class='login-footer'>AT Cerimonial © 2026</p>",
        unsafe_allow_html=True,
    )
    st.stop()

is_admin = st.session_state.tipo_usuario == "admin"
evento_atual = shared.get_evento_atual()

# Salva o token no localStorage e cookies para persistência de sessão nos noivos
# Usa components.html(height=0) para não adicionar espaço visual na página do cliente
if st.session_state.get("logado") and st.session_state.get("tipo_usuario") == "cliente":
    try:
        _ev_id = st.session_state.get("evento_id")
        _token = st.session_state.dados["eventos"][_ev_id]["link_token"]
        _token_js = json.dumps(_token)
        components.html(f"""
        <script>
        try {{
            localStorage.setItem('at_ev_token', {_token_js});
        }} catch(e) {{}}
        try {{
            const d = new Date();
            d.setTime(d.getTime() + (30*24*60*60*1000));
            document.cookie = "at_ev_token=" + encodeURIComponent({_token_js}) + ";expires=" + d.toUTCString() + ";path=/;SameSite=Lax;Secure";
        }} catch(e) {{}}
        </script>
        """, height=0, width=0)
    except Exception:
        pass

# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    # --- Rodapé (Mostrado nativamente abaixo do st.navigation) ---
    if is_admin:
        eventos_dict = st.session_state.dados.get("eventos", {})
        lista_ativos = shared.ordenar_eventos_por_proximidade(eventos_dict, incluir_arquivados=False)
        lista_arquivados = shared.ordenar_eventos_por_proximidade(eventos_dict, apenas_arquivados=True)
        lista_todos = lista_ativos + lista_arquivados
        lista_passados_ativos = [eid for eid in lista_ativos if shared.evento_ja_passou(eventos_dict[eid])]

        def _fmt_ev_label(x):
            ev_i = eventos_dict[x]
            base = f"{ev_i['noivos']} ({ev_i['data']})" if ev_i.get("data") else ev_i["noivos"]
            return f"📦 {base}" if shared.evento_esta_arquivado(ev_i) else base

        mostrar_arquivados = False
        if lista_arquivados:
            if not lista_ativos:
                mostrar_arquivados = True
                st.caption("Todos os eventos cadastrados estão arquivados.")
            else:
                mostrar_arquivados = st.checkbox(
                    f"📦 Mostrar arquivados ({len(lista_arquivados)})",
                    value=False,
                    key="sb_ver_arquivados",
                )

        lista_ev = lista_todos if mostrar_arquivados else lista_ativos

        if not lista_ev:
            st.warning("Nenhum evento cadastrado.")
            st.session_state.evento_id = None
            st.session_state.sel_ev = None
        else:
            if "sel_ev" not in st.session_state or st.session_state.sel_ev not in lista_ev:
                st.session_state.sel_ev = lista_ev[0]
            if "sb_ev" in st.session_state and st.session_state.sb_ev not in lista_ev:
                del st.session_state["sb_ev"]

            idx_sel = lista_ev.index(st.session_state.sel_ev) if st.session_state.sel_ev in lista_ev else 0

            st.session_state.evento_id = st.selectbox(
                "Evento Ativo" if not mostrar_arquivados else "Evento Selecionado",
                lista_ev,
                index=idx_sel,
                format_func=_fmt_ev_label,
                key="sb_ev",
            )
            st.session_state.sel_ev = st.session_state.evento_id

            # --- Renderização do Link de Cópia para o Admin ---
            st.markdown("<hr style='opacity:.15; margin:14px 0;'>", unsafe_allow_html=True)
            full_link = shared.obter_link_acesso(st.session_state.evento_id)
            full_link_html = html.escape(full_link, quote=True)
            full_link_js = json.dumps(full_link)
            st.markdown("**🔗 Link de Acesso do Casal:**")

            components.html(f"""
            <style>
              * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', sans-serif; }}
              body {{ background: transparent; }}
              .link-container {{
                display: flex;
                align-items: center;
                gap: 8px;
                background: #1E293B;
                border: 1px solid #334155;
                border-radius: 8px;
                padding: 10px 12px;
              }}
              .link-text {{
                flex: 1;
                color: #94A3B8;
                font-family: monospace;
                font-size: 12px;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
                user-select: all;
              }}
              .copy-btn {{
                flex-shrink: 0;
                background: #3B82F6;
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                font-size: 12px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.2s ease;
                display: flex;
                align-items: center;
                gap: 6px;
                white-space: nowrap;
              }}
              .copy-btn:hover {{ background: #2563EB; transform: translateY(-1px); box-shadow: 0 4px 12px rgba(59,130,246,0.4); }}
              .copy-btn:active {{ transform: translateY(0); }}
              .copy-btn.success {{ background: #10B981; box-shadow: 0 4px 12px rgba(16,185,129,0.4); }}
              .copy-btn .icon {{ font-size: 14px; transition: all 0.3s; }}
            </style>
            <div class="link-container">
              <span class="link-text" title="{full_link_html}">{full_link_html}</span>
              <button class="copy-btn" id="copyBtn" onclick="copyLink()">
                <span class="icon">📋</span>
                <span id="btnText">Copiar</span>
              </button>
            </div>
            <script>
              function copyLink() {{
                var link = {full_link_js};
                if (navigator.clipboard && window.isSecureContext) {{
                  navigator.clipboard.writeText(link).then(showSuccess);
                }} else {{
                  var el = document.createElement('textarea');
                  el.value = link;
                  document.body.appendChild(el);
                  el.select();
                  document.execCommand('copy');
                  document.body.removeChild(el);
                  showSuccess();
                }}
              }}
              function showSuccess() {{
                var btn = document.getElementById('copyBtn');
                var txt = document.getElementById('btnText');
                btn.classList.add('success');
                btn.querySelector('.icon').textContent = '✅';
                txt.textContent = 'Copiado!';
                setTimeout(function() {{
                  btn.classList.remove('success');
                  btn.querySelector('.icon').textContent = '📋';
                  txt.textContent = 'Copiar';
                }}, 2000);
              }}
            </script>
            """, height=55)

            if st.button("🔄 Gerar Novo Link Seguro", key="btn_revogar_link", use_container_width=True, help="Cancela o link anterior e gera uma nova chave exclusiva para este casal"):
                ev_selecionado = st.session_state.dados["eventos"][st.session_state.evento_id]
                novo_token = shared.gerar_slug_token(ev_selecionado.get("noivos", "evento"), st.session_state.dados["eventos"])
                ev_selecionado["link_token"] = novo_token
                shared.salvar_dados(st.session_state.dados)
                st.toast("✅ Novo link seguro gerado com sucesso! O link anterior foi invalidado.")
                st.rerun()

            # --- Seções Extras do Administrador ---
            st.markdown("<hr style='opacity:.15; margin:14px 0;'>", unsafe_allow_html=True)
            with st.expander("✏️ Editar Título do Evento"):
                ev_edit_id = st.selectbox(
                    "Selecione o evento para editar:",
                    lista_ev,
                    index=lista_ev.index(st.session_state.evento_id) if st.session_state.evento_id in lista_ev else 0,
                    format_func=lambda x: f"{st.session_state.dados['eventos'][x]['noivos']} ({st.session_state.dados['eventos'][x]['data']})" if st.session_state.dados['eventos'][x].get('data') else st.session_state.dados['eventos'][x]['noivos'],
                    key="sb_edit_ev_select"
                )
                ev_obj = st.session_state.dados["eventos"][ev_edit_id]
                with st.form(f"form_editar_ev_{ev_edit_id}"):
                    novo_nome = st.text_input("Título do Evento (Noivos / Anfitrião)", value=ev_obj.get("noivos", ""))
                    nova_dt = st.text_input("Data do Evento", value=ev_obj.get("data", ""), placeholder="DD/MM/AAAA")
                    if st.form_submit_button("💾 Salvar Alterações", type="primary", use_container_width=True):
                        if novo_nome.strip():
                            ev_obj["noivos"] = novo_nome.strip()
                            if nova_dt.strip():
                                data_limpa = "".join(filter(str.isdigit, nova_dt))
                                if len(data_limpa) == 8:
                                    nova_dt = f"{data_limpa[:2]}/{data_limpa[2:4]}/{data_limpa[4:]}"
                                elif len(data_limpa) == 6:
                                    nova_dt = f"{data_limpa[:2]}/{data_limpa[2:4]}/20{data_limpa[4:]}"
                                ev_obj["data"] = nova_dt.strip()
                            shared.salvar_dados(st.session_state.dados)
                            st.toast("✅ Evento atualizado com sucesso!", icon="🎉")
                            st.rerun()
                        else:
                            st.warning("O título do evento não pode ficar vazio.")

        with st.expander("➕ Criar Novo Evento"):
            with st.form("form_criar_ev", clear_on_submit=True):
                ne_noivos = st.text_input("Noivos", placeholder="Ex: Carla & Lucas")
                ne_data   = st.text_input("Data", placeholder="DD/MM/AAAA")
                criar_ok  = st.form_submit_button("✅ Criar Evento")

            if criar_ok:
                if not (ne_noivos and ne_data):
                    st.warning("Preencha todos os campos.")
                else:
                    data_limpa = "".join(filter(str.isdigit, ne_data))
                    if len(data_limpa) == 8:
                        ne_data = f"{data_limpa[:2]}/{data_limpa[2:4]}/{data_limpa[4:]}"
                    elif len(data_limpa) == 6:
                        ne_data = f"{data_limpa[:2]}/{data_limpa[2:4]}/20{data_limpa[4:]}"

                    ev_id = shared.gerar_ev_id(st.session_state.dados.get("eventos"))
                    novo_ev = shared._novo_evento(ne_noivos, ne_data)
                    novo_ev["link_token"] = shared.gerar_slug_token(ne_noivos, st.session_state.dados["eventos"])
                    
                    st.session_state.dados["eventos"][ev_id] = novo_ev
                    shared.salvar_dados(st.session_state.dados)
                    st.session_state.sel_ev = ev_id
                    st.session_state.novo_ev_cred = {
                        "noivos": ne_noivos, "ev_id": ev_id
                    }
                    st.rerun()

        if st.session_state.novo_ev_cred:
            c = st.session_state.novo_ev_cred
            link_acesso = shared.obter_link_acesso(c['ev_id'])
            st.success(
                f"🎉 Evento de **{c['noivos']}** criado com sucesso!\n\n"
                f"Envie o seguinte link de acesso aos noivos:\n"
                f"[Clique aqui para abrir]({link_acesso})\n\n"
                f"URL de acesso: `{link_acesso}`"
            )
            if st.button("✖ Fechar", key="btn_close_cred"):
                st.session_state.novo_ev_cred = None
                st.rerun()

        with st.expander(f"📦 Arquivar Eventos ({len(lista_passados_ativos)} passado(s))"):
            if lista_passados_ativos:
                st.caption("Eventos cuja data já passou podem ser arquivados para manter sua lista limpa.")
                ev_arq_id = st.selectbox(
                    "Evento passado para arquivar:",
                    lista_passados_ativos,
                    format_func=_fmt_ev_label,
                    key="sb_arq_ev",
                )
                if st.button("📦 Arquivar Evento", key="btn_arq_ev", use_container_width=True):
                    eventos_dict[ev_arq_id]["arquivado"] = True
                    shared.salvar_dados(st.session_state.dados)
                    if st.session_state.sel_ev == ev_arq_id:
                        restantes = [eid for eid in lista_ativos if eid != ev_arq_id]
                        st.session_state.sel_ev = restantes[0] if restantes else (lista_arquivados[0] if lista_arquivados else ev_arq_id)
                        st.session_state.evento_id = st.session_state.sel_ev
                        st.session_state.pop("sb_ev", None)
                    st.toast("📦 Evento arquivado com sucesso!", icon="📦")
                    st.rerun()

                if len(lista_passados_ativos) > 1:
                    if st.button(
                        f"📦 Arquivar Todos os Passados ({len(lista_passados_ativos)})",
                        key="btn_arq_todos_passados",
                        use_container_width=True,
                    ):
                        for eid in lista_passados_ativos:
                            eventos_dict[eid]["arquivado"] = True
                        shared.salvar_dados(st.session_state.dados)
                        restantes = [eid for eid in lista_ativos if eid not in lista_passados_ativos]
                        st.session_state.sel_ev = restantes[0] if restantes else lista_passados_ativos[0]
                        st.session_state.evento_id = st.session_state.sel_ev
                        st.session_state.pop("sb_ev", None)
                        st.toast(f"📦 {len(lista_passados_ativos)} eventos passados arquivados!", icon="📦")
                        st.rerun()
            else:
                st.caption("Nenhum evento passado pendente de arquivamento.")

            if lista_arquivados:
                st.markdown("<hr style='opacity:.15; margin:10px 0;'>", unsafe_allow_html=True)
                st.markdown(f"**Eventos Arquivados ({len(lista_arquivados)})**")
                ev_desarq_id = st.selectbox(
                    "Selecione para restaurar:",
                    lista_arquivados,
                    format_func=_fmt_ev_label,
                    key="sb_desarq_ev",
                )
                if st.button("♻️ Desarquivar Evento", key="btn_desarq_ev", use_container_width=True):
                    eventos_dict[ev_desarq_id]["arquivado"] = False
                    shared.salvar_dados(st.session_state.dados)
                    st.session_state.sel_ev = ev_desarq_id
                    st.session_state.evento_id = ev_desarq_id
                    st.session_state.pop("sb_ev", None)
                    st.toast("♻️ Evento restaurado para os eventos ativos!", icon="✅")
                    st.rerun()

        if len(st.session_state.dados["eventos"]) > 1:
            with st.expander("🗑️ Excluir Evento"):
                ev_del = st.selectbox(
                    "Evento para excluir",
                    lista_todos,
                    format_func=_fmt_ev_label,
                    key="sb_del",
                )
                confirm_del = st.checkbox("Confirmo a exclusão permanente", key="ck_del")
                if st.button("Excluir", key="btn_del"):
                    if confirm_del:
                        st.session_state.dados["usuarios"] = {
                            u: v for u, v in st.session_state.dados["usuarios"].items()
                            if not (v.get("tipo") == "cliente" and v.get("evento_id") == ev_del)
                        }
                        del st.session_state.dados["eventos"][ev_del]
                        shared.salvar_dados(st.session_state.dados)
                        restantes_ativos = shared.ordenar_eventos_por_proximidade(
                            st.session_state.dados["eventos"], incluir_arquivados=False
                        )
                        novo_sel = restantes_ativos[0] if restantes_ativos else list(st.session_state.dados["eventos"].keys())[0]
                        st.session_state.sel_ev = novo_sel
                        st.session_state.evento_id = novo_sel
                        st.rerun()
                    else:
                        st.warning("Marque a confirmação.")

    else:
        ev_cli = shared.get_evento_atual()
        if ev_cli:
            st.markdown(f"**{ev_cli['noivos']}**")
            st.markdown(f"<div style='display:flex; align-items:center; gap:6px; color:#FFFFFF;'>{shared.ICON_CALENDARIO} {html.escape(str(ev_cli.get('data', '')))}</div>", unsafe_allow_html=True)
        else:
            st.warning("Evento não encontrado. Faça login novamente.")

    # --- Botão de Logout comum para ambos ---
    st.markdown("<hr style='opacity:.15; margin:14px 0;'>", unsafe_allow_html=True)
    if st.button("🚪 Sair do Sistema", key="btn_logout"):
        st.query_params.clear()
        st.query_params["logout"] = "1"
        for k in ["logado", "usuario", "tipo_usuario", "evento_id", "sel_ev", "novo_ev_cred"]:
            st.session_state[k] = False if k == "logado" else None
        st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# NAVEGAÇÃO MULTIPÁGINAS NATIVA COM DICIONÁRIO DE SEÇÃO
# ═══════════════════════════════════════════════════════════════════════════════
pag_dashboard = st.Page("paginas/dashboard.py", title="Dashboard", icon=":material/bar_chart:")
pag_briefing = st.Page("paginas/briefing.py", title="Briefing", icon=":material/description:")
pag_cerimonial = st.Page("paginas/checklist_cerimonial.py", title="Checklist Cerimonial", icon=":material/rule:")
pag_noivos = st.Page("paginas/checklist_noivos.py", title="Checklist Noivos", icon=":material/favorite:")
pag_fornecedores = st.Page("paginas/fornecedores.py", title="Fornecedores", icon=":material/store:")
pag_roteiro = st.Page("paginas/roteiro.py", title="Roteiro", icon=":material/schedule:")

lista_paginas = [pag_dashboard, pag_briefing]

if is_admin:
    lista_paginas.append(pag_cerimonial)

lista_paginas.extend([pag_noivos, pag_fornecedores, pag_roteiro])

# O título da chave vira o cabeçalho fixo no topo absoluto do menu lateral!
tipo_exibicao = "Noivos" if st.session_state.tipo_usuario == "cliente" else (st.session_state.tipo_usuario or "").upper()
secao_titulo = f"AT Cerimonial ({tipo_exibicao})"
menu_com_secao = {
    secao_titulo: lista_paginas
}

pg = st.navigation(menu_com_secao)
pg.run()