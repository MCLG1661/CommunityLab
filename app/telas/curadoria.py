"""Tela Curadoria - Revisão e decisão sobre rascunhos com controles separados."""

from app.locale_ui import english as _english, labels
import streamlit as st

from services import data_service as svc
from state import campo, definir, historia_por_id, ir_para, valor
from app.styles import avatar, cabecalho, caixa, chip, conferencia_da_citacao_editada, conferencia_do_texto_case_editado, destacar, eh_case, esc, md, topbar

try:  # st.dialog existe a partir da 1.37; antes era experimental
    _dialogo = st.dialog
except AttributeError:  # pragma: no cover
    _dialogo = st.experimental_dialog


def _chave(hid, aid, nome_campo):
    return f"c:{hid}:{aid}:{nome_campo}"


def _pacote_principal():
    """Pacote do lote no bucket (o que carrega as histórias, não a evidência)."""
    ss = st.session_state
    for pacote in ss.get("pacotes_oci") or []:
        caminho = str(pacote.get("caminho") or "")
        if caminho and "evidencia" not in caminho:
            return pacote
    return None


def _persistir():
    """Grava as decisões no pacote do lote.

    Falha não apaga a decisão: ela segue na sessão e a tela mostra o erro, em
    vez de dar a gravação como feita.
    """
    ss = st.session_state
    pacote = _pacote_principal()
    if pacote is None or not ss.get("historias"):
        return
    resultado = svc.salvar_decisoes(
        ss.lote_id,
        pacote["caminho"],
        ss.historias,
        {
            "status_curadoria": ss.status_curadoria,
            "validacao_factual": ss.validacao_factual,
            "autorizacao": ss.autorizacao,
            "observacoes": ss.observacoes,
            "motivos": ss.motivos,
        },
        edicoes=dict(ss.get("dados") or {}),
    )
    if resultado.get("ok"):
        ss.erro_curadoria = ""
    else:
        ss.erro_curadoria = (
            "Decisão registrada nesta sessão, mas não gravada no bucket: "
            f"{resultado.get('motivo') or 'motivo não informado'}"
        )


def _hidratar_decisoes():
    """Traz de volta as decisões gravadas no pacote, quando a sessão está vazia."""
    ss = st.session_state
    if ss.get("status_curadoria") or ss.get("validacao_factual") or ss.get("autorizacao"):
        return
    pacote = _pacote_principal()
    if pacote is None:
        return
    decisoes = svc.ler_decisoes(pacote["caminho"])
    for chave, decisao in decisoes.items():
        ss.validacao_factual[chave] = decisao["validacao_factual"]
        status = decisao["status_curadoria"]
        ss.status_curadoria[chave] = status
        ss.autorizacao[chave] = decisao["autorizacao"]
        # O parecer volta para o campo do status gravado. Sem isso, uma
        # rejeição reaberta vira observação de ajuste e o defeito reaparece.
        campo = svc.campo_do_parecer(status)
        if decisao["parecer"] and campo == "observacoes":
            ss.observacoes[chave] = decisao["parecer"]
        elif decisao["parecer"] and campo == "motivos":
            ss.motivos[chave] = decisao["parecer"]


def _aprovar(hid, aid):
    ss = st.session_state
    chave = f"{hid}:{aid}"
    ss.status_curadoria[chave] = "aprovado"
    ss.status_ativos[chave] = "aprovado"  # legado
    _persistir()
    ss.toast = "Rascunho aprovado. Nenhum conteúdo foi publicado."


def _solicitar_ajustes(hid, aid, obs):
    ss = st.session_state
    chave = f"{hid}:{aid}"
    ss.status_curadoria[chave] = "ajustes"
    ss.observacoes[chave] = obs
    _persistir()
    ss.toast = "Ajustes solicitados. Revise novamente após correções."


def _desfazer(hid, aid):
    ss = st.session_state
    chave = f"{hid}:{aid}"
    ss.status_curadoria[chave] = "rascunho"
    ss.status_ativos[chave] = "rascunho"  # legado
    ss.validacao_factual[chave] = "pendente"
    ss.autorizacao[chave] = "nao_registrada"
    ss.motivos.pop(chave, None)
    ss.observacoes.pop(chave, None)
    _persistir()
    ss.toast = "Decisão desfeita. O ativo voltou para rascunho."


@_dialogo("Rejeitar este rascunho?")
def _dialogo_rejeitar(hid, aid, nome_ativo, autor):
    ss = st.session_state
    chave = f"{hid}:{aid}"
    st.write((f'O {nome_ativo.lower()} of {autor} will be marked as rejected and will not be ready for use by the team.' if _english() else f"O {nome_ativo.lower()} de {autor} será marcado como rejeitado e não ficará pronto para uso pelo time."))
    st.caption(('The original message and evidence will be preserved.' if _english() else "A mensagem original e as evidências serão preservadas."))
    motivo = st.text_area(('Reason for rejection (optional)' if _english() else "Motivo da rejeição (opcional)"), placeholder=('Tell me why this draft should not be used.' if _english() else "Conte por que este rascunho não deve ser usado."))
    c1, c2 = st.columns(2)
    if c1.button(('Cancel' if _english() else "Cancelar")):
        st.rerun()
    if c2.button(('Confirm rejection' if _english() else "Confirmar rejeição"), type="primary"):
        ss.status_curadoria[chave] = "rejeitado"
        ss.status_ativos[chave] = "rejeitado"  # legado
        ss.motivos[chave] = motivo.strip()
        _persistir()
        ss.toast = "Rascunho rejeitado."
        st.rerun()


@_dialogo("Solicitar ajustes?")
def _dialogo_ajustes(hid, aid, nome_ativo):
    ss = st.session_state
    chave = f"{hid}:{aid}"
    st.write((f"O {nome_ativo.lower()} will be marked 'Solicited' and can be re-reviewed." if _english() else f"O {nome_ativo.lower()} será marcado como 'Ajustes solicitados' e poderá ser revisado novamente."))
    obs = st.text_area(('Comments on the necessary adjustments' if _english() else "Observações sobre os ajustes necessários"),
                       placeholder=('Describe what changes are needed...' if _english() else "Descreva quais mudanças são necessárias..."),
                       height=100)
    c1, c2 = st.columns(2)
    if c1.button(('Cancel' if _english() else "Cancelar")):
        st.rerun()
    if c2.button(('Confirm' if _english() else "Confirmar"), type="primary"):
        _solicitar_ajustes(hid, aid, obs)
        st.rerun()


def _regenerar(hid, aid):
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
    ss.toast = "Novo rascunho gerado. Revise antes de aprovar."


def _alternar_copia():
    st.session_state.mostrar_copia = not st.session_state.mostrar_copia


def _preview_card(titulo, frase, autor):
    md(f'<div class="cl-cardativo"><div class="one">ONE<small>Oracle Next Education</small></div>'
       f'<div class="tit">{esc(titulo)}</div><div class="aut">{esc(autor)}</div>'
       f'<div style="margin-top:10px;">"{esc(frase)}"</div></div>')


def _coluna_rascunhos(h, ativo, status):
    hid, aid = h["id"], ativo["id"]
    editavel = status in ["rascunho", "ajustes"]
    if ativo["tipo"] == "texto":
        if ativo.get("titulo"):
            st.caption(ativo["titulo"])
        campo(st.text_area, ('Case text' if _english() else "Texto do case") if "Case" in ativo["nome"] else ('Text' if _english() else "Texto"),
              _chave(hid, aid, "texto"), ativo["campos"]["texto"], height=240, disabled=not editavel)
        texto_atual = valor(_chave(hid, aid, "texto"), "")
        if eh_case(ativo):
            conferencia_do_texto_case_editado(texto_atual, h)
        st.caption((f'{len(texto_atual)} characters' if _english() else f"{len(texto_atual)} caracteres"))
        copiavel = texto_atual
    elif ativo["tipo"] == "testemunho":
        campo(st.text_input, ('Title' if _english() else "Título"), _chave(hid, aid, "titulo"), ativo["campos"]["titulo"], disabled=not editavel)
        campo(st.text_area, ('Description' if _english() else "Descrição"), _chave(hid, aid, "descricao"), ativo["campos"]["descricao"], height=100, disabled=not editavel)
        campo(st.text_area, ('Quote' if _english() else "Citação"), _chave(hid, aid, "citacao"), ativo["campos"]["citacao"], height=60, disabled=not editavel)
        conferencia_da_citacao_editada(valor(_chave(hid, aid, "citacao"), ""), h, st.session_state.interacoes)
        total = len(valor(_chave(hid, aid, "titulo"), "")) + len(valor(_chave(hid, aid, "descricao"), "")) + len(valor(_chave(hid, aid, "citacao"), ""))
        st.caption((f'{total} characters in total' if _english() else f"{total} caracteres no total"))
        copiavel = f"{valor(_chave(hid, aid, 'titulo'), '')}\n\n{valor(_chave(hid, aid, 'descricao'), '')}\n\n\"{valor(_chave(hid, aid, 'citacao'), '')}\""
    else:  # card (legado)
        titulo = valor(_chave(hid, aid, "titulo"), ativo["campos"].get("titulo", ""))
        frase = valor(_chave(hid, aid, "frase"), ativo["campos"].get("frase", ""))
        _preview_card(titulo, frase, h["autor"])
        campo(st.text_input, ('Title' if _english() else "Título"), _chave(hid, aid, "titulo"), ativo["campos"].get("titulo", ""), disabled=not editavel)
        campo(st.text_input, ('Highlight Phrase' if _english() else "Frase de destaque"), _chave(hid, aid, "frase"), ativo["campos"].get("frase", ""), disabled=not editavel)
        copiavel = f'{valor(_chave(hid, aid, "titulo"), "")}\n{valor(_chave(hid, aid, "frase"), "")}'
    md(chip("Rascunho gerado por IA", "purple"))
    return copiavel


def render():
    ss = st.session_state
    if not ss.historias:
        topbar()
        cabecalho(
            ('Step 4 of 4 · Decide' if _english() else "Etapa 4 de 4 · Decidir"),
            ('Curation' if _english() else "Curadoria"),
            ('Import interactions to generate drafts and make editorial decisions.' if _english() else "Importe interações para gerar rascunhos e tomar decisões editoriais."),
        )
        st.info(('There are no stories to cure yet. Choose a source on the Import screen.' if _english() else "Ainda não há histórias para curar. Escolha uma fonte na tela Importação."))
        st.button(('→ Go to Import' if _english() else "→ Ir para Importação"), type="primary", on_click=ir_para, args=("importacao",))
        return

    _hidratar_decisoes()
    hid = ss.historia_atual or ss.historias[0]["id"]
    h = historia_por_id(hid)
    topbar()
    cabecalho(('Step 4 of 4 · Decide' if _english() else "Etapa 4 de 4 · Decidir"), ('Curation' if _english() else "Curadoria"), ('Review, validate and decide on each draft before any publication.' if _english() else "Revise, valide e decida sobre cada rascunho antes de qualquer publicação."))
    aviso_reabertura = ss.pop("aviso_reabertura", "")
    if aviso_reabertura:
        caixa("yellow", (f'<b>Batch reopened</b><br>{esc(aviso_reabertura)}' if _english() else f"<b>Lote reaberto</b><br>{esc(aviso_reabertura)}"))
    if ss.get("erro_curadoria"):
        caixa("red", (f'<b>Decision not recorded in the bucket</b><br>{esc(ss.erro_curadoria)}' if _english() else f"<b>Decisão não gravada no bucket</b><br>{esc(ss.erro_curadoria)}"))
    st.button(('← Back to stories' if _english() else "← Voltar para histórias"), on_click=ir_para, args=("historias",))

    with st.container(border=True):
        a, b, c = st.columns([3, 3, 1.5])
        a.markdown(compactar_avatar(h), unsafe_allow_html=True)
        b.markdown(chip(h["categoria"]) + chip((f'Sentiment: {labels()(h["sentimento"].lower())}' if _english() else f'Sentimento {h["sentimento"].lower()}'), "green"), unsafe_allow_html=True)
        c.markdown((f"""<div style="text-align:right;"><span class="cl-muted">Relevance</span> <span style="font-size:22px;">{h['relevancia']}</span> <span class="cl-muted">/ 100</span></div>""" if _english() else f'<div style="text-align:right;"><span class="cl-muted">Relevância</span> '
                   f'<span style="font-size:22px;">{h["relevancia"]}</span> <span class="cl-muted">/ 100</span></div>'),
                   unsafe_allow_html=True)

    if h.get("testemunho_pendente"):
        st.warning(('Pending testimony: ' if _english() else "Testemunho pendente: ") + h["testemunho_pendente"])
    if h.get("case_pendente"):
        st.warning(('Case pending: ' if _english() else "Case pendente: ") + h["case_pendente"])
    if not h["ativos"]:
        st.info("História preservada para revisão; nenhum ativo elegível disponível.")
        return

    esq, dir_ = st.columns([2, 1])
    nomes = [a_["nome"] for a_ in h["ativos"]]
    with esq:
        with st.container(border=True):
            md(('<b style="font-size:20px;">Draft for revision</b><br><span class="cl-muted">Check the content before deciding.</span>' if _english() else '<b style="font-size:20px;">Rascunho para revisão</b><br><span class="cl-muted">Confira o conteúdo antes de decidir.</span>'))
            escolhido = campo(st.radio, ('Asset type' if _english() else "Tipo de ativo"), f"aba:{hid}", nomes[0], options=nomes, format_func=labels(),
                              horizontal=True, label_visibility="collapsed")
            ativo = next(a_ for a_ in h["ativos"] if a_["nome"] == escolhido)
            aid = ativo["id"]
            chave = f"{hid}:{aid}"
            
            # Status atual dos três controles
            validacao = ss.validacao_factual.get(chave, "pendente")
            status_cur = ss.status_curadoria.get(chave, "rascunho")
            autorizacao = ss.autorizacao.get(chave, "nao_registrada")
            
            copiavel = _coluna_rascunhos(h, ativo, status_cur)
            
            st.divider()
            
            # Três controles independentes
            md(('<b style="font-size:16px;">Decision controls</b>' if _english() else '<b style="font-size:16px;">Controles de decisão</b>'))
            md(('<span class="cl-muted">Three independent dimensions of evaluation</span>' if _english() else '<span class="cl-muted">Três dimensões independentes de avaliação</span>'))
            
            # 1. Validação factual
            md(('<b style="font-size:14px; margin-top:16px;">1. Factual validation</b>' if _english() else '<b style="font-size:14px; margin-top:16px;">1. Validação factual</b>'))
            opcoes_validacao = ["Pendente", "Validada", "Evidências insuficientes", "Contradição não resolvida"]
            map_validacao = {"Pendente": "pendente", "Validada": "validada", 
                            "Evidências insuficientes": "insuficiente", "Contradição não resolvida": "contradicao"}
            validacao_label = {v: k for k, v in map_validacao.items()}[validacao]
            nova_validacao = st.selectbox(('Validation status' if _english() else "Status da validação"), opcoes_validacao,
                                         index=opcoes_validacao.index(validacao_label), format_func=labels(),
                                         key=f"validacao_{chave}",
                                         disabled=status_cur not in ["rascunho", "ajustes"])
            if map_validacao[nova_validacao] != validacao:
                ss.validacao_factual[chave] = map_validacao[nova_validacao]
                _persistir()
                st.rerun()
            
            if validacao == "contradicao":
                caixa("red", ('<b>RG-02:</b> Unresolved Contradiction. Approving button will be disabled until evidence is corrected or validation changed.' if _english() else "<b>RG-02:</b> Contradição não resolvida. O botão Aprovar ficará desabilitado até que as evidências sejam corrigidas ou a validação seja alterada."))
            
            # 2. Curadoria editorial
            md(('<b style="font-size:14px; margin-top:16px;">2. Editorial curatedness</b>' if _english() else '<b style="font-size:14px; margin-top:16px;">2. Curadoria editorial</b>'))
            status_chip = {"rascunho": ("Rascunho", "yellow"), "ajustes": ("Ajustes solicitados", "yellow"),
                          "aprovado": ("Aprovado", "green"), "rejeitado": ("Rejeitado", "red")}
            label, cor = status_chip[status_cur]
            md((f'<span class="cl-muted">Current Status:</span> {chip(label, cor)}' if _english() else f'<span class="cl-muted">Status atual:</span> {chip(label, cor)}'))
            
            # Campo de observações para ajustes
            if status_cur == "ajustes":
                obs = ss.observacoes.get(chave, "")
                if obs:
                    st.info((f'**Remarks:** {obs}' if _english() else f"**Observações:** {obs}"))
            
            # Motivo de rejeição
            if status_cur == "rejeitado":
                motivo = ss.motivos.get(chave, "")
                if motivo:
                    st.caption((f'Reason for rejection: {motivo}' if _english() else f"Motivo da rejeição: {motivo}"))
            
            # 3. Autorização de publicação
            md(('<b style="font-size:14px; margin-top:16px;">3. Publication authorization</b>' if _english() else '<b style="font-size:14px; margin-top:16px;">3. Autorização de publicação</b>'))
            md(('<span class="cl-muted">This content identifies a person. Authorization DOES NOT block editorial approval.</span>' if _english() else '<span class="cl-muted">Este conteúdo identifica uma pessoa. A autorização NÃO bloqueia a aprovação editorial.</span>'))
            
            autorizado = st.checkbox(('Authorization of registered participant' if _english() else "Autorização da participante registrada"),
                                    value=(autorizacao == "registrada"),
                                    key=f"aut_{chave}",
                                    disabled=status_cur not in ["rascunho", "ajustes"])
            if autorizado != (autorizacao == "registrada"):
                ss.autorizacao[chave] = "registrada" if autorizado else "nao_registrada"
                _persistir()
                st.rerun()
            
            # Indicador "Liberado para publicação" (RG-03)
            st.divider()
            liberado = (validacao == "validada" and status_cur == "aprovado" and autorizacao == "registrada")
            if liberado:
                caixa("green", ('✓ <b>Released for publication (RG-03)</b><br>This asset is validated, approved and with registered authorization. The system does not publish automatically - the final decision is your team’s.' if _english() else "✓ <b>Liberado para publicação (RG-03)</b><br>"
                      "Este ativo está validado, aprovado e com autorização registrada. "
                      "O sistema não publica automaticamente - a decisão final é do seu time."))
            elif status_cur == "aprovado":
                if validacao != "validada":
                    caixa("yellow", ('⚠ <b>Approved but pending factual validation</b><br>Complete validation to release for publication.' if _english() else "⚠ <b>Aprovado, mas validação factual pendente</b><br>Complete a validação para liberar para publicação."))
                elif autorizacao != "registrada":
                    caixa("yellow", ('⚠ <b>Approved but not registered authorization</b><br>Register the release authorization for publication.' if _english() else "⚠ <b>Aprovado, mas autorização não registrada</b><br>Registre a autorização para liberar para publicação."))
            
    with dir_:
        # ID da interação (ajuste 1: usa função centralizada)
        from services import data_service as svc
        interacoes_origem = h.get("interacoes_origem", [])
        if interacoes_origem and interacoes_origem[0] > 0:
            id_display = f'interação nº {interacoes_origem[0]}'
        else:
            id_display = "ID não informado"
        
        with st.container(border=True):
            md((f'''<b style="font-size:18px;">Evidence</b><br><b style="font-size:14px;">Original message</b><div class="cl-quote" style="margin:8px 0;">"{destacar(h['mensagem_original'], h['destaques'])}"</div><div class="cl-kv"><span>Channel</span><span>{esc(h['canal'])}</span></div><div class="cl-kv"><span>Author</span><span>{esc(h['autor'])}</span></div><div class="cl-kv"><span>Lot</span><span>{esc(ss.lote_id)}</span></div><div class="cl-kv"><span>Interaction ID</span><span>{id_display}</span></div>''' if _english() else '<b style="font-size:18px;">Evidências</b><br><b style="font-size:14px;">Mensagem original</b>'
               f'<div class="cl-quote" style="margin:8px 0;">"{destacar(h["mensagem_original"], h["destaques"])}"</div>'
               f'<div class="cl-kv"><span>Canal</span><span>{esc(h["canal"])}</span></div>'
               f'<div class="cl-kv"><span>Autor</span><span>{esc(h["autor"])}</span></div>'
               f'<div class="cl-kv"><span>Lote</span><span>{esc(ss.lote_id)}</span></div>'
               f'<div class="cl-kv"><span>ID da interação</span><span>{id_display}</span></div>'))
            if ss.get("proc_origem_analise") == "mock":
                md(chip("Mensagem fictícia"))
        with st.container(border=True):
            fatos = "".join(f'<div style="margin:8px 0;"><span style="color:#10B981;">✓</span> {esc(f)}<br>'
                            f'<span class="cl-muted" style="margin-left:18px;font-size:12px;">Vem da mensagem original</span></div>'
                            for f in h["fatos"])
            md((f'<b style="font-size:18px;">Extracted facts</b>{fatos}' if _english() else f'<b style="font-size:18px;">Fatos extraídos</b>{fatos}'))
        
        # Evidências citadas (ajuste 2: componente compartilhado)
        with st.container(border=True):
            md(('<b style="font-size:18px;">Evidence cited</b>' if _english() else '<b style="font-size:18px;">Evidências citadas</b>'))
            from app.styles import evidencias_citadas
            md(evidencias_citadas(h, ss.interacoes, modo_demonstracao=ss.get("proc_origem_analise") == "mock"))

    st.divider()
    
    # Botões de ação
    b1, b2, b3, b4, b5 = st.columns([1.1, 1.2, 1.2, 1.8, 2.2])
    
    if status_cur in ["rascunho", "ajustes"]:
        # Botão Rejeitar
        if b1.button(('Reject' if _english() else "Rejeitar")):
            _dialogo_rejeitar(hid, aid, ativo["nome"], h["autor"])
        
        # Botão Regenerar
        b2.button(('↻ Regenerate' if _english() else "↻ Regenerar"), on_click=_regenerar, args=(hid, aid))
        
        # Botão Copiar
        b3.button(('Copy' if _english() else "Copiar"), on_click=_alternar_copia)
        
        # Botão Solicitar ajustes
        if b4.button(('Request adjustments' if _english() else "Solicitar ajustes")):
            _dialogo_ajustes(hid, aid, ativo["nome"])
        
        # Botão Aprovar - RG-01: só permite aprovação com validação "validada" + RG-02: bloqueia com contradição
        pode_aprovar = (validacao == "validada")
        razao_bloqueio = ""
        if validacao == "contradicao":
            razao_bloqueio = "Resolva a contradição"
        elif validacao == "pendente":
            razao_bloqueio = "Valide as evidências"
        elif validacao == "insuficiente":
            razao_bloqueio = "Evidências insuficientes"
        
        b5.button(('✓ Approv' if _english() else "✓ Aprovar"), type="primary", disabled=not pode_aprovar, on_click=_aprovar, args=(hid, aid))
        if not pode_aprovar:
            b5.caption(razao_bloqueio)
    else:
        # Após decisão
        b1.button(('Undo' if _english() else "Desfazer"), on_click=_desfazer, args=(hid, aid))
        b3.button(('Copy' if _english() else "Copiar"), on_click=_alternar_copia)
        if status_cur == "aprovado":
            b5.button(('→ Go to History' if _english() else "→ Ir para Histórico"), type="primary", on_click=ir_para, args=("historico",))
        else:
            b5.button(('→ Back' if _english() else "→ Voltar"), type="primary", on_click=ir_para, args=("historias",))
    
    st.caption(('Approving does not publish. Content is only released for publication when: Validated + Passed + Authorization registered (RG-03).' if _english() else "Aprovar não publica. O conteúdo só fica liberado para publicação quando: Validada + Aprovado + Autorização registrada (RG-03)."))
    
    if ss.mostrar_copia:
        st.code(copiavel, language=None)
        st.caption(('Use the icon in the corner of the block to copy.' if _english() else "Use o ícone no canto do bloco para copiar."))


def compactar_avatar(h):
    return (f'{avatar(h["iniciais"])}<b>{esc(h["autor"])}</b><br>'
            f'<span class="cl-muted" style="margin-left:46px;">{esc(h["canal"])} · {esc(h["origem"])}</span>')
