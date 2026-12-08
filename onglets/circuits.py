"""
Onglet Circuits et utilitaires de normalisation des noms et tracés F1.
"""

import base64
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
LAYOUTS_DIR = ROOT_DIR / "assets" / "track_layouts" / "white"

# Libellés d'affichage forcés pour les 5 circuits cibles du projet
NOMS_FORMATES_CIRCUITS = {
    "monza": "Monza",
    "monaco": "Monaco",
    "spa": "Spa-Francorchamps",
    "spa-francorchamps": "Spa-Francorchamps",
    "silverstone": "Silverstone",
    "suzuka": "Suzuka",
}


def get_dernier_layout(nom_circuit: str | None) -> Path | None:
    """Retourne le tracé SVG le plus récent d'un circuit selon le suffixe numérique du fichier."""
    slug = str(nom_circuit or "").strip().lower()
    if not slug or not LAYOUTS_DIR.exists():
        return None
    fichiers = list(LAYOUTS_DIR.glob(f"{slug}-*.svg"))
    if not fichiers:
        return None
    return max(fichiers, key=lambda p: int(p.stem.rsplit("-", 1)[1]))


def formater_nom_circuit(nom_circuit: str | None, nom_officiel: str | None = None) -> str:
    """Normalise le nom affiché d'un circuit depuis son slug ou son nom officiel."""
    slug = str(nom_circuit or "").strip().lower()
    if slug in NOMS_FORMATES_CIRCUITS:
        return NOMS_FORMATES_CIRCUITS[slug]
    if pd.notna(nom_officiel) and str(nom_officiel).strip():
        return str(nom_officiel).strip()
    if slug:
        return slug.replace("_", " ").replace("-", " ").title()
    return ""


def construire_mapping_circuits(
    df_circuits: pd.DataFrame | None,
    df_gp: pd.DataFrame | None = None,
) -> dict[int, str]:
    """Construit le mapping {id_circuit: libellé} en priorisant le référentiel circuits."""
    mapping: dict[int, str] = {}

    # Repli initial via le nom de Grand Prix le plus fréquent si absent du référentiel
    if df_gp is not None and not df_gp.empty and {"id_circuit", "nom_grand_prix"}.issubset(df_gp.columns):
        gp_tmp = df_gp[["id_circuit", "nom_grand_prix"]].dropna(subset=["id_circuit", "nom_grand_prix"]).copy()
        gp_tmp["id_circuit"] = pd.to_numeric(gp_tmp["id_circuit"], errors="coerce")
        gp_tmp["nom_grand_prix"] = gp_tmp["nom_grand_prix"].astype(str).str.strip()
        gp_tmp = gp_tmp.dropna(subset=["id_circuit"])
        gp_tmp = gp_tmp[gp_tmp["nom_grand_prix"] != ""]

        for cid, grp in gp_tmp.groupby("id_circuit"):
            modes = grp["nom_grand_prix"].mode()
            mapping[int(cid)] = str(modes.iloc[0]) if not modes.empty else str(grp["nom_grand_prix"].iloc[0])

    # Surcharge avec les libellés normalisés de circuits.csv
    if df_circuits is not None and not df_circuits.empty and "id_circuit" in df_circuits.columns:
        c_tmp = df_circuits.copy()
        c_tmp["id_circuit"] = pd.to_numeric(c_tmp["id_circuit"], errors="coerce")
        slug_col = "ref_circuit" if "ref_circuit" in c_tmp.columns else "nom_circuit"
        nom_col = "nom_officiel" if "nom_officiel" in c_tmp.columns else "nom_circuit"
        for _, r in c_tmp.dropna(subset=["id_circuit"]).iterrows():
            cid = int(r["id_circuit"])
            if "label_circuit" in r and pd.notna(r["label_circuit"]) and str(r["label_circuit"]).strip():
                mapping[cid] = str(r["label_circuit"]).strip()
            else:
                lbl = formater_nom_circuit(r.get(slug_col, ""), r.get(nom_col))
                if lbl:
                    mapping[cid] = lbl

    return mapping


def afficher(contexte: dict) -> None:
    """Affiche la grille des circuits actifs avec tracés SVG et statistiques de tours."""
    debut, fin = contexte["annees"]
    exclure_tours_lents = contexte.get("exclure_tours_lents", False)

    st.subheader("Circuits actifs sur la période")
    st.markdown(
        f"Tracés ayant accueilli au moins un Grand Prix sur **{contexte['ere']}** ({debut}–{fin})."
    )

    df_laps = contexte.get("df_laps_filtres")
    df_gp = contexte.get("df_grand_prix")
    df_circuits = contexte.get("df_circuits")

    if df_laps is None or df_laps.empty or "id_circuit" not in df_laps.columns:
        st.info("Aucune donnée disponible pour afficher les circuits sur ce périmètre.")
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

    mapping_circuits = construire_mapping_circuits(df_circuits, df_gp)

    # Agrégation des métriques par circuit puis enrichissement avec les métadonnées
    agg_circuits = (
        df_laps.dropna(subset=["id_circuit"])
        .groupby("id_circuit", as_index=False)
        .agg(
            nb_gp=("id_grand_prix", "nunique"),
            nb_tours=("id_lap", "count"),
        )
        .sort_values("nb_tours", ascending=False)
        .reset_index(drop=True)
    )

    if df_circuits is not None and not df_circuits.empty and "id_circuit" in df_circuits.columns:
        agg_circuits = agg_circuits.merge(df_circuits, on="id_circuit", how="left")

    st.metric("Circuits couverts", len(agg_circuits))
    st.markdown("<br>", unsafe_allow_html=True)

    slug_col = "ref_circuit" if "ref_circuit" in agg_circuits.columns else "nom_circuit"
    nom_col = "nom_officiel" if "nom_officiel" in agg_circuits.columns else "nom_circuit"

    # Affichage en grille de 3 cartes par ligne
    cols_par_ligne = 3
    for i in range(0, len(agg_circuits), cols_par_ligne):
        cols = st.columns(cols_par_ligne)
        for col, (_, row) in zip(cols, agg_circuits.iloc[i : i + cols_par_ligne].iterrows()):
            cid = int(row["id_circuit"])
            nom_affiche = mapping_circuits.get(cid, f"Circuit #{cid}")
            slug_val = row.get(slug_col)
            nom_off_val = row.get(nom_col)
            dans_ref_circuits = pd.notna(slug_val) or pd.notna(nom_off_val)

            with col:
                with st.container(border=True):
                    layout_path = get_dernier_layout(slug_val) if pd.notna(slug_val) else None
                    if layout_path is not None and layout_path.exists():
                        b64_svg = base64.b64encode(layout_path.read_bytes()).decode("utf-8")
                        st.markdown(
                            f"<div class='circuit-layout-wrapper'>"
                            f"<img class='circuit-layout-img' src='data:image/svg+xml;base64,{b64_svg}' />"
                            f"</div>",
                            unsafe_allow_html=True,
                        )

                    st.markdown(f"### {nom_affiche}")

                    if dans_ref_circuits:
                        code_pays = (
                            row.get("id_pays")
                            if pd.notna(row.get("id_pays")) and str(row.get("id_pays")).strip()
                            else "—"
                        )
                        sous_titre = (
                            f"<div style='display:flex; align-items:center; gap:6px; font-size:0.875rem; opacity:0.8; margin-bottom:10px'>"
                            f"<span>{nom_off_val} · Pays : <strong>{code_pays}</strong></span>"
                            f"<img src='https://flagsapi.com/{code_pays}/flat/64.png' "
                            f"alt='{code_pays}' width='20' style='vertical-align:middle; border-radius:2px;' />"
                            f"</div>"
                        )
                        st.markdown(sous_titre, unsafe_allow_html=True,)
                    else:
                        st.caption("Source : **grand_prix.csv**")

                    m1, m2 = st.columns(2)
                    m1.metric("Grands Prix", int(row["nb_gp"]))
                    m2.metric("Tours retenus", f"{int(row['nb_tours']):,}".replace(",", " "))