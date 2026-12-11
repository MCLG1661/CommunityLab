"""CommunityLab · front em Streamlit.

Rodar (na raiz do repositório): streamlit run app/main.py
"""


import sys
from urllib.parse import quote
from pathlib import Path

# Garante a raiz do projeto no sys.path para imports de 'src'.
RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import streamlit as st
from app.locale_ui import english as _english, labels

from state import MENU, campo, init_state, ir_para, reiniciar
from app.styles import injetar_css, md
from app.telas import curadoria, dashboard, estudio, historias, historico, importacao, processamento


CSS_TUBO = """
<style>
.cl-tubo {
    position: relative;
    display: inline-block;
    line-height: 1;
}

.cl-bolha {
    position: absolute;
    top: 12%;
    left: 76%;
    width: 4px;
    height: 4px;
    border-radius: 50%;
    background: #5CE17B;
    pointer-events: none;
    opacity: 0;
    animation: cl-borbulhar 2.8s ease-out infinite;
}

.cl-bolha:nth-of-type(2) {
    animation-delay: 0.25s;
}

.cl-bolha:nth-of-type(3) {
    animation-delay: 0.5s;
}

@keyframes cl-borbulhar {
    0% {
        opacity: 0;
        transform: translate(0, 0) scale(0.6);
    }
    12% {
        opacity: 1;
    }
    48%, 100% {
        opacity: 0;
        transform: translate(4px, -16px) scale(1.2);
    }
}

@media (prefers-reduced-motion: reduce) {
    .cl-bolha {
        animation: none;
    }
}
</style>
"""

st.set_page_config(page_title="CommunityLab", page_icon="🧪", layout="wide")
injetar_css()
st.markdown(CSS_TUBO, unsafe_allow_html=True)
init_state()

ss = st.session_state
TELAS = {
    "dashboard": dashboard.render,
    "importacao": importacao.render,
    "processamento": processamento.render,
    "historias": historias.render,
    "estudio": estudio.render,
    "curadoria": curadoria.render,
    "historico": historico.render,
}

english_menu = {
    "dashboard": "📊  Dashboard", "importacao": "📥  Import",
    "historias": "💬  Stories", "estudio": "✨  Content studio",
    "curadoria": "✅  Curation", "historico": "🗄️  History",
}

with st.sidebar:
    st.radio("Idioma / Language", ["PT", "EN"], horizontal=True, key="cc_language")
    md(
        '<div class="cl-logo">'
        '<span class="cl-tubo" aria-hidden="true">🧪'
        '<span class="cl-bolha"></span>'
        '<span class="cl-bolha"></span>'
        '<span class="cl-bolha"></span>'
        '</span> CommunityLab'
        '</div>'
    )
    md(('<div class="cl-slogan">Real stories. Smart impact.</div>' if _english() else '<div class="cl-slogan">Histórias reais. Impacto inteligente.</div>'))
    md(('<div class="cl-ws"><b>ONE Programme</b><br><small>Oracle Next Education + Alura</small></div>' if _english() else '<div class="cl-ws"><b>Programa ONE</b><br><small>Oracle Next Education + Alura</small></div>'))
    md(('<div class="cl-label">WORKSPACE</div>' if _english() else '<div class="cl-label">ESPAÇO DE TRABALHO</div>'))

    ativo = "importacao" if ss.pagina == "processamento" else ss.pagina
    for chave, rotulo in MENU:
        st.button(
            english_menu.get(chave, rotulo) if _english() else rotulo,
            key=f"nav_{chave}",
            type="primary" if chave == ativo else "secondary",
            on_click=ir_para,
            args=(chave,),
        )

    st.write("")
    md(('<div class="cl-humana"><b>The decision is human.</b><br>AI suggests stories and drafts. Your team reviews them before publication.</div>' if _english() else '<div class="cl-humana"><b>A decisão é humana.</b><br>A IA sugere histórias e rascunhos. Seu time revisa antes de publicar.</div>'))
    md(('<div class="cl-muted" style="margin-top:12px;"><b>CM</b> &nbsp;Community and Marketing<br>Demonstration environment</div>' if _english() else '<div class="cl-muted" style="margin-top:12px;"><b>CM</b> &nbsp;Comunidade e Marketing<br>Ambiente demonstrativo</div>'))

    with st.expander(('⚙️ Demonstration mode' if _english() else "⚙️ Modo demonstração")):
        campo(st.checkbox, ('Simulate error while saving in OCI' if _english() else "Simular erro ao salvar no OCI"), "demo_erro_oci", False)
        campo(
            st.selectbox,
            ('History Display Status' if _english() else "Estado da tela Histórico"),
            "demo_estado_oci",
            "Normal",
            options=historico.ESTADOS_DEMO, format_func=labels(),
        )
        st.button(('Restart demonstration' if _english() else "Reiniciar demonstração"), on_click=reiniciar)

if ss.get("toast"):
    st.toast(ss.toast)
    ss.toast = None

if ss.pagina == "dashboard":
    md(('<div class="cl-hero"><span class="cl-kicker">COMMUNITY INTELLIGENCE / WORKSPACE</span><h2>From listening to impact.</h2><p>Transform interactions into stories and assets, with human review in each publication decision.</p><a href="https://primeperformancedigital.com.br/" target="_blank" rel="noopener noreferrer">Professional portfolio · Prime Performance Digital</a></div>' if _english() else '<div class="cl-hero"><span class="cl-kicker">COMMUNITY INTELLIGENCE / WORKSPACE</span><h2>Da escuta ao impacto.</h2><p>Transforme interações em histórias e ativos, com revisão humana em cada decisão de publicação.</p><a href="https://primeperformancedigital.com.br/" target="_blank" rel="noopener noreferrer">Portfólio profissional · Prime Performance Digital</a></div>'))

TELAS[ss.pagina]()

with st.container(border=True):
    md(('<div class="cl-feedback"><h3>Help us improve CommunityLab</h3><p>Did you find a problem or do you have a suggestion for improvement?</p></div>' if _english() else '<div class="cl-feedback"><h3>Ajude-nos a evoluir o CommunityLab</h3><p>Encontrou um problema ou tem uma sugestão de melhoria?</p></div>'))
    with st.expander(('Send feedback' if _english() else "Enviar feedback")):
        st.caption(('Do not include personal data, community interactions or confidential content.' if _english() else "Não inclua dados pessoais, interações da comunidade ou conteúdo confidencial."))
        categories = {"Erro funcional": "Functional error", "Navegação": "Navigation",
                      "Responsividade": "Responsiveness", "Visualização": "Display",
                      "Sugestão": "Suggestion", "Outro": "Other"} if _english() else {}
        categoria = st.selectbox(('Category' if _english() else "Categoria"), ["Erro funcional", "Navegação", "Responsividade", "Visualização", "Sugestão", "Outro"], format_func=lambda value: categories.get(value, value), key="cl_feedback_category")
        descricao = st.text_area(('Description' if _english() else "Descrição"), max_chars=1500, key="cl_feedback_description")
        consentimento = st.checkbox(('I authorize the use of the report for support and improvement.' if _english() else "Autorizo o uso do relato para suporte e melhoria."), key="cl_feedback_consent")
        if descricao.strip() and consentimento:
            corpo = f"Produto: CommunityLab\nCategoria: {categoria}\nDescrição: {descricao.strip()}"
            if _english():
                corpo = f"Product: CommunityLab\nCategory: {categories.get(categoria, categoria)}\nDescription: {descricao.strip()}"
            st.link_button(('Open Email to Send' if _english() else "Abrir e-mail para enviar"), "mailto:contato@primeperformancedigital.com.br?subject=" + quote("[CommunityLab] Feedback") + "&body=" + quote(corpo))
            st.caption(('Complete sending to your email app. The report is not stored by CommunityLab.' if _english() else "Conclua o envio no seu aplicativo de e-mail. O relato não é armazenado pelo CommunityLab."))
        else:
            st.caption(('Fill out the description and allow the use of the report.' if _english() else "Preencha a descrição e autorize o uso do relato."))
st.caption("CommunityLab · A collaborative Oracle Next Education + Alura project · [Prime Performance Digital portfolio](https://primeperformancedigital.com.br/en/)" if _english() else "CommunityLab · Projeto coletivo Oracle Next Education + Alura · [Portfólio Prime Performance Digital](https://primeperformancedigital.com.br/)")
