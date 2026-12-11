

from app.locale_ui import english as _english
import os
import time

import streamlit as st

from services import data_service as svc
from state import contagem_ativos_completa, ir_para, situacao_ativos, valor
from app.styles import PROVEDORES_NOMES, caixa, cabecalho, esc, md, nome_provedor, topbar


ETAPAS = [
    ("Limpeza dos dados", "Normalização dos campos e remoção de duplicatas.", "limpando os dados"),
    ("Análise de sentimento e tópicos", "Classificação das mensagens e dos temas da comunidade.", "analisando sentimento e tópicos"),
    ("Detecção de histórias", "Identificação de relatos com potencial de marketing.", "detectando histórias"),
    ("Extração de fatos e citações", "Separação de evidências e trechos das mensagens de origem.", "extraindo fatos e citações"),
    ("Geração de ativos", "Criação de rascunhos para revisão humana.", "gerando rascunhos"),
    ("Salvando pacotes", "Armazenamento das histórias, evidências e rascunhos.", "salvando pacotes"),
]

STEPS_EN = [
    ("Data cleanup", "Normalize fields and remove duplicates.", "cleaning data"),
    ("Sentiment and topics", "Classify messages and community topics.", "analyzing sentiment and topics"),
    ("Story detection", "Find stories with marketing potential.", "detecting stories"),
    ("Facts and quotes", "Extract evidence and quotes from original messages.", "extracting facts and quotes"),
    ("Content creation", "Create drafts for human review.", "generating drafts"),
    ("Saving packages", "Store stories, evidence and drafts.", "saving packages"),
]

VISUAL = {
    "concluida": ("ico-ok", "✓", "Concluída", "s-ok"),
    "andamento": ("ico-run", "◔", "Em andamento", "s-run"),
    "pendente": ("ico-pen", "", "Pendente", "s-pen"),
    "erro": ("ico-err", "!", "Erro", "s-err"),
}

ATRASO = float(os.environ.get("COMMUNITYLAB_DELAY", "0.9"))

# Provedores de LLM que podem responder a análise (ResultadoLLM.provedor).
PROVEDORES_REAIS = tuple(PROVEDORES_NOMES)


def rotulo_ambiente(origem):
    """Rótulo do Ambiente no resumo do lote.

    "Análise real (Provedor)" diz que a IA rodou de verdade e qual provedor
    respondeu, não que os dados são reais.
    """
    if origem == "mock":
        return "Demonstração"
    if origem in PROVEDORES_REAIS:
        return f"Análise real ({nome_provedor(origem)})"
    return "Não confirmado"


def _retry():
    st.session_state.proc_status = "retry"


def _retomar_processamento():
    ss = st.session_state
    etapas = ss.get("proc_etapas", [])
    analise_concluida = len(etapas) > 1 and etapas[1] == "concluida"
    ss.proc_status = "retry" if analise_concluida else "novo"


def _persistir_progresso(ss, etapas, status=None):
    ss.proc_etapas = list(etapas)
    if status is not None:
        ss.proc_status = status


def _pacotes_confirmados(pacotes):
    return (
        isinstance(pacotes, list)
        and bool(pacotes)
        and all(
            isinstance(p, dict)
            and p.get("status") == "salvo"
            and p.get("persistencia") == "real"
            for p in pacotes
        )
    )


def _salvar_cursor_discord_se_confirmado(pacotes, avisos):
    """Avança o cursor apenas depois da confirmação de todos os pacotes OCI."""
    if not _pacotes_confirmados(pacotes):
        return False

    after_id = svc.after_id_discord(avisos)
    if not after_id:
        return False

    svc.salvar_cursor_discord(after_id)
    return True


def _motivo_falha(pacotes):
    if not isinstance(pacotes, list) or not pacotes:
        return "Nenhum pacote foi confirmado pelo serviço de armazenamento."
    motivos = [
        str(p.get("motivo"))
        for p in pacotes
        if isinstance(p, dict)
        and (p.get("status") != "salvo" or p.get("persistencia") != "real")
        and p.get("motivo")
    ]

    resultado_motivo = "; ".join(dict.fromkeys(motivos)) or f"Nem todos os pacotes foram confirmados em {svc.storage_label()}."
    return resultado_motivo


def _desenhar(etapas, botoes):
    ss = st.session_state
    concluidas = etapas.count("concluida")
    em_andamento = "andamento" in etapas
    com_erro = "erro" in etapas
    pct = round((concluidas + (0.5 if em_andamento else 0)) / len(etapas) * 100)
    acao = next(((STEPS_EN if _english() else ETAPAS)[i][2] for i, e in enumerate(etapas) if e == "andamento"), "")
    pacotes = ss.get("pacotes_oci", [])
    persistido = etapas[5] == "concluida" and _pacotes_confirmados(pacotes)
    origem = ss.get("proc_origem_analise", "")
    demonstrativo = origem == "mock"
    erro_analise = ss.get("proc_erro_etapa") == "analise"

    if com_erro:
        titulo, sub, selo, tom = (
            "Processamento interrompido",
            f"{concluidas} de 6 etapas concluídas · ação necessária",
            "Ação necessária", "red",
        )
    elif persistido and concluidas == len(etapas):
        titulo, sub, selo, tom = "Processamento concluído", "6 de 6 etapas concluídas", "Concluído", "green"
    else:
        titulo, sub, selo, tom = (
            "Analisando suas interações",
            f"{concluidas} de 6 etapas concluídas · {acao}",
            "Em andamento", "purple",
        )

    md(
        (f"""<div style="display:flex;justify-content:space-between;align-items:center;"><span><b>Lot {esc(ss.lote_id)}</b> <span class="cl-muted">/ {esc(ss.arquivo['nome'])}</span></span><span class="chip chip-{tom}">{selo}</span></div>""" if _english() else '<div style="display:flex;justify-content:space-between;align-items:center;">'
        f'<span><b>Lote {esc(ss.lote_id)}</b> <span class="cl-muted">/ {esc(ss.arquivo["nome"])}</span></span>'
        f'<span class="chip chip-{tom}">{selo}</span></div>')
    )
    esq, dir_ = st.columns([2.1, 1])
    with esq:
        with st.container(border=True):
            cor = "#B93A32" if com_erro else "#5B3DF5"
            classe_erro = "erro" if com_erro else ""
            md(
                '<div style="display:flex;justify-content:space-between;font-size:20px;font-weight:600;">'
                f'<span>{titulo}</span><span style="color:{cor};">{pct}%</span></div>'
                f'<div class="cl-progress {classe_erro}"><div style="width:{pct}%"></div></div>'
                f'<div class="cl-muted">{sub}</div>'
            )
            passos = ""
            for (nome, desc, _), estado in zip(STEPS_EN if _english() else ETAPAS, etapas):
                classe, simbolo, rotulo, cor_s = VISUAL[estado]
                if _english():
                    rotulo = {"concluida":"Complete", "andamento":"In progress", "pendente":"Pending", "erro":"Error"}[estado]
                passos += (
                    f'<div class="cl-step"><div class="ico {classe}">{simbolo}</div>'
                    f'<div class="txt"><div class="t">{nome}</div><div class="d">{desc}</div></div>'
                    f'<div class="s {cor_s}">{rotulo}</div></div>'
                )
            md(passos)
    with dir_:
        with st.container(border=True):
            canais = len({i["canal"] for i in ss.interacoes})
            historias_ok = etapas[4] == "concluida"
            historias = ss.get("historias", []) if historias_ok else []
            if historias_ok:
                contagem = contagem_ativos_completa(historias, ss.status_curadoria, ss.status_ativos)
                if persistido:
                    situacao = situacao_ativos(contagem, f"salvos em {svc.storage_label()}")
                elif com_erro:
                    situacao = situacao_ativos(contagem, "gravação não confirmada")
                else:
                    situacao = situacao_ativos(contagem, "aguardando gravação")
            else:
                situacao = "Ativos ainda não gerados"
            ambiente = rotulo_ambiente(origem)
            md(
                (f"""<b style="font-size:17px;">Batch summary</b><hr style="margin:10px 0;border:none;border-top:1px solid #EEF0F4;"><div class="cl-kv"><span>Interactions</span><span>{len(ss.interacoes)}</span></div><div class="cl-kv"><span>Channels</span><span>{canais}</span></div><div class="cl-kv"><span>Origin</span><span>{esc(ss.arquivo['origem'])}</span></div><div class="cl-kv"><span>Environment</span><span>{ambiente}</span></div><hr style="margin:10px 0;border:none;border-top:1px solid #EEF0F4;"><b>{(len(historias) if historias_ok else '–')} identified stories</b><br><span class="cl-muted">{situacao}</span>""" if _english() else '<b style="font-size:17px;">Resumo do lote</b>'
                '<hr style="margin:10px 0;border:none;border-top:1px solid #EEF0F4;">'
                f'<div class="cl-kv"><span>Interações</span><span>{len(ss.interacoes)}</span></div>'
                f'<div class="cl-kv"><span>Canais</span><span>{canais}</span></div>'
                f'<div class="cl-kv"><span>Origem</span><span>{esc(ss.arquivo["origem"])}</span></div>'
                f'<div class="cl-kv"><span>Ambiente</span><span>{ambiente}</span></div>'
                '<hr style="margin:10px 0;border:none;border-top:1px solid #EEF0F4;">'
                f'<b>{len(historias) if historias_ok else "–"} histórias identificadas</b><br>'
                f'<span class="cl-muted">{situacao}</span>')
            )
        with st.container(border=True):
            md(
                ('<b>The next step is to review</b><br><span class="cl-muted">Original messages will be preserved. The generated assets are drafts and will not be automatically published.</span>' if _english() else '<b>O próximo passo é revisar</b><br><span class="cl-muted">'
                'As mensagens originais serão preservadas. Os ativos gerados são rascunhos '
                'e não serão publicados automaticamente.</span>')
            )

    if demonstrativo and etapas[4] == "concluida":
        caixa(
            "gray",
            ('<b>Demonstration data.</b><br>The actual analysis has not been completed. The stories presented are examples and should not be treated as results extracted from imported interactions.' if _english() else "<b>Dados demonstrativos.</b><br>A análise real não foi concluída. "
            "As histórias apresentadas são exemplos e não devem ser tratadas como "
            "resultados extraídos das interações importadas."),
        )

    if com_erro:
        if erro_analise:
            if ss.get("proc_erro_truncada"):
                caixa(
                    "red",
                    ('<b>The analysis exceeded the AI output limit.</b><br>The response was cut short. The batch and interactions remain in this session. Retry the analysis without importing them again.' if _english() else "<b>A análise não coube no limite de saída da IA.</b><br>"
                    "A resposta foi cortada antes do fim. O lote e as interações "
                    "continuam nesta sessão; uma nova tentativa refaz a análise sem "
                    "importar de novo."),
                )
            else:
                caixa("red", "<b>Falha na análise.</b><br>" + esc(ss.get("proc_erro_analise", "Erro desconhecido.")))
            if botoes:
                st.button(('↻ Try again' if _english() else "↻ Tentar novamente"), on_click=_retomar_processamento, key="retry_analise")
        else:
            motivo = ss.get("proc_erro_oci", "") or _motivo_falha(pacotes)
            caixa(
                "red",
                f"<b>Gravação em {svc.storage_label()} não confirmada.</b><br>" + esc(motivo)
                + "<br>Os resultados permanecem disponíveis nesta sessão. "
                "Uma nova tentativa não repetirá a análise.",
            )
            if botoes:
                st.button(('↻ Try again' if _english() else "↻ Tentar novamente"), on_click=_retry, key="retry_oci")
    elif persistido and concluidas == len(etapas):
        caixa(
            "green",
            (f'<b>Processing completed.</b> Packages confirmed in {svc.storage_label()}. Now the team can review the results.' if _english() else f"<b>Processamento concluído.</b> Os pacotes foram confirmados em {svc.storage_label()}. "
            "Agora o time pode revisar os resultados."),
        )
        if botoes:
            st.button(('Review detected stories' if _english() else "Revisar histórias detectadas"), type="primary", on_click=ir_para, args=("historias",))
    else:
        caixa(
            "gray",
            ('<b>Analysis in progress</b><br>Extracting uses the content of messages. When finished, it will be possible to review the stories and drafts.' if _english() else "<b>Análise em andamento</b><br>A extração usa o conteúdo das mensagens. "
            "Ao concluir, será possível revisar as histórias e os rascunhos."),
        )
    st.caption(('Assets are drafts subject to human review. No content will be automatically published.' if _english() else "Os ativos são rascunhos sujeitos à revisão humana. Nenhum conteúdo será publicado automaticamente."))


def _continuar_processamento(ss, etapas, area):
    """Retoma o processamento interrompido (apos rerun do Streamlit).

    Executa as etapas restantes (2 a 5) sem pausas artificiais.
    """
    # Etapas 2, 3, 4: marcam como andamento e concluida rapidamente
    for i in range(2, 5):
        etapas[i] = "andamento"
        _persistir_progresso(ss, etapas)
        if area is not None:
            with area.container():
                _desenhar(etapas, botoes=False)
        etapas[i] = "concluida"
        _persistir_progresso(ss, etapas)
        if area is not None:
            with area.container():
                _desenhar(etapas, botoes=False)

    # Etapa 5: salvamento no OCI
    etapas[5] = "andamento"
    _persistir_progresso(ss, etapas)
    if area is not None:
        with area.container():
            _desenhar(etapas, botoes=False)

    try:
        pacotes = svc.salvar_no_oci(
            ss.pacotes_oci or svc.pacotes_do_lote(ss.lote_id),
            ss.lote_id,
            ss.historias,
            natureza_dados=valor("natureza_dados", "nao_informado"),
            origem_analise=ss.get("proc_origem_analise"),
        )
        ss.pacotes_oci = pacotes
        if _pacotes_confirmados(pacotes):
            _salvar_cursor_discord_se_confirmado(
                pacotes, ss.get("avisos_discord", [])
            )
            etapas[5] = "concluida"
            ss.proc_status = "concluido"
            ss.proc_erro_oci = ""
        else:
            etapas[5] = "erro"
            ss.proc_status = "erro"
            ss.proc_erro_oci = _motivo_falha(pacotes)
    except Exception as erro:
        etapas[5] = "erro"
        ss.proc_status = "erro"
        ss.proc_erro_oci = str(erro)

    ss.proc_etapas = etapas
    if area is not None:
        with area.container():
            _desenhar(etapas, botoes=True)
    else:
        _desenhar(etapas, botoes=True)


def render():
    ss = st.session_state
    topbar()
    cabecalho(
        ('Step 2 of 4 · Analyze' if _english() else "Etapa 2 de 4 · Analisar"), ('Processing' if _english() else "Processamento"),
        ('Follow the interaction analysis and preparation of drafts for your team.' if _english() else "Acompanhe a análise das interações e a preparação dos rascunhos para o seu time."),
    )

    if ss.proc_status == "processando":
        etapas_salvas = ss.get("proc_etapas", ["pendente"] * len(ETAPAS))
        # Continua o processamento de onde parou apos eventual rerun do
        # Streamlit (causado por time.sleep durante as etapas).
        if etapas_salvas[1] == "concluida" and etapas_salvas[5] != "concluida":
            _continuar_processamento(ss, etapas_salvas, area=None)
            return
        # Ainda na primeira etapa: mostra o progresso e permite recomeçar.
        _desenhar(etapas_salvas, botoes=False)
        analise_concluida = len(etapas_salvas) > 1 and etapas_salvas[1] == "concluida"
        instrucao = (
            "A análise já terminou; tente novamente a gravação."
            if analise_concluida
            else "A análise foi interrompida antes de terminar. Recomece para continuar."
        )
        caixa("gray", "<b>Processamento interrompido.</b><br>" + instrucao)
        st.button(
            ('↻ Try again' if _english() else "↻ Tentar novamente") if analise_concluida else ('↻ Restart analysis' if _english() else "↻ Recomeçar análise"),
            on_click=_retomar_processamento,
            key="retomar_processamento",
        )
        return

    if ss.proc_status not in ("novo", "retry"):
        _desenhar(ss.proc_etapas, botoes=True)
        return

    retry = ss.proc_status == "retry"
    etapas = ["concluida"] * 5 + ["pendente"] if retry else ["pendente"] * 6
    _persistir_progresso(ss, etapas, status="processando")
    area = st.empty()

    if not retry:
        ss.proc_erro_oci = ""
        ss.proc_erro_analise = ""
        ss.proc_erro_truncada = False
        ss.proc_erro_etapa = ""
        ss.proc_origem_analise = ""

        # A primeira etapa é uma preparação visual. A análise real acontece
        # enquanto as etapas 2 a 5 permanecem em andamento.
        etapas[0] = "andamento"
        _persistir_progresso(ss, etapas)
        with area.container():
            _desenhar(etapas, botoes=False)
        time.sleep(ATRASO)
        etapas[0] = "concluida"

        etapas[1] = "andamento"
        _persistir_progresso(ss, etapas)
        with area.container():
            _desenhar(etapas, botoes=False)
        try:
            historias = svc.analisar(
                ss.interacoes, natureza_dados=valor("natureza_dados", "nao_informado")
            )
            origem = historias.provedor
        except Exception as erro:
            etapas[1] = "erro"
            ss.proc_status = "erro"
            ss.proc_erro_etapa = "analise"
            ss.proc_erro_analise = str(erro)
            ss.proc_erro_truncada = bool(getattr(erro, "truncada", False))
            _persistir_progresso(ss, etapas)
            with area.container():
                _desenhar(etapas, botoes=True)
            return

        # O serviço devolve uma análise completa (ou um fallback demonstrativo).
        # Não atribuímos conclusão a etapas subsequentes antes desse retorno.
        ss.historias = list(historias)
        ss.proc_origem_analise = origem
        etapas[1] = "concluida"
        _persistir_progresso(ss, etapas)
        for i in range(2, 5):
            etapas[i] = "andamento"
            _persistir_progresso(ss, etapas)
            with area.container():
                _desenhar(etapas, botoes=False)
            time.sleep(ATRASO)
            etapas[i] = "concluida"
            _persistir_progresso(ss, etapas)

    etapas[5] = "andamento"
    _persistir_progresso(ss, etapas)
    with area.container():
        _desenhar(etapas, botoes=False)

    try:
        if ss.get("dados", {}).get("demo_erro_oci"):
            raise RuntimeError("Falha demonstrativa de gravação no OCI.")
        pacotes = svc.salvar_no_oci(
            ss.pacotes_oci or svc.pacotes_do_lote(ss.lote_id),
            ss.lote_id,
            ss.historias,
            natureza_dados=valor("natureza_dados", "nao_informado"),
            origem_analise=ss.get("proc_origem_analise"),
        )
        ss.pacotes_oci = pacotes
        if _pacotes_confirmados(pacotes):
            _salvar_cursor_discord_se_confirmado(
                pacotes,
                ss.get("avisos_discord", []),
            )
            etapas[5] = "concluida"
            ss.proc_status = "concluido"
            ss.proc_erro_oci = ""

        else:
            etapas[5] = "erro"
            ss.proc_status = "erro"
            ss.proc_erro_oci = _motivo_falha(pacotes)
    except Exception as erro:
        etapas[5] = "erro"
        ss.proc_status = "erro"
        ss.proc_erro_oci = str(erro)

    ss.proc_etapas = etapas
    with area.container():
        _desenhar(etapas, botoes=True)
