st.subheader(f"2. Adicionar exercício em: {treino_ativo}")

bloco_padrao = (
    dados_treino["ordem_blocos"][-1]
    if dados_treino["ordem_blocos"]
    else list(BLOCOS_TREINO.keys())[0]
)

with st.form("form_exercicio", clear_on_submit=True):
    c_top1, c_top2 = st.columns([1.5, 2.0])
    with c_top1:
        bloco, _ = campo_com_dicionario(
            "Bloco do treino",
            BLOCOS_TREINO,
            key_prefix="bloco_form",
            valor_inicial=bloco_padrao,
            placeholder_livre="Ex.: Bloco 4 - Cardio",
        )
    with c_top2:
        exercicio, obs_sugerida_ex = campo_com_dicionario(
            "Exercício",
            EXERCICIOS,
            key_prefix="exercicio_form",
            placeholder_livre="Digite qualquer exercício...",
        )

    c_mid1, c_mid2, c_mid3 = st.columns([1.1, 1.1, 2.2])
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
        carga = st.text_input("Carga", placeholder="Ex.: 60 kg ou Peso corporal")

    # Combina séries + repetições para manter o campo "repeticoes" que o app e o PDF já usam
    repeticoes_combinadas = " ".join(parte for parte in [serie_txt, rep_txt] if parte).strip()

    video_url = st.text_input(
        "Link do vídeo de referência (opcional)",
        placeholder="Ex.: https://www.youtube.com/watch?v=...",
    )

    obs_exercicio = st.text_input(
        "Observação do exercício (opcional)",
        value=obs_sugerida_ex,
        placeholder="Ex.: Cadência 3010; controlar descida...",
    )

    submitted = st.form_submit_button("➕ Adicionar exercício", use_container_width=True)

    if submitted:
        if not exercicio:
            st.warning("Informe ou selecione o nome do exercício.")
        else:
            bloco_limpo = bloco or "Bloco Geral"
            link_limpo = video_url.strip()
            if link_limpo and not link_limpo.startswith(("http://", "https://")):
                link_limpo = "https://" + link_limpo

            dados_treino["exercicios"].append({
                "bloco": bloco_limpo,
                "exercicio": exercicio,
                "repeticoes": repeticoes_combinadas or "-",
                "carga": carga.strip() or "-",
                "obs": obs_exercicio.strip(),
                "video": link_limpo,
            })
            if bloco_limpo not in dados_treino["ordem_blocos"]:
                dados_treino["ordem_blocos"].append(bloco_limpo)

            st.success(f"Adicionado em {treino_ativo} ({bloco_limpo}): {exercicio}")
            st.rerun()
