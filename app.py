"""
Tableau de bord Data to Survive — F1 (1996–2026).

Lancement : streamlit run app.py
"""

import base64
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Data to Survive — F1 Performance",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="expanded",
)

from onglets import accueil, circuits, ecuries, entonnoir, graph
from onglets.circuits import construire_mapping_circuits, formater_nom_circuit

GOLD_DIR = Path("data/03_gold")
IMAGE_BANDEAU_PATH = Path("assets/la_team.jpg")
SVG_F1_PATH = Path("assets/f1-triple.svg")
HAUTEUR_BANDEAU_PX = 240

CIRCUITS_CIBLES_SLUGS = {
    "monza",
    "monaco",
    "spa",
    "spa-francorchamps",
    "silverstone",
    "suzuka",
}

ERES = {
    "Toute l'ère moderne (1997–2026)": (1997, 2026),
    "Tout l'historique disponible": None,
    "V10 (1997–2005)": (1997, 2005),
    "V8 (2006–2013)": (2006, 2013),
    "V6 Hybride (2014–2016)": (2014, 2016),
    "Aéro (2017–2021)": (2017, 2021),
    "Effet de sol (2022–2025)": (2022, 2025),
}


def charger_css(chemin: str = "assets/style.css") -> None:
    css_path = Path(chemin)
    if css_path.exists():
        st.markdown(
            f"<style>{css_path.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )


@st.cache_data
def _charger_image_base64(chemin: Path) -> str | None:
    if not chemin.exists():
        return None
    suffix = chemin.suffix.lower()
    if suffix == ".svg":
        mime = "image/svg+xml"
    elif suffix == ".png":
        mime = "image/png"
    else:
        mime = "image/jpeg"
    b64 = base64.b64encode(chemin.read_bytes()).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def _afficher_bandeau_global(titre: str = "Data to Survive — Vitesse & Chronos F1") -> None:
    img_uri = _charger_image_base64(IMAGE_BANDEAU_PATH)
    svg_uri = _charger_image_base64(SVG_F1_PATH)

    svg_html = (
        f'<img class="app-banner-svg" src="{svg_uri}" alt="F1 FLX" />'
        if svg_uri
        else ""
    )

    if not img_uri:
        st.markdown(
            f"""
            <style>
            .app-header-fallback {{
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 16px;
                margin-bottom: 14px;
            }}
            .app-header-fallback h1 {{
                margin: 0;
                padding: 0;
                font-size: 2rem;
                line-height: 1.2;
                color: #FFFFFF;
            }}
            .app-banner-svg {{
                height: 46px;
                width: auto;
                flex-shrink: 0;
            }}
            </style>
            <div class="app-header-fallback">
                <h1>{titre}</h1>
                {svg_html}
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.markdown(
        f"""
        <style>
        .app-banner {{
            position: relative;
            border-radius: 14px;
            min-height: {HAUTEUR_BANDEAU_PX}px;
            padding: 24px 28px;
            margin-bottom: 14px;
            display: flex;
            flex-direction: column;
            justify-content: flex-end;
            background-image:
                linear-gradient(90deg, rgba(14, 17, 23, 0.88) 0%, rgba(14, 17, 23, 0.55) 55%, rgba(14, 17, 23, 0.25) 100%),
                url("{img_uri}");
            background-size: cover;
            background-position: center 35%;
            border: 1px solid rgba(255, 255, 255, 0.14);
            overflow: hidden;
        }}
        .app-banner-title-row {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 16px;
            width: 100%;
        }}
        .app-banner h1 {{
            margin: 0;
            padding: 0;
            font-size: 2rem;
            line-height: 1.2;
            color: #FFFFFF;
            text-shadow: 0 2px 10px rgba(0, 0, 0, 0.85);
        }}
        .app-banner-svg {{
            height: 46px;
            width: auto;
            flex-shrink: 0;
            margin-left: auto;
            filter: drop-shadow(0 2px 8px rgba(0, 0, 0, 0.85));
        }}
        </style>
        <div class="app-banner">
            <div class="app-banner-title-row">
                <h1>{titre}</h1>
                {svg_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data
def charger_donnees_gold() -> tuple[
    pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame
]:
    circuits_path = GOLD_DIR / "circuits.csv"
    gp_path = GOLD_DIR / "grand_prix.csv"
    status_path = GOLD_DIR / "status.csv"
    laps_path = GOLD_DIR / "resultats_laps.csv"
    ecuries_path = GOLD_DIR / "ecuries.csv"
    pilotes_path = GOLD_DIR / "pilotes.csv"

    df_circuits = pd.read_csv(circuits_path, encoding="utf-8") if circuits_path.exists() else pd.DataFrame()
    df_gp = pd.read_csv(gp_path, encoding="utf-8") if gp_path.exists() else pd.DataFrame()
    df_status = pd.read_csv(status_path, encoding="utf-8") if status_path.exists() else pd.DataFrame()
    df_laps = pd.read_csv(laps_path, encoding="utf-8", low_memory=False) if laps_path.exists() else pd.DataFrame()
    df_ecuries = pd.read_csv(ecuries_path, encoding="utf-8") if ecuries_path.exists() else pd.DataFrame()
    df_pilotes = pd.read_csv(pilotes_path, encoding="utf-8") if pilotes_path.exists() else pd.DataFrame()

    if not df_laps.empty and "id_status" in df_laps.columns and "id_statu" not in df_laps.columns:
        df_laps = df_laps.rename(columns={"id_status": "id_statu"})

    if not df_pilotes.empty and "id_pilote" in df_pilotes.columns:
        df_pilotes = df_pilotes.drop_duplicates(subset=["id_pilote"]).reset_index(drop=True)

    if not df_circuits.empty:
        df_circuits["id_circuit"] = pd.to_numeric(df_circuits["id_circuit"], errors="coerce").astype("Int64")
        slug_col = "ref_circuit" if "ref_circuit" in df_circuits.columns else "nom_circuit"
        nom_col = "nom_officiel" if "nom_officiel" in df_circuits.columns else "nom_circuit"
        df_circuits["label_circuit"] = df_circuits.apply(
            lambda r: formater_nom_circuit(r.get(slug_col, ""), r.get(nom_col)),
            axis=1,
        )

    if not df_laps.empty and not df_gp.empty:
        df_laps = df_laps.merge(
            df_gp[["id_grand_prix", "id_saison", "id_circuit", "nom_grand_prix", "date_grand_prix"]],
            on="id_grand_prix",
            how="left",
        )
        df_laps["annee"] = pd.to_numeric(df_laps["id_saison"], errors="coerce")

    return df_circuits, df_gp, df_status, df_laps, df_ecuries, df_pilotes


charger_css()
df_circuits, df_gp, df_status, df_laps, df_ecuries, df_pilotes = charger_donnees_gold()

# =============================================================================
# BARRE LATÉRALE
# =============================================================================
logo_texte_path = Path("assets/logo_text_color.png")
if logo_texte_path.exists():
    st.sidebar.image(str(logo_texte_path), use_container_width=True)
else:
    st.sidebar.caption("Vitesse & Chronos en course")

st.sidebar.divider()
st.sidebar.subheader("Filtres")

mapping_circuits = construire_mapping_circuits(df_circuits, df_gp)

ids_disponibles: list[int] = []
if not df_circuits.empty and "id_circuit" in df_circuits.columns:
    ids_disponibles.extend(
        int(x) for x in df_circuits["id_circuit"].dropna().unique().tolist()
    )
if not df_gp.empty and "id_circuit" in df_gp.columns:
    for x in pd.to_numeric(df_gp["id_circuit"], errors="coerce").dropna().unique().tolist():
        cid = int(x)
        if cid not in ids_disponibles:
            ids_disponibles.append(cid)

label_to_ids: dict[str, list[int]] = {}
for cid in ids_disponibles:
    lbl = mapping_circuits.get(cid, f"Circuit #{cid}").strip()
    if lbl:
        label_to_ids.setdefault(lbl, []).append(cid)

col_slug = "ref_circuit" if "ref_circuit" in df_circuits.columns else "nom_circuit"
if label_to_ids:
    tous_circuits = sorted(label_to_ids.keys())
    if not df_circuits.empty and {"id_circuit", col_slug}.issubset(df_circuits.columns):
        cibles_ids = set(
            int(x)
            for x in df_circuits.loc[
                df_circuits[col_slug].astype(str).str.strip().str.lower().isin(CIRCUITS_CIBLES_SLUGS),
                "id_circuit",
            ]
            .dropna()
            .unique()
            .tolist()
        )
        circuits_cibles = sorted(
            lbl for lbl, cids in label_to_ids.items() if any(cid in cibles_ids for cid in cids)
        ) or tous_circuits
    else:
        circuits_cibles = tous_circuits
else:
    tous_circuits = ["Monza", "Monaco", "Spa-Francorchamps", "Silverstone", "Suzuka"]
    circuits_cibles = tous_circuits

perimetre_circuits = st.sidebar.selectbox(
    "Circuits",
    options=[
        "Nos 5 circuits cibles",
        "Tous les circuits",
        "Sélection personnalisée",
    ],
    index=0,
)

if perimetre_circuits == "Nos 5 circuits cibles":
    circuits_selectionnes = circuits_cibles
elif perimetre_circuits == "Tous les circuits":
    circuits_selectionnes = tous_circuits
else:
    circuits_selectionnes = st.sidebar.multiselect(
        "Choisir les circuits",
        options=tous_circuits,
        default=circuits_cibles,
    )

ere_choisie = st.sidebar.selectbox("Ère de réglementation", options=list(ERES.keys()), index=0)

if not df_gp.empty and "id_saison" in df_gp.columns:
    annee_min = int(df_gp["id_saison"].min())
    annee_max = int(df_gp["id_saison"].max())
elif not df_laps.empty and "annee" in df_laps.columns and df_laps["annee"].notna().any():
    annee_min = int(df_laps["annee"].min())
    annee_max = int(df_laps["annee"].max())
else:
    annee_min, annee_max = 1996, 2026

if ERES[ere_choisie] is None:
    plage_defaut = (annee_min, annee_max)
else:
    plage_defaut = (
        max(annee_min, ERES[ere_choisie][0]),
        min(annee_max, ERES[ere_choisie][1]),
    )

if plage_defaut[0] > plage_defaut[1]:
    plage_defaut = (annee_min, annee_max)

annees_selectionnees = st.sidebar.slider(
    "Plage de saisons",
    min_value=annee_min,
    max_value=annee_max,
    value=plage_defaut,
)

uniquement_termines = st.sidebar.checkbox("Courses / tours validés uniquement", value=True)
exclure_tours_lents = st.sidebar.checkbox("Exclure les 2 premiers tours et le dernier tour", value=True)

# =============================================================================
# FILTRAGE DYNAMIQUE
# =============================================================================
debut, fin = annees_selectionnees
circuits_actifs = circuits_selectionnes or []
ids_circuits_actifs = [
    cid for lbl in circuits_actifs for cid in label_to_ids.get(lbl, [])
]

if not df_status.empty and {"id_statu", "libelle_statu"}.issubset(df_status.columns):
    mask_valide = df_status["libelle_statu"].astype(str).str.match(
        r"^(Finished|\+\d+\s+Laps?)$", case=False, na=False
    )
    ids_status_valides = set(df_status.loc[mask_valide, "id_statu"].tolist()) or {1, *range(11, 20)}
else:
    ids_status_valides = {1, *range(11, 20)}

df_gp_filtre = df_gp.copy()
if not df_gp_filtre.empty:
    df_gp_filtre = df_gp_filtre[df_gp_filtre["id_saison"].between(debut, fin)]
    if perimetre_circuits != "Tous les circuits":
        if ids_circuits_actifs:
            df_gp_filtre = df_gp_filtre[df_gp_filtre["id_circuit"].isin(ids_circuits_actifs)]
        else:
            df_gp_filtre = df_gp_filtre.iloc[0:0]

df_laps_annees = pd.DataFrame()
df_laps_circuits = pd.DataFrame()
df_laps_filtres = pd.DataFrame()

if not df_laps.empty and "annee" in df_laps.columns:
    df_laps_annees = df_laps[df_laps["annee"].between(debut, fin)]

    if perimetre_circuits == "Tous les circuits":
        df_laps_circuits = df_laps_annees
    elif ids_circuits_actifs and "id_circuit" in df_laps_annees.columns:
        df_laps_circuits = df_laps_annees[df_laps_annees["id_circuit"].isin(ids_circuits_actifs)]
    else:
        df_laps_circuits = df_laps_annees.iloc[0:0]

    if uniquement_termines and "id_statu" in df_laps_circuits.columns:
        df_laps_filtres = df_laps_circuits[df_laps_circuits["id_statu"].isin(ids_status_valides)]
    else:
        df_laps_filtres = df_laps_circuits

if perimetre_circuits == "Tous les circuits":
    nb_circuits_affiches = (
        int(df_laps_circuits["id_circuit"].nunique())
        if not df_laps_circuits.empty and "id_circuit" in df_laps_circuits.columns
        else int(df_circuits["id_circuit"].nunique()) if not df_circuits.empty else 0
    )
else:
    nb_circuits_affiches = len(circuits_actifs)

# =============================================================================
# CONTENU PRINCIPAL
# =============================================================================
_afficher_bandeau_global("Data to Survive — Vitesse & Chronos F1")

contexte = {
    "circuits": circuits_actifs,
    "nb_circuits_affiches": nb_circuits_affiches,
    "perimetre_circuits": perimetre_circuits,
    "ids_circuits": None if perimetre_circuits == "Tous les circuits" else ids_circuits_actifs,
    "ere": ere_choisie,
    "nb_eres": len(ERES) - 2,
    "annees": annees_selectionnees,
    "uniquement_termines": uniquement_termines,
    "exclure_tours_lents": exclure_tours_lents,
    "df_circuits": df_circuits,
    "df_ecuries": df_ecuries,
    "df_pilotes": df_pilotes,
    "df_grand_prix": df_gp_filtre,
    "df_status": df_status,
    "df_laps": df_laps_filtres,
    "df_laps_total": df_laps,
    "df_laps_annees": df_laps_annees,
    "df_laps_circuits": df_laps_circuits,
    "df_laps_filtres": df_laps_filtres,
}

tab_accueil, tab_entonnoir, tab_graph, tab_circuits, tab_ecuries = st.tabs(
    ["Accueil", "Entonnoir", "Graphiques", "Circuits", "Écuries"]
)

with tab_accueil:
    accueil.afficher(contexte)

with tab_entonnoir:
    entonnoir.afficher(contexte)

with tab_graph:
    graph.afficher(contexte)

with tab_circuits:
    circuits.afficher(contexte)

with tab_ecuries:
    ecuries.afficher(contexte)