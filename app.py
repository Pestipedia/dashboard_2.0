import json
import pandas as pd
import streamlit as st
import os


st.set_page_config(
    page_title="Dashboard PESTIPEDIA — Financeur",
    page_icon="🩺",
    layout="wide",
)

DATA_DIR = "data"

@st.cache_data
def load_csv(name: str) -> pd.DataFrame:
    path = os.path.join(DATA_DIR, name)
    if not os.path.exists(path):
        return pd.DataFrame()
    return pd.read_csv(path)

st.title("Tableau de bord financeur — Déploiement national PESTIPEDIA")
st.caption("Consultations « Expositions prénatales aux pesticides & pathologies pédiatriques » — Données alimentées via pipeline Google Colab")

df_crppe = load_csv("saisie_crppe.csv")
df_projets = load_csv("projets_recherche.csv")
df_arg = load_csv("argumentaires_scientifiques.csv")
df_pp = load_csv("pestiperinat_shs.csv")
df_flyers = load_csv("acteurs_flyers.csv")
df_nodes = load_csv("mapping_nodes.csv")
df_edges = load_csv("mapping_edges.csv")

# Barre latérale : filtre CRPPE
st.sidebar.header("Filtres")
crppe_options = ["TOUS"]
if not df_crppe.empty and "crppe" in df_crppe.columns:
    crppe_options += sorted(df_crppe["crppe"].dropna().unique().tolist())

selected_crppe = st.sidebar.selectbox("CRPPE / Territoire", crppe_options, index=0)

if df_crppe.empty:
    st.warning("Aucun fichier data/saisie_crppe.csv trouvé. Exécutez d\'abord le script de mise à jour dans Google Colab.")
    st.stop()

df_filtered = df_crppe.copy()
if selected_crppe != "TOUS":
    df_filtered = df_filtered[df_filtered["crppe"] == selected_crppe]

num_cols = [
    "file_active", "quest_envoyes", "quest_recus",
    "cs_indiquees", "cs_realisees", "demarches_conseillees",
    "demarches_abouties", "etp_mobilises"
]
for c in num_cols:
    if c in df_filtered.columns:
        df_filtered[c] = pd.to_numeric(df_filtered[c], errors="coerce").fillna(0)

tab_dash, tab_recrut, tab_rech, tab_arg, tab_pp, tab_fly, tab_map = st.tabs([
    "Dashboard KPI",
    "Recrutement & Profils",
    "Projets recherche",
    "Argumentaires",
    "Pestiperinat (SHS)",
    "Acteurs & Flyers",
    "Mapping réseau",
])

with tab_dash:
    c1, c2, c3, c4, c5 = st.columns(5)
    file_active = int(df_filtered["file_active"].sum())
    q_env = int(df_filtered["quest_envoyes"].sum())
    q_rec = int(df_filtered["quest_recus"].sum())
    cs_real = int(df_filtered["cs_realisees"].sum())
    fivp_ok = int(df_filtered["demarches_abouties"].sum())

    c1.metric("File active", f"{file_active:,}".replace(",", " "))
    c2.metric("Questionnaires envoyés", f"{q_env:,}".replace(",", " "))
    taux_ret = (q_rec / q_env * 100) if q_env else 0
    c3.metric("Questionnaires reçus", f"{q_rec:,}".replace(",", " "), f"{taux_ret:.1f} %")
    c4.metric("CS réalisées", f"{cs_real:,}".replace(",", " "))
    c5.metric("Démarches abouties (FIVP)", f"{fivp_ok:,}".replace(",", " "))

    c6, c7, c8, c9 = st.columns(4)
    cs_ind = int(df_filtered["cs_indiquees"].sum())
    dem_cons = int(df_filtered["demarches_conseillees"].sum())
    etp_tot = float(df_filtered["etp_mobilises"].sum())
    taux_cs = (cs_real / cs_ind * 100) if cs_ind else 0
    c6.metric("CS indiquées", f"{cs_ind:,}".replace(",", " "))
    c7.metric("Taux réalisation CS", f"{taux_cs:.1f} %")
    c8.metric("Démarches conseillées", f"{dem_cons:,}".replace(",", " "))
    c9.metric("ETP mobilisés", f"{etp_tot:.2f}")

    st.subheader("Synthèse par pathologie")
    by_patho = (
        df_filtered.groupby("pathologie", dropna=False)[
            ["file_active", "quest_envoyes", "quest_recus", "cs_indiquees", "cs_realisees", "demarches_conseillees", "demarches_abouties"]
        ]
        .sum()
        .reset_index()
    )
    by_patho["taux_retour_%"] = (by_patho["quest_recus"] / by_patho["quest_envoyes"].replace(0, pd.NA) * 100).round(1)
    by_patho["taux_aboutissement_%"] = (by_patho["demarches_abouties"] / by_patho["demarches_conseillees"].replace(0, pd.NA) * 100).round(1)
    st.dataframe(by_patho, use_container_width=True, hide_index=True)

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        st.bar_chart(by_patho.set_index("pathologie")[["file_active", "quest_envoyes", "quest_recus"]])
    with col_g2:
        st.bar_chart(by_patho.set_index("pathologie")[["cs_indiquees", "cs_realisees", "demarches_conseillees", "demarches_abouties"]])

with tab_recrut:
    st.subheader("Recrutement, profondeur rétrospective, professions parentales & ETP")
    cols_show = [c for c in [
        "crppe", "pathologie", "type_recrutement", "retro_profondeur", "prospectif_debut",
        "professions_pere", "professions_mere", "etp_mobilises", "commentaires"
    ] if c in df_filtered.columns]
    st.dataframe(df_filtered[cols_show], use_container_width=True, hide_index=True)

with tab_rech:
    st.subheader("Projets de recherche en parallèle")
    st.dataframe(df_projets, use_container_width=True, hide_index=True)

with tab_arg:
    st.subheader("Argumentaires scientifiques par pathologie")
    st.dataframe(df_arg, use_container_width=True, hide_index=True)

with tab_pp:
    st.subheader("PESTIPERINAT — Projet sociologique & publications")
    st.dataframe(
        df_pp,
        use_container_width=True,
        hide_index=True,
        column_config={"lien_url": st.column_config.LinkColumn("Lien publication")} if "lien_url" in df_pp.columns else None,
    )

with tab_fly:
    st.subheader("Acteurs sollicités, flyers distribués & effets produits")
    if not df_flyers.empty and "flyers_distribues" in df_flyers.columns:
        total_flyers = int(pd.to_numeric(df_flyers["flyers_distribues"], errors="coerce").fillna(0).sum())
        st.metric("Total flyers distribués", f"{total_flyers:,}".replace(",", " "))
    st.dataframe(df_flyers, use_container_width=True, hide_index=True)

with tab_map:
    st.subheader("Mapping du réseau PESTIPEDIA (Nœuds & Liens)")
    col_n, col_e = st.columns(2)
    with col_n:
        st.markdown("**Nœuds (acteurs)**")
        st.dataframe(df_nodes, use_container_width=True, hide_index=True)
    with col_e:
        st.markdown("**Liens (relations)**")
        st.dataframe(df_edges, use_container_width=True, hide_index=True)

    if not df_nodes.empty and not df_edges.empty:
        try:
            import networkx as nx
            from pyvis.network import Network
            import streamlit.components.v1 as components

            G = nx.DiGraph()
            for _, r in df_nodes.iterrows():
                G.add_node(str(r["id_noeud"]), label=str(r.get("nom", r["id_noeud"])), title=str(r.get("categorie", "")))
            for _, r in df_edges.iterrows():
                G.add_edge(str(r["id_source"]), str(r["id_cible"]), title=str(r.get("type_lien", "")))

            net = Network(height="460px", width="100%", directed=True, bgcolor="#FFFFFF", font_color="#0F3D3E")
            net.from_nx(G)
            html_path = "/tmp/pestipedia_graph.html"
            net.save_graph(html_path)
            with open(html_path, "r", encoding="utf-8") as f:
                components.html(f.read(), height=480, scrolling=True)
        except Exception as e:
            st.info(f"Graphe interactif optionnel (installer networkx & pyvis) : {e}")
