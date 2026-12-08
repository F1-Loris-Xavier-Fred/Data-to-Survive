"""
Onglet Écuries : fiches constructeurs, métriques et liste des pilotes associés.
"""

from html import escape
from pathlib import Path
import pandas as pd
import streamlit as st
import re

PILOTES_CSV_PATH = Path("data/03_gold/pilotes.csv")

# Icône SVG casque F1 affichée devant chaque pilote dans l'expander
SVG_CASQUE_F1 = (
    '<svg class="ecurie-casque-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="16" height="16">'
    '<path fill="#D8F300" d="M12 3C6.8 3 3 6.8 3 12v4.5C3 18.4 4.6 20 6.5 20h11.8'
    'c1.5 0 2.7-1.2 2.7-2.7v-2.1c0-.9-.5-1.7-1.3-2.1l-1.5-.7V11c0-4.4-3.2-8-6.2-8z"/>'
    '<path fill="#0E1117" d="M11.5 9.2h7.6c.4 0 .7.3.8.7l.4 2.1c.1.5-.3.9-.8.9h-7.8'
    'c-.8 0-1.4-.6-1.4-1.4v-1.1c0-.7.5-1.2 1.2-1.2z"/>'
    '<path fill="#FFFFFF" opacity="0.35" d="M12 9.8h6.4l.2.8H12z"/>'
    "</svg>"
)


@st.cache_data
def _charger_pilotes_local() -> pd.DataFrame:
    """Charge la table pilotes.csv localement en repli si le contexte ne la contient pas."""
    if PILOTES_CSV_PATH.exists():
        return pd.read_csv(PILOTES_CSV_PATH, encoding="utf-8")
    return pd.DataFrame()


def _normaliser_couleur_hex(valeur: object) -> str | None:
    """Valide et normalise un code couleur hexadécimal (#RGB ou #RRGGBB)."""
    if valeur is None or pd.isna(valeur):
        return None
    texte = str(valeur).strip()
    if not texte:
        return None
    if not texte.startswith("#"):
        texte = f"#{texte}"
    if re.fullmatch(r"#[0-9A-Fa-f]{3}|#[0-9A-Fa-f]{6}", texte):
        return texte
    return None


def afficher(contexte: dict) -> None:
    """Affiche les écuries engagées sur la période filtrée avec leurs pilotes."""
    debut, fin = contexte["annees"]
    exclure_tours_lents = contexte.get("exclure_tours_lents", False)

    st.subheader("Écuries engagées sur la période")
    st.markdown(
        f"Constructeurs présents en piste sur **{contexte['ere']}** ({debut}–{fin})."
    )

    df_laps = contexte.get("df_laps_filtres")
    df_ecuries = contexte.get("df_ecuries")
    df_pilotes = contexte.get("df_pilotes")
    if df_pilotes is None or (isinstance(df_pilotes, pd.DataFrame) and df_pilotes.empty):
        df_pilotes = _charger_pilotes_local()

    if df_laps is None or df_laps.empty or "id_ecurie" not in df_laps.columns:
        st.info("Aucune donnée de tour disponible pour afficher les écuries sur ce périmètre.")
        return

    # Écarte les tours de départ (1 et 2) et le dernier tour de chaque GP si demandé
    if (
        exclure_tours_lents
        and {"id_grand_prix", "id_lap"}.issubset(df_laps.columns)
    ):
        tour_max_gp = df_laps.groupby("id_grand_prix")["id_lap"].transform("max")
        df_laps = df_laps[(df_laps["id_lap"] > 2) & (df_laps["id_lap"] < tour_max_gp)].copy()

    if df_laps.empty:
        st.info("Aucun tour retenu après filtrage.")
        return

    # Agrégation des performances par écurie puis jointure avec le référentiel constructeurs
    agg_ecuries = (
        df_laps.groupby("id_ecurie", as_index=False)
        .agg(
            nb_tours=("id_lap", "count"),
            nb_gp=("id_grand_prix", "nunique"),
            nb_pilotes=("id_pilote", "nunique"),
        )
        .sort_values("nb_tours", ascending=False)
        .reset_index(drop=True)
    )

    if df_ecuries is not None and not df_ecuries.empty and "id_ecurie" in df_ecuries.columns:
        agg_ecuries = agg_ecuries.merge(df_ecuries, on="id_ecurie", how="left")

    # Prépare les lignes HTML des pilotes par écurie (triés par volume de tours)
    pilotes_par_ecurie: dict[int, list[str]] = {}
    if "id_pilote" in df_laps.columns:
        agg_dict: dict[str, tuple[str, str]] = {"nb_tours_pilote": ("id_lap", "count")}
        if "id_saison" in df_laps.columns:
            agg_dict["saison_min"] = ("id_saison", "min")
            agg_dict["saison_max"] = ("id_saison", "max")

        df_ep = (
            df_laps.groupby(["id_ecurie", "id_pilote"], as_index=False)
            .agg(**agg_dict)
            .sort_values(["id_ecurie", "nb_tours_pilote"], ascending=[True, False])
        )

        if (
            df_pilotes is not None
            and not df_pilotes.empty
            and {"id_pilote", "prenom_pilote", "nom_pilote"}.issubset(df_pilotes.columns)
        ):
            df_ep = df_ep.merge(
                df_pilotes[["id_pilote", "prenom_pilote", "nom_pilote"]].drop_duplicates("id_pilote"),
                on="id_pilote",
                how="left",
            )

        for _, r in df_ep.iterrows():
            eid = int(r["id_ecurie"])
            prenom = str(r.get("prenom_pilote", "")).strip() if pd.notna(r.get("prenom_pilote")) else ""
            nom = str(r.get("nom_pilote", "")).strip() if pd.notna(r.get("nom_pilote")) else ""
            identite = escape(f"{prenom} {nom}".strip() or f"Pilote #{int(r['id_pilote'])}")

            periode_html = ""
            if "saison_min" in r and pd.notna(r["saison_min"]) and pd.notna(r["saison_max"]):
                s_min, s_max = int(r["saison_min"]), int(r["saison_max"])
                periode = f"{s_min}" if s_min == s_max else f"{s_min}–{s_max}"
                periode_html = f" ({periode})"

            ligne = (
                f"<div class='ecurie-pilote-ligne'>"
                f"{SVG_CASQUE_F1}<span><strong>{identite}</strong>{periode_html}</span></div>"
            )

            pilotes_par_ecurie.setdefault(eid, []).append(ligne)

    st.metric("Écuries couvertes", len(agg_ecuries))
    st.markdown("<br>", unsafe_allow_html=True)

    # Affichage en grille de 3 cartes par ligne
    cols_par_ligne = 3
    for i in range(0, len(agg_ecuries), cols_par_ligne):
        cols = st.columns(cols_par_ligne)
        for idx_col, (col, (_, row)) in enumerate(
            zip(cols, agg_ecuries.iloc[i : i + cols_par_ligne].iterrows())
        ):
            id_ecurie = int(row["id_ecurie"])
            couleur_hex = row.get("code_couleur")

            with col:
                with st.container(border=True):
                    if couleur_hex:
                        couleur_safe = escape(couleur_hex)
                        st.markdown(
                            f"<div style='border: 1px solid {couleur_safe}; border-radius: 0.5rem;'>"
                            f"</div>",
                            unsafe_allow_html=True,
                        )

                    url_logo = (
                        row.get("url_logo")
                        if pd.notna(row.get("url_logo"))
                        else row.get("url_img_ecurie")
                    )
                    if pd.notna(url_logo) and str(url_logo).startswith("http"):
                        st.image(str(url_logo), width=120)

                    nom = (
                        row.get("nom_ecurie")
                        if pd.notna(row.get("nom_ecurie"))
                        else f"Écurie #{id_ecurie}"
                    )
                    st.markdown(f"### {nom}")
                    if pd.notna(row.get("id_pays")):
                        code_pays = escape(str(row["id_pays"]).strip().upper())
                        st.markdown(
                            f"<div style='display:flex; align-items:center; gap:6px; font-size:0.875rem; opacity:0.8; margin-bottom:10px'>"
                            f"<span>Nationalité : <strong>{code_pays}</strong></span>"
                            f"<img src='https://flagsapi.com/{code_pays}/flat/64.png' "
                            f"alt='{code_pays}' width='20' style='vertical-align:middle; border-radius:2px;' />"
                            f"</div>",
                            unsafe_allow_html=True,
                        )

                    m1, m2, m3 = st.columns(3)
                    m1.metric("Grands Prix", int(row["nb_gp"]))
                    m2.metric("Pilotes", int(row["nb_pilotes"]))
                    m3.metric("Tours", f"{int(row['nb_tours']):,}".replace(",", " "))

                    liste_pilotes = pilotes_par_ecurie.get(id_ecurie, [])
                    if liste_pilotes:
                        with st.expander(f"Pilotes ({len(liste_pilotes)})"):
                            st.markdown("".join(liste_pilotes), unsafe_allow_html=True)