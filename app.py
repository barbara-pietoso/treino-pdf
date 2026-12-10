from datetime import date
from io import BytesIO
from fpdf import FPDF
import streamlit as st

from catalogo_treino import (
    BLOCOS_TREINO,
    EXERCICIOS,
    REPETICOES,
    SERIES,
    campo_com_dicionario,
)

st.set_page_config(page_title="Gerador de Treinos em PDF", page_icon="🏋️", layout="wide")

st.title("🏋️ Gerador de Treinos em PDF")
st.caption(
    "Cadastre múltiplos treinos divididos em blocos, escolha a ordem dos blocos, "
    "adicione observações e links de vídeo, remova itens via checkbox e exporte o PDF."
)

if "treinos" not in st.session_state:
    st.session_state.treinos = {}


def _garantir_estrutura_treino(bloco_treino: dict):
    if "obs_treino" not in bloco_treino:
        bloco_treino["obs_treino"] = ""
    if "exercicios" not in bloco_treino:
        bloco_treino["exercicios"] = []
    if "ordem_blocos" not in bloco_treino:
        bloco_treino["ordem_blocos"] = []


def _sincronizar_ordem_blocos(bloco_treino: dict):
    _garantir_estrutura_treino(bloco_treino)
    blocos_presentes = []
    for item in bloco_treino["exercicios"]:
        b = (item.get("bloco") or "Bloco Geral").strip()
        if b not in blocos_presentes:
            blocos_presentes.append(b)

    ordem_atual = [b for b in bloco_treino["ordem_blocos"] if b in blocos_presentes]
    for b in blocos_presentes:
        if b not in ordem_atual:
            ordem_atual.append(b)

    bloco_treino["ordem_blocos"] = ordem_atual
    return ordem_atual


# ---------------------------------------------------------
# 1. DADOS DO ALUNO E CRIAÇÃO / SELEÇÃO DO TREINO
# ---------------------------------------------------------
st.subheader("1. Aluno e tipo de treino")
col_a1, col_a2, col_a3 = st.columns([2, 1, 2])

with col_a1:
    aluno = st.text_input("Nome do aluno", placeholder="Ex.: Lucas Almeida")
with col_a2:
    data_treino = st.date_input("Data", value=date.today())
with col_a3:
    novo_treino_nome = st.text_input(
        "Novo tipo de treino",
        placeholder="Ex.: Treino A - Peito e Tríceps",
    )

col_btn1, col_btn2 = st.columns([1, 3])
with col_btn1:
    if st.button("📁 Criar / Selecionar treino", use_container_width=True):
        nome_limpo = novo_treino_nome.strip()
        if not nome_limpo:
            st.warning("Digite o nome do treino (ex.: Treino A).")
        else:
            if nome_limpo not in st.session_state.treinos:
                st.session_state.treinos[nome_limpo] = {
                    "obs_treino": "",
                    "exercicios": [],
                    "ordem_blocos": [],
                }
            st.session_state.treino_ativo = nome_limpo
            st.rerun()

if not st.session_state.treinos:
    st.info("Crie um tipo de treino acima (ex.: **Treino A**) para começar a adicionar blocos e exercícios.")
    st.stop()

nomes_treinos = list(st.session_state.treinos.keys())
if "treino_ativo" not in st.session_state or st.session_state.treino_ativo not in st.session_state.treinos:
    st.session_state.treino_ativo = nomes_treinos[0]

treino_ativo = st.selectbox(
    "Treino em edição",
    options=nomes_treinos,
    index=nomes_treinos.index(st.session_state.treino_ativo),
)
st.session_state.treino_ativo = treino_ativo

dados_treino = st.session_state.treinos[treino_ativo]
_sincronizar_ordem_blocos(dados_treino)

obs_treino_atual = st.text_area(
    f"Observação geral do {treino_ativo}",
    value=dados_treino.get("obs_treino", ""),
    placeholder="Ex.: Respeitar intervalos entre blocos; manter cadência controlada.",
    height=75,
)
dados_treino["obs_treino"] = obs_treino_atual

# ---------------------------------------------------------
# 2. ADICIONAR EXERCÍCIO (BIBLIOTECA + CHECKBOX DE ESCRITA LIVRE)
# ---------------------------------------------------------
st.subheader(f"2. Adicionar exercício em: {treino_ativo}")

bloco_padrao = (
    dados_treino["ordem_blocos"][-1]
    if dados_treino["ordem_blocos"]
    else list(BLOCOS_TREINO.keys())[0]
)

c_top1, c_top2 = st.columns([1.5, 2.0])
with c_top1:
    bloco, _ = campo_com_dicionario(
        "Bloco do treino",
        BLOCOS_TREINO,
        key_prefix="bloco_form",
        valor_inicial=bloco_padrao,
        placeholder_livre="Digite o nome do bloco...",
    )
with c_top2:
    exercicio, obs_sugerida_ex = campo_com_dicionario(
        "Exercício",
        EXERCICIOS,
        key_prefix="exercicio_form",
        placeholder_livre="Digite o nome do exercício...",
    )

c_mid1, c_mid2, c_mid3 = st.columns([1.2, 1.2, 2.0])
with c_mid1:
    serie_txt, _ = campo_com_dicionario(
        "Séries",
        SERIES,
        key_prefix="serie_form",
        placeholder_livre="Ex.: 3x ou 4x",
    )
with c_mid2:
    rep_txt, _ = campo_com_dicionario(
        "Repetições",
        REPETICOES,
        key_prefix="rep_form",
        placeholder_livre="Ex.: 12 ou 30s",
    )
with c_mid3:
    carga = st.text_input("Carga", key="carga_form_texto", placeholder="Ex.: 60 kg ou Peso corporal")

video_url = st.text_input(
    "Link do vídeo de referência (opcional)",
    key="video_form_texto",
    placeholder="Ex.: https://www.youtube.com/watch?v=...",
)

if "obs_ex_form_texto" not in st.session_state:
    st.session_state["obs_ex_form_texto"] = obs_sugerida_ex

ultimo_ex_sugerido = st.session_state.get("_ultimo_ex_sugerido")
if obs_sugerida_ex != ultimo_ex_sugerido:
    st.session_state["obs_ex_form_texto"] = obs_sugerida_ex
    st.session_state["_ultimo_ex_sugerido"] = obs_sugerida_ex

obs_exercicio = st.text_input(
    "Observação do exercício (opcional)",
    key="obs_ex_form_texto",
    placeholder="Ex.: Cadência 3010; controlar descida...",
)

if st.button("➕ Adicionar exercício", use_container_width=True):
    if not exercicio:
        st.warning("Informe ou selecione o nome do exercício.")
    else:
        bloco_limpo = bloco or "Bloco Geral"
        link_limpo = (video_url or "").strip()
        if link_limpo and not link_limpo.startswith(("http://", "https://")):
            link_limpo = "https://" + link_limpo

        dados_treino["exercicios"].append({
            "bloco": bloco_limpo,
            "exercicio": exercicio,
            "series": serie_txt or "-",
            "repeticoes": rep_txt or "-",
            "carga": (carga or "").strip() or "-",
            "obs": (obs_exercicio or "").strip(),
            "video": link_limpo,
        })
        if bloco_limpo not in dados_treino["ordem_blocos"]:
            dados_treino["ordem_blocos"].append(bloco_limpo)

        for k in ("exercicio_form_texto", "carga_form_texto", "video_form_texto", "obs_ex_form_texto"):
            if k in st.session_state:
                st.session_state[k] = ""
        st.session_state["_ultimo_ex_sugerido"] = ""

        st.success(f"Adicionado em {treino_ativo} ({bloco_limpo}): {exercicio}")
        st.rerun()

# ---------------------------------------------------------
# 3. EXERCÍCIOS DO TREINO ATIVO (ORDEM DOS BLOCOS + CHECKBOXES)
# ---------------------------------------------------------
st.subheader(f"3. Exercícios de {treino_ativo}")
st.caption("Escolha a ordem dos blocos, desmarque itens para excluir e clique em **Remover desmarcados**.")

ex_lista = dados_treino["exercicios"]
ordem_atual = _sincronizar_ordem_blocos(dados_treino)


def _limpar_keys_checkbox_treino(nome_t: str):
    prefixo = f"chk_{nome_t}_"
    chaves_remover = [k for k in st.session_state.keys() if k.startswith(prefixo)]
    for k in chaves_remover:
        del st.session_state[k]


def _agrupar_por_bloco_ordenado(itens: list, ordem_blocos: list) -> list[tuple[str, list[tuple[int, dict]]]]:
    grupos = {}
    for idx_original, item in enumerate(itens):
        b = (item.get("bloco") or "Bloco Geral").strip()
        grupos.setdefault(b, []).append((idx_original, item))

    sequencia = []
    for b in ordem_blocos:
        if b in grupos and b not in sequencia:
            sequencia.append(b)
    for b in grupos:
        if b not in sequencia:
            sequencia.append(b)

    return [(b, grupos[b]) for b in sequencia]


if ex_lista:
    if len(ordem_atual) > 1:
        selecao_ordem = st.multiselect(
            "Ordem dos blocos neste treino (selecione na sequência desejada)",
            options=ordem_atual,
            default=ordem_atual,
            key=f"ordem_blocos_ms_{treino_ativo}",
        )
        nova_ordem = list(selecao_ordem)
        for b in ordem_atual:
            if b not in nova_ordem:
                nova_ordem.append(b)
        dados_treino["ordem_blocos"] = nova_ordem
        ordem_atual = nova_ordem

    estados_marcados = [True] * len(ex_lista)
    grupos_ui = _agrupar_por_bloco_ordenado(ex_lista, ordem_atual)

    for nome_bloco, pares_idx_item in grupos_ui:
        st.markdown(f"**{nome_bloco}**")
        for idx_original, item in pares_idx_item:
            key_chk = f"chk_{treino_ativo}_{idx_original}"
            if key_chk not in st.session_state:
                st.session_state[key_chk] = True

            col_chk, col_info = st.columns([0.08, 0.92])
            with col_chk:
                marcado = st.checkbox(
                    f"Manter exercício {idx_original + 1}",
                    key=key_chk,
                    label_visibility="collapsed",
                )
            with col_info:
                series_txt = item.get("series", "-")
                rep_txt = item.get("repeticoes", "-")
                carga_txt = item.get("carga", "-")
                obs_txt = f" | Obs: {item['obs']}" if item.get("obs") else ""
                vid_txt = f" | [Vídeo]({item['video']})" if item.get("video") else ""
                st.markdown(
                    f"**{idx_original + 1}. {item['exercicio']}** • "
                    f"**Séries:** {series_txt} • **Rep:** {rep_txt} • "
                    f"**Carga:** {carga_txt}{obs_txt}{vid_txt}"
                )

            estados_marcados[idx_original] = marcado

    qtde_desmarcados = sum(1 for m in estados_marcados if not m)

    col_e1, col_e2, col_e3, col_e4 = st.columns(4)
    with col_e1:
        if st.button(
            f"🗑️ Remover desmarcados ({qtde_desmarcados})",
            disabled=(qtde_desmarcados == 0),
            use_container_width=True,
        ):
            dados_treino["exercicios"] = [
                item for item, m in zip(ex_lista, estados_marcados) if m
            ]
            _sincronizar_ordem_blocos(dados_treino)
            _limpar_keys_checkbox_treino(treino_ativo)
            st.rerun()
    with col_e2:
        if st.button("↩️ Remover último", use_container_width=True):
            ex_lista.pop()
            _sincronizar_ordem_blocos(dados_treino)
            _limpar_keys_checkbox_treino(treino_ativo)
            st.rerun()
    with col_e3:
        if st.button("🧹 Limpar exercícios", use_container_width=True):
            dados_treino["exercicios"] = []
            dados_treino["ordem_blocos"] = []
            _limpar_keys_checkbox_treino(treino_ativo)
            st.rerun()
    with col_e4:
        if st.button("🗑️ Excluir este treino", use_container_width=True):
            _limpar_keys_checkbox_treino(treino_ativo)
            del st.session_state.treinos[treino_ativo]
            st.rerun()
else:
    st.caption("Nenhum exercício cadastrado neste treino ainda.")

# ---------------------------------------------------------
# 4. SELECIONAR TREINOS E GERAR PDF
# ---------------------------------------------------------
st.divider()
st.subheader("4. Selecionar treinos para exportar em PDF")

treinos_selecionados = st.multiselect(
    "Escolha um ou mais treinos para incluir no PDF",
    options=list(st.session_state.treinos.keys()),
    default=list(st.session_state.treinos.keys()),
)


def _sanitizar_latin1(texto: str) -> str:
    return str(texto or "").encode("latin-1", "replace").decode("latin-1")


class PDFCremeMusgo(FPDF):
    def __init__(self, aluno_nome: str, data_ref: date):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.aluno_nome = aluno_nome
        self.data_ref = data_ref
        self.set_auto_page_break(auto=True, margin=15)

    def _aplicar_fundo_creme(self):
        self.set_fill_color(250, 246, 238)  # #FAF6EE
        self.rect(0, 0, 210, 297, style="F")

    def add_page(self, orientation="", format="", same=False):
        super().add_page(orientation=orientation, format=format, same=same)
        self._aplicar_fundo_creme()
        self._desenhar_cabecalho_pagina()

    def _desenhar_cabecalho_pagina(self):
        self.set_fill_color(94, 113, 83)  # #5E7153
        self.rect(15, 12, 180, 22, style="F")

        self.set_draw_color(124, 143, 110)  # #7C8F6E
        self.rect(15, 12, 180, 22, style="D")

        self.set_xy(20, 15)
        self.set_text_color(250, 246, 238)  # #FAF6EE
        self.set_font("Helvetica", "B", 14)
        self.cell(110, 7, "FICHA DE TREINO", border=0, align="L")

        self.set_font("Helvetica", "B", 9.5)
        self.cell(60, 7, f"Data: {self.data_ref.strftime('%d/%m/%Y')}", border=0, align="R", ln=True)

        aluno_txt = _sanitizar_latin1(self.aluno_nome.strip() if self.aluno_nome.strip() else "Aluno(a)")
        self.set_xy(20, 23)
        self.set_font("Helvetica", "", 10)
        self.cell(170, 6, f"Aluno(a): {aluno_txt}", border=0, align="L", ln=True)

        self.set_xy(15, 40)


def gerar_pdf_multiplos(nome_aluno: str, data_ref: date, treinos_dict: dict, selecionados: list) -> BytesIO:
    pdf = PDFCremeMusgo(aluno_nome=nome_aluno, data_ref=data_ref)
    pdf.add_page()

    largura_util = 180.0
    line_h = 5.0

    cor_musgo_forte = (78, 96, 68)        # #4E6044
    cor_musgo_colunas = (107, 128, 95)    # #6B805F
    cor_creme_cartao = (243, 236, 224)    # #F3ECE0
    cor_creme_zebra = (247, 242, 233)     # #F7F2E9
    cor_branco_creme = (253, 251, 247)    # #FDFBF7
    cor_borda_musgo = (158, 173, 147)     # #9EAD93
    cor_texto_escuro = (42, 48, 38)       # #2A3026
    cor_texto_suave = (92, 102, 86)       # #5C6656
    cor_link_musgo = (58, 92, 64)         # #3A5C40

    # Soma das colunas = 180.0 mm: Exercicio | Series | Repeticoes | Carga | Observacao / Video
    larguras = [50.0, 20.0, 22.0, 20.0, 68.0]
    titulos_col = ["Exercicio", "Series", "Repeticoes", "Carga", "Observacao / Video"]

    def _desenhar_cabecalho_tabela():
        pdf.set_x(15)
        pdf.set_fill_color(*cor_musgo_colunas)
        pdf.set_draw_color(*cor_borda_musgo)
        pdf.set_text_color(250, 246, 238)
        pdf.set_font("Helvetica", "B", 9.0)
        for w, col in zip(larguras, titulos_col):
            pdf.cell(w, 7.5, col, border=1, align="C", fill=True)
        pdf.ln()

    for idx_t, nome_t in enumerate(selecionados):
        bloco_dados = treinos_dict[nome_t]
        obs_t = bloco_dados.get("obs_treino", "").strip()
        itens = bloco_dados.get("exercicios", [])
        ordem_blocos_treino = _sincronizar_ordem_blocos(bloco_dados)

        if idx_t > 0:
            pdf.ln(6)

        if pdf.get_y() > 240:
            pdf.add_page()

        # Faixa do título do treino (verde-musgo mais forte)
        pdf.set_x(15)
        pdf.set_fill_color(*cor_musgo_forte)
        pdf.set_draw_color(*cor_borda_musgo)
        pdf.set_text_color(250, 246, 238)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(largura_util, 8.5, f"  {_sanitizar_latin1(nome_t)}", border=1, ln=True, fill=True)

        # Observação geral do treino (creme quente)
        if obs_t:
            pdf.set_x(15)
            pdf.set_fill_color(*cor_creme_cartao)
            pdf.set_draw_color(*cor_borda_musgo)
            pdf.set_text_color(*cor_texto_escuro)
            pdf.set_font("Helvetica", "I", 9.5)
            pdf.multi_cell(
                largura_util,
                5.2,
                f"Obs. do treino: {_sanitizar_latin1(obs_t)}",
                border=1,
                fill=True,
            )

        if not itens:
            pdf.set_x(15)
            pdf.set_fill_color(*cor_branco_creme)
            pdf.set_draw_color(*cor_borda_musgo)
            pdf.set_text_color(*cor_texto_suave)
            pdf.set_font("Helvetica", "I", 9.5)
            pdf.cell(
                largura_util,
                8,
                "Nenhum exercicio cadastrado neste treino.",
                border=1,
                align="C",
                fill=True,
                ln=True,
            )
            continue

        grupos_blocos = _agrupar_por_bloco_ordenado(itens, ordem_blocos_treino)

        for nome_bloco, pares_idx_item in grupos_blocos:
            itens_bloco = [item for _, item in pares_idx_item]

            if pdf.get_y() > 248:
                pdf.add_page()

            # Linha/faixa do bloco (verde-musgo mais forte)
            pdf.set_x(15)
            pdf.set_fill_color(*cor_musgo_forte)
            pdf.set_draw_color(*cor_borda_musgo)
            pdf.set_text_color(250, 246, 238)
            pdf.set_font("Helvetica", "B", 9.5)
            pdf.cell(largura_util, 7.2, f"  {_sanitizar_latin1(nome_bloco)}", border=1, ln=True, fill=True)

            _desenhar_cabecalho_tabela()

            for r_idx, item in enumerate(itens_bloco):
                obs_txt = _sanitizar_latin1(item.get("obs") or "")
                video_link = (item.get("video") or "").strip()

                textos_base = [
                    _sanitizar_latin1(item.get("exercicio", "")),
                    _sanitizar_latin1(item.get("series", "-")),
                    _sanitizar_latin1(item.get("repeticoes", "-")),
                    _sanitizar_latin1(item.get("carga", "-")),
                    obs_txt if obs_txt else ("-" if not video_link else ""),
                ]

                pdf.set_font("Helvetica", "", 9.0)
                n_linhas = 1
                for idx_col, (txt, w) in enumerate(zip(textos_base, larguras)):
                    if txt:
                        linhas_celula = pdf.multi_cell(w - 2, line_h, txt, dry_run=True, output="LINES")
                        n_cel = len(linhas_celula)
                    else:
                        n_cel = 0

                    if idx_col == 4 and video_link:
                        n_cel += 1

                    if n_cel > n_linhas:
                        n_linhas = n_cel

                altura_linha = max(7.5, n_linhas * line_h + 2.0)

                if pdf.get_y() + altura_linha > pdf.page_break_trigger:
                    pdf.add_page()
                    pdf.set_x(15)
                    pdf.set_fill_color(*cor_musgo_forte)
                    pdf.set_draw_color(*cor_borda_musgo)
                    pdf.set_text_color(250, 246, 238)
                    pdf.set_font("Helvetica", "B", 9.5)
                    pdf.cell(
                        largura_util,
                        7.2,
                        f"  {_sanitizar_latin1(nome_bloco)} (cont.)",
                        border=1,
                        ln=True,
                        fill=True,
                    )
                    _desenhar_cabecalho_tabela()

                y_inicial = pdf.get_y()
                x_inicial = 15.0
                cor_linha = cor_creme_zebra if (r_idx % 2 == 1) else cor_branco_creme
                pdf.set_fill_color(*cor_linha)
                pdf.set_draw_color(*cor_borda_musgo)

                pdf.set_text_color(*cor_texto_escuro)
                pdf.set_font("Helvetica", "", 9.0)

                for c_idx, (txt, w) in enumerate(zip(textos_base, larguras)):
                    x_cel = x_inicial + sum(larguras[:c_idx])
                    pdf.rect(x_cel, y_inicial, w, altura_linha, style="DF")
                    alinhamento = "L" if c_idx in (0, 4) else "C"
                    pdf.set_xy(x_cel + 1, y_inicial + 1)

                    if c_idx == 4:
                        if obs_txt:
                            pdf.multi_cell(w - 2, line_h, obs_txt, border=0, align="L")
                        if video_link:
                            pdf.set_x(x_cel + 1)
                            pdf.set_text_color(*cor_link_musgo)
                            pdf.set_font("Helvetica", "BU", 8.8)
                            pdf.cell(w - 2, line_h, "Ver video de referencia", border=0, link=video_link)
                            pdf.set_text_color(*cor_texto_escuro)
                            pdf.set_font("Helvetica", "", 9.0)
                        elif not obs_txt:
                            pdf.multi_cell(w - 2, line_h, "-", border=0, align="L")
                    else:
                        pdf.multi_cell(w - 2, line_h, txt, border=0, align=alinhamento)

                pdf.set_xy(x_inicial, y_inicial + altura_linha)

    buffer = BytesIO()
    pdf.output(buffer)
    buffer.seek(0)
    return buffer


if treinos_selecionados:
    pdf_buffer = gerar_pdf_multiplos(
        nome_aluno=aluno,
        data_ref=data_treino,
        treinos_dict=st.session_state.treinos,
        selecionados=treinos_selecionados,
    )
    slug_aluno = (aluno or "aluno").strip().lower().replace(" ", "_")
    nome_arquivo = f"treino_{slug_aluno}_{data_treino}.pdf"

    st.download_button(
        label=f"📄 Baixar PDF ({len(treinos_selecionados)} treino(s) selecionado(s))",
        data=pdf_buffer,
        file_name=nome_arquivo,
        mime="application/pdf",
        type="primary",
        use_container_width=True,
    )
else:
    st.warning("Selecione pelo menos um treino na lista acima para gerar o PDF.")
