import streamlit as st

# ---------------------------------------------------------
# 1. DICIONÁRIO DE BLOCOS DE TREINO
# Chave: nome do bloco | Valor: descrição/orientação padrão
# ---------------------------------------------------------
BLOCOS_TREINO = {
    "Aquecimento: realizar sempre ao início do treino esses mesmos exercícios": (
        "Mobilidade e ativação articular leve antes das cargas."
    ),
    "Bloco 1": "Foco em força / movimento base.",
    "Bloco 2": "Complementar / estabilidade e controle.",
    "Bloco 3": "Condicionamento / finalizador.",
    "Alongamento: realizar sempre ao final do treino esses mesmos exercícios": (
        "Relaxamento e alongamento leve ao término da sessão."
    ),
}

# ---------------------------------------------------------
# 2. DICIONÁRIO DE EXERCÍCIOS
# Chave: nome do exercício | Valor: dica/observação padrão
# ---------------------------------------------------------
EXERCICIOS = {
    "Gato e Vaca": "Movimento lento e controlado acompanhando a respiração.",
    "Rotação torácica": "Manter quadril estável e girar o tronco sem forçar a lombar.",
    "Posição da criança (lombar)": "Respirar fundo soltando o ar para relaxar a lombar.",
    "Alongamento panturrilha": "Manter o calcanhar apoiado e o joelho estendido.",
    "Agachamento sem pausa": "Manter tronco ereto e joelhos alinhados com os pés.",
    "Apoio": "Prancha firme, sem deixar o quadril cair ou subir demais.",
    "Ponte": "Subir o quadril contraindo glúteos sem hiperestender a lombar.",
    "Super Homem com elástico": "Elevar tronco e membros com controle, sem trancos.",
    "Supino reto com barra": "Controlar a descida e manter escápulas encaixadas.",
    "Remada baixa": "Puxar com os cotovelos e evitar balançar o tronco.",
    "Stiff": "Leve flexão de joelhos, foco em alongar posterior de coxa.",
}

# ---------------------------------------------------------
# 3. DICIONÁRIO DE SÉRIES
# Chave: rótulo curto | Valor: texto formatado de séries
# ---------------------------------------------------------
SERIES = {
    "1 série": "1x",
    "2 séries": "2x",
    "3 séries": "3x",
    "4 séries": "4x",
    "5 séries": "5x",
    "Bi-set (3x)": "3x (bi-set)",
    "Tri-set (3x)": "3x (tri-set)",
}

# ---------------------------------------------------------
# 4. DICIONÁRIO DE REPETIÇÕES
# Chave: rótulo curto | Valor: texto de repetições / tempo
# ---------------------------------------------------------
REPETICOES = {
    "10 repetições": "10",
    "12 repetições": "12",
    "15 repetições": "15",
    "8 a 12 repetições": "8-12",
    "10 a 15 repetições": "10-15",
    "1x10": "1x10",
    "1x10/10": "1x10/10",
    "1x30s": "1x30\"",
    "2x30/30s": "2x30/30\"",
    "Até falha técnica": "Até falha técnica",
}


def campo_com_dicionario(
    label: str,
    dicionario: dict[str, str],
    key_prefix: str,
    valor_inicial: str = "",
    placeholder_livre: str = "Digite livremente...",
) -> tuple[str, str]:
    """
    Exibe uma lista suspensa com as opções do dicionário e um checkbox
    'Escrever livremente'. Quando marcado, libera um campo de texto livre.

    Retorna: (valor_final, sugestao_padrao_do_dicionario)
    """
    opcoes = list(dicionario.keys())
    key_select = f"{key_prefix}_select"
    key_chk = f"{key_prefix}_livre_chk"
    key_texto = f"{key_prefix}_texto"

    if key_select not in st.session_state:
        st.session_state[key_select] = valor_inicial if valor_inicial in dicionario else opcoes[0]

    if key_chk not in st.session_state:
        st.session_state[key_chk] = False

    if key_texto not in st.session_state:
        st.session_state[key_texto] = dicionario.get(st.session_state[key_select], "")

    def _ao_marcar_livre():
        if st.session_state[key_chk]:
            # Se acabou de marcar e o texto estava vazio, pré-preenche com o valor atual da lista
            if not st.session_state.get(key_texto):
                selecionado_atual = st.session_state.get(key_select, opcoes[0])
                st.session_state[key_texto] = dicionario.get(selecionado_atual, "")
        else:
            selecionado_atual = st.session_state.get(key_select, opcoes[0])
            st.session_state[key_texto] = dicionario.get(selecionado_atual, "")

    def _ao_mudar_select():
        selecionado_atual = st.session_state.get(key_select, opcoes[0])
        st.session_state[key_texto] = dicionario.get(selecionado_atual, "")

    st.selectbox(
        label,
        options=opcoes,
        key=key_select,
        on_change=_ao_mudar_select,
    )

    escrita_livre = st.checkbox(
        "Escrever livremente",
        key=key_chk,
        on_change=_ao_marcar_livre,
    )

    if escrita_livre:
        valor_final = st.text_input(
            f"{label} (texto livre)",
            key=key_texto,
            placeholder=placeholder_livre,
            label_visibility="collapsed",
        ).strip()
    else:
        escolha = st.session_state[key_select]
        valor_final = dicionario.get(escolha, "").strip()

    sugestao = dicionario.get(st.session_state[key_select], "")
    return valor_final, sugestao
