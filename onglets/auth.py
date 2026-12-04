import bcrypt
import streamlit as st

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))

def verifier_connexion(nom_user: str, mdp_user: str):
    conn = st.connection("snowflake")
    df = conn.query(
        """
        SELECT ID_USER, NOM_USER, MDP_USER, ROLE
        FROM DTOS.GOLD.USERS
        WHERE NOM_USER = :1
        """,
        params=[nom_user],
        ttl=0  # Jamais de cache sur une vérification de mot de passe
    )
    if not df.empty:
        df.columns = df.columns.str.upper()
        hash_en_base = df.iloc[0]["MDP_USER"]
        if verify_password(mdp_user, hash_en_base):
            return {
                "id_user": int(df.iloc[0]["ID_USER"]),
                "nom_user": df.iloc[0]["NOM_USER"],
                "role": df.iloc[0]["ROLE"],
            }
    return None

def gerer_acces() -> bool:
    """Affiche le formulaire de connexion si non connecté, ou le bouton de déconnexion en sidebar."""
    if "user" not in st.session_state:
        st.session_state["user"] = None

    # Cas 1 : L'utilisateur est déjà connecté
    if st.session_state["user"] is not None:
        user = st.session_state["user"]
        with st.sidebar:
            st.markdown(f"Connecté : **{user['nom_user']}** (`{user['role']}`)")
            if st.button("Se déconnecter", use_container_width=True):
                st.session_state["user"] = None
                st.rerun()
        return True

    # Cas 2 : L'utilisateur n'est pas connecté -> formulaire unique au centre de l'écran
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.title("Accès Data to Survive")
        with st.form("form_login"):
            nom = st.text_input("Identifiant")
            mdp = st.text_input("Mot de passe", type="password")
            if st.form_submit_button("Se connecter", use_container_width=True):
                user_info = verifier_connexion(nom, mdp)
                if user_info:
                    st.session_state["user"] = user_info
                    st.rerun()
                else:
                    st.error("Identifiant ou mot de passe incorrect.")

    return False

# La table users dont ce script a besoin est définie par 3 variables :
# nom_user, mdp_user crée à partir d'un mot de passe prédéfini, hashé sur le terminal et stocké dans sa version hashée (aucun mdp en clair sur GitHub) grâce à un worksheet Snowsight sql (avec INSERT INTO USERS) et enfin role qui définit les droits du user (admin / lecteur /...)