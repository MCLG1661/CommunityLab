"""Tela Dashboard - Visão geral do CommunityLab."""

from app.locale_ui import english as _english
import streamlit as st

from state import contagem_ativos_completa, ir_para, legenda_ativos, resumo_ativos
from app.styles import cabecalho, md, plural, topbar


def _kpi_card(titulo, valor, descricao, tipo="neutro"):
    """Card de KPI com título, valor grande e descrição."""
    cor_icone = {
        "neutro": "#64748B",
        "sucesso": "#10B981",
        "atencao": "#F59E0B",
    }[tipo]
    
    with st.container(border=True):
        md(f'<div style="min-height:120px;">'
           f'<span class="cl-muted" style="font-size:13px;">{titulo}</span>'
           f'<div style="font-size:36px; font-weight:700; color:{cor_icone}; margin:8px 0;">{valor}</div>'
           f'<span class="cl-muted" style="font-size:13px;">{descricao}</span>'
           f'</div>')


def render():
    ss = st.session_state
    topbar()
    cabecalho(
        ('Overview' if _english() else "Visão Geral"),
        "Dashboard",
        ('Track imported interactions, identified stories and AI-generated assets.' if _english() else "Acompanhe as interações importadas, histórias detectadas e ativos gerados pela IA."),
    )
    
    # Métricas principais
    contagem = contagem_ativos_completa(ss.historias, ss.status_curadoria, ss.status_ativos)
    total_ativos = contagem["total"]
    num_canais = len({i["canal"] for i in ss.interacoes})
    
    col1, col2, col3 = st.columns(3)
    
    # Lote reaberto do Histórico: o pacote não guarda as interações, e "0" seria falso.
    sem_interacoes = bool(ss.historias) and not ss.interacoes
    with col1:
        _kpi_card(
            ('Imported interactions' if _english() else "Interações importadas"),
            "—" if sem_interacoes else len(ss.interacoes),
            (f'Not stored in package · Batch {ss.lote_id}' if _english() else f"Não guardadas no pacote · Lote {ss.lote_id}") if sem_interacoes
            else (f"{plural(num_canais, 'canal', 'canais')} · Lot {ss.lote_id}" if _english() else f"{plural(num_canais, 'canal', 'canais')} · Lote {ss.lote_id}"),
            "neutro"
        )
    
    with col2:
        _kpi_card(
            ('Stories detected' if _english() else "Histórias detectadas"),
            len(ss.historias),
            (f"{len({h['categoria'] for h in ss.historias})} categories identified" if _english() else f"{len({h['categoria'] for h in ss.historias})} categorias identificadas"),
            "sucesso"
        )
    
    with col3:
        _kpi_card(
            ('Generated assets' if _english() else "Ativos gerados"),
            total_ativos,
            (f"{contagem['rascunho'] + contagem['ajustes']} awaiting human review · {contagem['aprovado']} approved"
             if _english() else legenda_ativos(contagem)),
            "atencao" if (contagem["rascunho"] + contagem["ajustes"]) > 0 else "sucesso"
        )
    
    # Status dos ativos
    st.write("")
    with st.container(border=True):
        md(('<div style="font-size:18px; font-weight:600; margin-bottom:12px;">Asset status</div>' if _english() else '<div style="font-size:18px; font-weight:600; margin-bottom:12px;">Status dos ativos</div>'))
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            md((f'<div style="text-align:center;"><div style="font-size:28px; font-weight:700; color:#64748B;">{total_ativos}</div><div class="cl-muted">Total generated</div></div>' if _english() else f'<div style="text-align:center;">'
               f'<div style="font-size:28px; font-weight:700; color:#64748B;">{total_ativos}</div>'
               f'<div class="cl-muted">Total gerados</div>'
               f'</div>'))
        
        with col2:
            md((f"""<div style="text-align:center;"><div style="font-size:28px; font-weight:700; color:#F59E0B;">{contagem['rascunho'] + contagem['ajustes']}</div><div class="cl-muted">Awaiting revision</div></div>""" if _english() else f'<div style="text-align:center;">'
               f'<div style="font-size:28px; font-weight:700; color:#F59E0B;">{contagem["rascunho"] + contagem["ajustes"]}</div>'
               f'<div class="cl-muted">Aguardando revisão</div>'
               f'</div>'))
        
        with col3:
            md((f"""<div style="text-align:center;"><div style="font-size:28px; font-weight:700; color:#10B981;">{contagem['aprovado']}</div><div class="cl-muted">Approved</div></div>""" if _english() else f'<div style="text-align:center;">'
               f'<div style="font-size:28px; font-weight:700; color:#10B981;">{contagem["aprovado"]}</div>'
               f'<div class="cl-muted">Aprovados</div>'
               f'</div>'))
        
        with col4:
            md((f"""<div style="text-align:center;"><div style="font-size:28px; font-weight:700; color:#DC2626;">{contagem['rejeitado']}</div><div class="cl-muted">Rejected</div></div>""" if _english() else f'<div style="text-align:center;">'
               f'<div style="font-size:28px; font-weight:700; color:#DC2626;">{contagem["rejeitado"]}</div>'
               f'<div class="cl-muted">Rejeitados</div>'
               f'</div>'))
    
    # Ações rápidas
    st.write("")
    md(('<div style="font-size:18px; font-weight:600; margin-bottom:12px;">Quick actions</div>' if _english() else '<div style="font-size:18px; font-weight:600; margin-bottom:12px;">Ações rápidas</div>'))
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        with st.container(border=True):
            md(('<div style="padding:8px;"><div style="font-size:24px; margin-bottom:8px;">📥</div><div style="font-weight:600; margin-bottom:4px;">Import interactions</div><div class="cl-muted" style="font-size:13px; margin-bottom:12px;">Load community conversations</div></div>' if _english() else '<div style="padding:8px;">'
               '<div style="font-size:24px; margin-bottom:8px;">📥</div>'
               '<div style="font-weight:600; margin-bottom:4px;">Importar interações</div>'
               '<div class="cl-muted" style="font-size:13px; margin-bottom:12px;">Carregar conversas da comunidade</div>'
               '</div>'))
            st.button(('→ Go to Import' if _english() else "→ Ir para Importação"), key="goto_import", on_click=ir_para, args=("importacao",), use_container_width=True)
    
    with col2:
        with st.container(border=True):
            md(('<div style="padding:8px;"><div style="font-size:24px; margin-bottom:8px;">💬</div><div style="font-weight:600; margin-bottom:4px;">See stories</div><div class="cl-muted" style="font-size:13px; margin-bottom:12px;">Explore identified reports</div></div>' if _english() else '<div style="padding:8px;">'
               '<div style="font-size:24px; margin-bottom:8px;">💬</div>'
               '<div style="font-weight:600; margin-bottom:4px;">Ver histórias</div>'
               '<div class="cl-muted" style="font-size:13px; margin-bottom:12px;">Explorar os relatos identificados</div>'
               '</div>'))
            st.button(('→ Go to Stories' if _english() else "→ Ir para Histórias"), key="goto_hist", on_click=ir_para, args=("historias",), use_container_width=True)
    
    with col3:
        with st.container(border=True):
            md(('<div style="padding:8px;"><div style="font-size:24px; margin-bottom:8px;">✅</div><div style="font-weight:600; margin-bottom:4px;">Review assets</div><div class="cl-muted" style="font-size:13px; margin-bottom:12px;">Approving or rejecting drafts</div></div>' if _english() else '<div style="padding:8px;">'
               '<div style="font-size:24px; margin-bottom:8px;">✅</div>'
               '<div style="font-weight:600; margin-bottom:4px;">Revisar ativos</div>'
               '<div class="cl-muted" style="font-size:13px; margin-bottom:12px;">Aprovar ou rejeitar rascunhos</div>'
               '</div>'))
            st.button(('→ Go to Curation' if _english() else "→ Ir para Curadoria"), key="goto_cur", on_click=ir_para, args=("curadoria",),
                     disabled=(contagem['rascunho'] + contagem['ajustes']) == 0, use_container_width=True)
    
    # Rodapé
    st.write("")
    st.caption((f'Demonstration lot {ss.lote_id} · All data is fictitious · The AI suggests, the team decides' if _english() else f"Lote demonstrativo {ss.lote_id} · Todos os dados são fictícios · A IA sugere, o time decide"))
