"""Tela Estúdio de Conteúdo - Evidências + Edição de rascunhos."""

from app.locale_ui import english as _english, labels
import streamlit as st

from state import campo, definir, historia_por_id, ir_para, valor
from app.styles import avatar, cabecalho, caixa, chip, conferencia_da_citacao_editada, conferencia_do_texto_case_editado, destacar, eh_case, esc, md, topbar


def _chave(hid, aid, nome_campo):
    return f"e:{hid}:{aid}:{nome_campo}"


def _regenerar(hid, aid):
    from services import data_service as svc
    ss = st.session_state
    h = historia_por_id(hid)
    n = ss.regen.get(f"{hid}:{aid}", 0) + 1
    novo = svc.regenerar(h, aid, n)
    if not novo:
        ss.toast = "Sem novas variações para este rascunho. O conteúdo atual foi mantido."
        return
    ss.regen[f"{hid}:{aid}"] = n
    for nome_campo, texto in novo.items():
        definir(_chave(hid, aid, nome_campo), texto)
    # Resetar validação factual para "pendente" ao regenerar (requisito do review)
    chave = f"{hid}:{aid}"
    ss.validacao_factual[chave] = "pendente"
    ss.toast = "Novo rascunho gerado. Revise antes de enviar para curadoria."


def _alternar_copia():
    st.session_state.mostrar_copia = not st.session_state.mostrar_copia


def _enviar_curadoria(hid):
    ss = st.session_state
    # Leva as edições do Estúdio ("e:") para as chaves da Curadoria ("c:").
    # Só copia o que foi aberto no Estúdio; o resto fica com o texto original.
    h = historia_por_id(hid)
    for ativo in (h or {}).get("ativos", []):
        aid = ativo["id"]
        for nome_campo in (ativo.get("campos") or {}):
            origem = _chave(hid, aid, nome_campo)
            if origem in ss.dados:
                ss.dados[f"c:{hid}:{aid}:{nome_campo}"] = ss.dados[origem]
    ss.historia_atual = hid
    ss.mostrar_copia = False
    ss.toast = "Enviado para curadoria. Revise e aprove ou rejeite."
    ir_para("curadoria")


def _coluna_evidencias(h):
    """Coluna esquerda: fatos e evidências originais."""
    ss = st.session_state
    from services import data_service as svc
    
    # ID da interação (ajuste 1: usa função centralizada)
    interacoes_origem = h.get("interacoes_origem", [])
    if interacoes_origem and interacoes_origem[0] > 0:
        id_display = f'interação nº {interacoes_origem[0]}'
    else:
        id_display = "ID não informado"
    
    with st.container(border=True):
        md(('<div style="font-size:18px; font-weight:600; margin-bottom:12px;">Original facts and evidence</div>' if _english() else '<div style="font-size:18px; font-weight:600; margin-bottom:12px;">Fatos e evidências originais</div>'))
        
        # Mensagem original com destaques
        md(('<b style="font-size:14px;">Original message</b>' if _english() else '<b style="font-size:14px;">Mensagem original</b>'))
        md(f'<div class="cl-quote" style="margin:8px 0 12px 0;">"{destacar(h["mensagem_original"], h["destaques"])}"</div>')
        
        # Metadados com ID da interação
        md((f"""<div class="cl-kv"><span>Channel</span><span>{esc(h['canal'])}</span></div>""" if _english() else f'<div class="cl-kv"><span>Canal</span><span>{esc(h["canal"])}</span></div>'))
        md((f"""<div class="cl-kv"><span>Author</span><span>{esc(h['autor'])}</span></div>""" if _english() else f'<div class="cl-kv"><span>Autor</span><span>{esc(h["autor"])}</span></div>'))
        md((f'<div class="cl-kv"><span>Lot</span><span>{esc(ss.lote_id)}</span></div>' if _english() else f'<div class="cl-kv"><span>Lote</span><span>{esc(ss.lote_id)}</span></div>'))
        md((f'<div class="cl-kv"><span>Interaction ID</span><span>{id_display}</span></div>' if _english() else f'<div class="cl-kv"><span>ID da interação</span><span>{id_display}</span></div>'))
        if ss.get("proc_origem_analise") == "mock":
            md(chip("Mensagem fictícia"))
        
        st.divider()
        
        # Fatos extraídos
        md(('<b style="font-size:14px; margin-top:12px;">Extracted facts</b>' if _english() else '<b style="font-size:14px; margin-top:12px;">Fatos extraídos</b>'))
        fatos_html = ""
        for f in h["fatos"]:
            fatos_html += (
                f'<div style="margin:10px 0;">'
                f'<span style="color:#10B981;">✓</span> {esc(f)}<br>'
                f'<span class="cl-muted" style="margin-left:18px; font-size:12px;">Vem da mensagem original</span>'
                f'</div>'
            )
        md(fatos_html)
        
        st.divider()
        
        # Evidências citadas (ajuste 2: componente compartilhado)
        md(('<b style="font-size:14px; margin-top:12px;">Evidence cited</b>' if _english() else '<b style="font-size:14px; margin-top:12px;">Evidências citadas</b>'))
        from app.styles import evidencias_citadas
        md(evidencias_citadas(h, ss.interacoes, modo_demonstracao=ss.get("proc_origem_analise") == "mock"))


def _coluna_conteudo(h):
    """Coluna direita: conteúdo gerado pela IA."""
    hid = h["id"]
    
    if h.get("testemunho_pendente"):
        st.warning(('Pending testimony: ' if _english() else "Testemunho pendente: ") + h["testemunho_pendente"])
    if h.get("case_pendente"):
        st.warning(('Case pending: ' if _english() else "Case pendente: ") + h["case_pendente"])
    if not h["ativos"]:
        st.info("História preservada para revisão; nenhum ativo elegível disponível.")
        return
    with st.container(border=True):
        md(('<div style="font-size:18px; font-weight:600; margin-bottom:12px;">Content generated by the AI</div>' if _english() else '<div style="font-size:18px; font-weight:600; margin-bottom:12px;">Conteúdo gerado pela IA</div>'))
        
        # Abas por tipo de ativo
        nomes = [a["nome"] for a in h["ativos"]]
        escolhido = campo(st.radio, ('Asset type' if _english() else "Tipo de ativo"), f"aba_estudio:{hid}", nomes[0], options=nomes, format_func=labels(),
                          horizontal=True, label_visibility="collapsed")
        
        ativo = next(a for a in h["ativos"] if a["nome"] == escolhido)
        aid = ativo["id"]
        
        # Selo "Gerado por IA"
        md(f'<div style="text-align:right; margin-bottom:8px;">{chip("Gerado por IA", "purple")}</div>')
        
        # Conteúdo editável
        if ativo["tipo"] == "testemunho":
            campo(st.text_input, ('Title' if _english() else "Título"), _chave(hid, aid, "titulo"), ativo["campos"]["titulo"])
            campo(st.text_area, ('Description' if _english() else "Descrição"), _chave(hid, aid, "descricao"), ativo["campos"]["descricao"], height=120)
            campo(st.text_area, ('Quote' if _english() else "Citação"), _chave(hid, aid, "citacao"), ativo["campos"]["citacao"], height=60)
            conferencia_da_citacao_editada(valor(_chave(hid, aid, "citacao"), ""), h, st.session_state.interacoes)
            
            # Contador de caracteres
            titulo = valor(_chave(hid, aid, "titulo"), "")
            descricao = valor(_chave(hid, aid, "descricao"), "")
            citacao = valor(_chave(hid, aid, "citacao"), "")
            total = len(titulo) + len(descricao) + len(citacao)
            st.caption((f'{total} characters in total' if _english() else f"{total} caracteres no total"))
            
            copiavel = f"{titulo}\n\n{descricao}\n\n\"{citacao}\""
        elif ativo["tipo"] == "card":
            campos_card = ativo.get("campos") or {}
            campo(st.text_input, ('Title' if _english() else "Título"), _chave(hid, aid, "titulo"), campos_card.get("titulo", ""))
            campo(st.text_input, ('Highlight Phrase' if _english() else "Frase de destaque"), _chave(hid, aid, "frase"), campos_card.get("frase", ""))
            titulo = valor(_chave(hid, aid, "titulo"), "")
            frase = valor(_chave(hid, aid, "frase"), "")
            st.caption((f'{len(titulo) + len(frase)} characters in total' if _english() else f"{len(titulo) + len(frase)} caracteres no total"))
            copiavel = f"{titulo}\n{frase}"
        elif ativo["tipo"] == "texto":
            if ativo.get("titulo"):
                st.caption(ativo["titulo"])
            texto_campo = ativo["campos"].get("texto", "")
            rotulo_texto = ("Case study text" if _english() else "Texto do case") if "Case" in ativo["nome"] else ("Text" if _english() else "Texto")  # mesma regra da Curadoria
            campo(st.text_area, rotulo_texto, _chave(hid, aid, "texto"), texto_campo, height=300)
            texto = valor(_chave(hid, aid, "texto"), "")
            if eh_case(ativo):
                conferencia_do_texto_case_editado(texto, h)
            st.caption((f'{len(texto)} characters' if _english() else f"{len(texto)} caracteres"))
            copiavel = texto
        else:
            st.warning((f"Asset type not supported in Studio: {ativo['tipo']}" if _english() else f"Tipo de ativo não suportado no Estúdio: {ativo['tipo']}"))
            copiavel = ""
        
        st.divider()
        
        # Fontes do conteúdo
        md(('<b style="font-size:14px; margin-top:12px;">Sources of this content</b>' if _english() else '<b style="font-size:14px; margin-top:12px;">Fontes deste conteúdo</b>'))
        if "fontes" in ativo:
            fontes_html = ""
            for fonte in ativo["fontes"]:
                fontes_html += (
                    f'<div style="margin:10px 0; padding:10px; background:#F8FAFC; border-radius:6px; border:1px solid #E2E8F0;">'
                    f'<div style="font-weight:500; margin-bottom:4px;">{esc(fonte["afirmacao"])}</div>'
                    f'<div class="cl-muted" style="font-size:12px; margin-bottom:4px;">→ Baseado em: {esc(fonte["fato"])}</div>'
                    f'<div class="cl-muted" style="font-size:12px;">→ Trecho: "<mark>{esc(fonte["trecho"])}</mark>"</div>'
                    f'</div>'
                )
            md(fontes_html)
        else:
            st.caption(('Trackability not available for this type of asset.' if _english() else "Rastreabilidade não disponível para este tipo de ativo."))
        
        # Botões de ação
        st.write("")
        col1, col2, col3 = st.columns([1.5, 1.2, 2.8])
        col1.button(('↻ Regenerate' if _english() else "↻ Regenerar"), key=f"regen_estudio_{hid}_{aid}", on_click=_regenerar, args=(hid, aid),
                   use_container_width=True)
        col2.button(('Copy' if _english() else "Copiar"), key=f"copy_estudio_{hid}_{aid}", on_click=_alternar_copia, use_container_width=True)
        col3.button(('→ Send for review' if _english() else "→ Enviar para curadoria"), key=f"enviar_{hid}", on_click=_enviar_curadoria, args=(hid,),
                   type="primary", use_container_width=True)
        
        if st.session_state.mostrar_copia:
            st.code(copiavel, language=None)
            st.caption(('Use the icon in the corner of the block to copy.' if _english() else "Use o ícone no canto do bloco para copiar."))


def render():
    ss = st.session_state
    if not ss.historias:
        topbar()
        cabecalho(
            ('Step 3 of 4 · Review' if _english() else "Etapa 3 de 4 · Revisar"),
            ('Content Studio' if _english() else "Estúdio de Conteúdo"),
            ('Import interactions to analyze evidence and edit drafts.' if _english() else "Importe interações para analisar evidências e editar rascunhos."),
        )
        st.info(('No stories yet. Choose a source on the Import screen.' if _english() else "Ainda não há histórias. Escolha uma fonte na tela Importação."))
        st.button(('→ Go to Import' if _english() else "→ Ir para Importação"), type="primary", on_click=ir_para, args=("importacao",))
        return

    # Se não há história selecionada, pega a primeira
    hid = ss.get("historia_atual") or ss.historias[0]["id"]
    h = historia_por_id(hid)
    
    if not h:
        st.error(('Story not found.' if _english() else "História não encontrada."))
        st.button(('← Back to stories' if _english() else "← Voltar para histórias"), on_click=ir_para, args=("historias",))
        return
    
    topbar()
    cabecalho(
        ('Step 3 of 4 · Review' if _english() else "Etapa 3 de 4 · Revisar"),
        ('Content Studio' if _english() else "Estúdio de Conteúdo"),
        ('View the original evidence and edit the drafts generated by the AI before sending it to curated.' if _english() else "Visualize as evidências originais e edite os rascunhos gerados pela IA antes de enviar para curadoria."),
    )
    
    st.button(('← Back to stories' if _english() else "← Voltar para histórias"), on_click=ir_para, args=("historias",))
    
    # Cabeçalho da história
    with st.container(border=True):
        esq, dir_ = st.columns([3, 1])
        with esq:
            md(f'{avatar(h["iniciais"])}<b>{esc(h["autor"])}</b><br>'
               f'<span class="cl-muted" style="margin-left:46px;">{esc(h["canal"])} · {esc(h["origem"])}</span>')
        with dir_:
            md((f"""<div style="text-align:right;"><span class="cl-muted">Relevance</span> <span style="font-size:22px; font-weight:600;">{h['relevancia']}</span><span class="cl-muted"> / 100</span></div>""" if _english() else f'<div style="text-align:right;">'
               f'<span class="cl-muted">Relevância</span> '
               f'<span style="font-size:22px; font-weight:600;">{h["relevancia"]}</span>'
               f'<span class="cl-muted"> / 100</span></div>'))
        
        sentimento = h["sentimento"].lower()
        md(f'<div style="margin-left:46px; margin-top:8px;">'
           f'{chip(h["categoria"])}{chip("Sentimento " + sentimento, "green")}</div>')
    
    # Duas colunas: evidências à esquerda, conteúdo à direita
    esq, dir_ = st.columns([1, 1])
    
    with esq:
        _coluna_evidencias(h)
    
    with dir_:
        _coluna_conteudo(h)
    
    # Aviso
    st.caption(('The Studio serves to read evidence and edit drafts. The decision to approve or reject happens in the Curation.' if _english() else "O Estúdio serve para LER evidências e EDITAR rascunhos. A decisão de aprovar ou rejeitar acontece na Curadoria."))
