import pandas as pd
import streamlit as st

def _est_admin() -> bool:
    """Vérifie si l'utilisateur connecté possède le rôle admin."""
    for cle in ("user", "utilisateur", "current_user", "auth_user", "profil"):
        val = st.session_state.get(cle)
        if isinstance(val, dict):
            role = str(val.get("role", "")).strip().lower()
            if role:
                return role == "admin"

    role_direct = str(
        st.session_state.get("role")
        or st.session_state.get("user_role")
        or ""
    ).strip().lower()
    return role_direct == "admin"


@st.cache_data(ttl=300)
def _charger_table_users() -> pd.DataFrame:
    """Charge la table USERS depuis Snowflake."""
    conn = st.connection("snowflake")
    df = conn.query('SELECT NOM_USER, ROLE FROM DTOS.GOLD.USERS', ttl=300)
    df.columns = df.columns.str.lower()
    return df


def afficher() -> None:
    """Affiche l'onglet d'administration réservé aux utilisateurs admin."""
    st.subheader("Administration — Utilisateurs")

    if not _est_admin():
        st.error("Accès refusé : cet onglet est réservé aux administrateurs.")
        st.stop()

    col_info, col_btn = st.columns([4, 1])
    with col_btn:
        if st.button("Rafraîchir", key="btn_refresh_users"):
            _charger_table_users.clear()
            st.rerun()

    try:
        df_users = _charger_table_users()
    except Exception as exc:
        st.error(f"Impossible de charger la table des utilisateurs : {exc}")
        return

    if df_users is None or df_users.empty:
        st.info("Aucun utilisateur trouvé dans la table `USERS`.")
        return

    df_affichage = df_users.copy()

    # Filtre optionnel par rôle ou recherche rapide
    recherche = st.text_input(
        "Rechercher un utilisateur",
        placeholder="Filtrer sur les colonnes affichées...",
        key="filtre_admin_users",
    ).strip().lower()

    if recherche:
        masque = df_affichage.apply(
            lambda ligne: ligne.astype(str).str.lower().str.contains(recherche, na=False).any(),
            axis=1,
        )
        df_affichage = df_affichage[masque]

    with col_info:
        st.caption(f"{len(df_affichage)} utilisateur(s) affiché(s) sur {len(df_users)}")

    st.dataframe(df_affichage, width="stretch", hide_index=True)