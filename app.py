from datetime import date
from io import BytesIO
from fpdf import FPDF
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Gerador de Treinos em PDF", page_icon="🏋️", layout="centered")

st.title("🏋️ Gerador de Treinos em PDF")
st.caption("Cadastre os exercícios do treino e gere o PDF formatado para o aluno.")

# Inicializa a lista de exercícios na sessão
if "exercicios" not in st.session_state:
    st.session_state.exercicios = []

# Dados gerais do treino
st.subheader("1. Dados do treino")
col1, col2 = st.columns(2)
with col1:
    aluno = st.text_input("Nome do aluno", placeholder="Ex.: Lucas Almeida")
with col2:
    data_treino = st.date_input("Data", value=date.today())

treino_label = st.text_input(
    "Treino / Divisão",
    placeholder="Ex.: Treino A - Peito e Tríceps"
)

# Formulário para adicionar exercício
st.subheader("2. Adicionar exercício")
with st.form("form_exercicio", clear_on_submit=True):
    c1, c2 = st.columns([1.2, 2])
    with c1:
        treino_item = st.text_input("Treino", value=treino_label, placeholder="Ex.: Treino A")
    with c2:
        exercicio = st.text_input("Exercício", placeholder="Ex.: Supino reto com barra")

    c3, c4 = st.columns(2)
    with c3:
        repeticoes = st.text_input("Repetições", placeholder="Ex.: 4x 8-10")
    with c4:
        carga = st.text_input("Carga", placeholder="Ex.: 60 kg")

    submitted = st.form_submit_button("➕ Adicionar ao treino", use_container_width=True)

    if submitted:
        if not exercicio.strip():
            st.warning("Informe o nome do exercício.")
        else:
            st.session_state.exercicios.append({
                "Treino": treino_item.strip() or treino_label.strip() or "Treino",
                "Exercício": exercicio.strip(),
                "Repetições": repeticoes.strip() or "-",
                "Carga": carga.strip() or "-",
            })
            st.success(f"Adicionado: {exercicio.strip()}")

# Visualização e edição rápida
st.subheader("3. Exercícios cadastrados")

if st.session_state.exercicios:
    df = pd.DataFrame(st.session_state.exercicios)
    st.dataframe(df, use_container_width=True, hide_index=True)

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("↩️ Remover último", use_container_width=True):
            st.session_state.exercicios.pop()
            st.rerun()
    with col_b:
        if st.button("🗑️ Limpar tudo", use_container_width=True):
            st.session_state.exercicios = []
            st.rerun()

    # Função para gerar o PDF em memória
    def gerar_pdf(nome_aluno, titulo_treino, data_ref, itens):
        pdf = FPDF(orientation="P", unit="mm", format="A4")
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        # Cabeçalho
        pdf.set_fill_color(24, 24, 27)
        pdf.rect(0, 0, 210, 32, style="F")

        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 16)
        pdf.set_xy(15, 9)
        pdf.cell(0, 8, "FICHA DE TREINO", ln=True)

        pdf.set_font("Helvetica", "", 10)
        pdf.set_x(15)
        subtitulo = titulo_treino.strip() if titulo_treino.strip() else "Planejamento físico"
        pdf.cell(0, 6, f"{subtitulo}  |  Data: {data_ref.strftime('%d/%m/%Y')}", ln=True)

        # Bloco do aluno
        pdf.set_xy(15, 38)
        pdf.set_text_color(30, 30, 30)
        pdf.set_font("Helvetica", "B", 11)
        aluno_txt = nome_aluno.strip() if nome_aluno.strip() else "Aluno(a)"
        pdf.cell(0, 7, f"Aluno(a): {aluno_txt}", ln=True)
        pdf.ln(3)

        # Cabeçalho da tabela
        larguras = [32, 88, 35, 25]  # Soma = 180 mm (A4 tem 210 mm - 30 mm margens)
        colunas = ["Treino", "Exercicio", "Repeticoes", "Carga"]

        pdf.set_fill_color(37, 99, 235)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 10)
        for largura, col in zip(larguras, colunas):
            pdf.cell(largura, 9, col, border=1, align="C", fill=True)
        pdf.ln()

        # Linhas dos exercícios
        pdf.set_text_color(20, 20, 20)
        pdf.set_font("Helvetica", "", 10)
        for idx, item in enumerate(itens):
            if idx % 2 == 1:
                pdf.set_fill_color(244, 244, 245)
                fill = True
            else:
                fill = False

            # fpdf2 padrão lida melhor com caracteres Latin-1 básicos
            linha = [
                str(item["Treino"]).encode("latin-1", "replace").decode("latin-1"),
                str(item["Exercício"]).encode("latin-1", "replace").decode("latin-1"),
                str(item["Repetições"]).encode("latin-1", "replace").decode("latin-1"),
                str(item["Carga"]).encode("latin-1", "replace").decode("latin-1"),
            ]

            pdf.cell(larguras[0], 8, linha[0][:18], border=1, align="C", fill=fill)
            pdf.cell(larguras[1], 8, linha[1][:48], border=1, align="L", fill=fill)
            pdf.cell(larguras[2], 8, linha[2][:18], border=1, align="C", fill=fill)
            pdf.cell(larguras[3], 8, linha[3][:14], border=1, align="C", fill=fill)
            pdf.ln()

        buffer = BytesIO()
        pdf.output(buffer)
        buffer.seek(0)
        return buffer

    st.subheader("4. Baixar PDF")
    pdf_bytes = gerar_pdf(aluno, treino_label, data_treino, st.session_state.exercicios)
    nome_arquivo = f"treino_{(aluno or 'aluno').strip().lower().replace(' ', '_')}_{data_treino}.pdf"

    st.download_button(
        label="📄 Baixar PDF do treino",
        data=pdf_bytes,
        file_name=nome_arquivo,
        mime="application/pdf",
        type="primary",
        use_container_width=True,
    )
else:
    st.info("Nenhum exercício adicionado ainda. Use o formulário acima para começar.")
