# app.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.io as pio
from fpdf import FPDF
from docx import Document
from docx.shared import Inches
import io
import base64
import os

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="NCA Togo - Dashboard de Pilotage",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- FONCTIONS UTILES ---
def clean_data(df):
    """Nettoie et prépare le DataFrame."""
    df['Montant_Prime_FCFA'] = pd.to_numeric(df['Montant_Prime_FCFA'], errors='coerce')
    df['Montant_Sinistre_FCFA'] = pd.to_numeric(df['Montant_Sinistre_FCFA'], errors='coerce')
    df.dropna(subset=['Montant_Prime_FCFA'], inplace=True)
    df['Date_Souscription'] = pd.to_datetime(df['Date_Souscription'], errors='coerce')
    df.dropna(subset=['Date_Souscription'], inplace=True)
    df['Montant_Sinistre_FCFA'].fillna(0, inplace=True)
    df['Statut_Sinistre'].fillna("Aucun", inplace=True)
    return df

def create_pdf_report(df_filtered, start_date, end_date):
    """Crée un rapport PDF esthétique et professionnel (toujours sur fond blanc)."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, txt="Rapport d'Analyse Exploratoire - NCA Togo", ln=True, align="C")
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 10, txt=f"Période du {start_date.strftime('%d/%m/%Y')} au {end_date.strftime('%d/%m/%Y')}", ln=True, align="C")
    pdf.ln(10)
    if not os.path.exists("temp_charts"):
        os.makedirs("temp_charts")
    color_palette = px.colors.qualitative.Pastel
    pio.templates.default = "plotly_white"
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "1. Répartition des Contrats par Région", ln=True)
    pdf.set_font("Arial", "", 11)
    fig1 = px.pie(df_filtered, names='Region', title='', color_discrete_sequence=color_palette)
    fig1.update_layout(showlegend=True)
    fig1.write_image("temp_charts/fig1.png", scale=2)
    pdf.image("temp_charts/fig1.png", w=170)
    pdf.ln(5)
    pdf.add_page()
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "2. Nombre de Contrats par Type d'Assurance", ln=True)
    pdf.set_font("Arial", "", 11)
    df_type_counts_pdf = df_filtered['Type_Assurance'].value_counts().reset_index()
    df_type_counts_pdf.columns = ['Type_Assurance', 'Nombre_de_Contrats']
    fig2 = px.bar(df_type_counts_pdf, x='Type_Assurance', y='Nombre_de_Contrats', title='',
                  color='Type_Assurance', color_discrete_sequence=color_palette,
                  labels={'Type_Assurance': "Type d'Assurance", 'Nombre_de_Contrats': 'Nombre de Contrats'})
    fig2.write_image("temp_charts/fig2.png", scale=2)
    pdf.image("temp_charts/fig2.png", w=170)
    pdf.ln(5)
    sinistres_df = df_filtered[df_filtered['Statut_Sinistre'] != 'Aucun']
    if not sinistres_df.empty:
        pdf.set_font("Arial", "B", 14)
        pdf.cell(0, 10, "3. Répartition des Sinistres par Statut", ln=True)
        pdf.set_font("Arial", "", 11)
        fig3 = px.pie(sinistres_df, names='Statut_Sinistre', title='', color_discrete_sequence=color_palette)
        fig3.write_image("temp_charts/fig3.png", scale=2)
        pdf.image("temp_charts/fig3.png", w=170)
    return pdf

def create_word_report(df_filtered, start_date, end_date):
    """Crée un rapport Word (.docx) de l'analyse exploratoire."""
    document = Document()
    document.add_heading("Rapport d'Analyse Exploratoire - NCA Togo", level=0)
    p = document.add_paragraph()
    p.add_run(f"Période du {start_date.strftime('%d/%m/%Y')} au {end_date.strftime('%d/%m/%Y')}").italic = True
    if not os.path.exists("temp_charts"):
        os.makedirs("temp_charts")
    color_palette = px.colors.qualitative.Pastel
    pio.templates.default = "plotly_white"
    document.add_heading("1. Répartition des Contrats par Région", level=2)
    fig1 = px.pie(df_filtered, names='Region', title='', color_discrete_sequence=color_palette)
    fig1.update_layout(showlegend=True)
    fig1.write_image("temp_charts/fig1.png", scale=2)
    document.add_picture("temp_charts/fig1.png", width=Inches(6.0))
    document.add_heading("2. Nombre de Contrats par Type d'Assurance", level=2)
    df_type_counts_word = df_filtered['Type_Assurance'].value_counts().reset_index()
    df_type_counts_word.columns = ['Type_Assurance', 'Nombre_de_Contrats']
    fig2 = px.bar(df_type_counts_word, x='Type_Assurance', y='Nombre_de_Contrats', title='',
                  color='Type_Assurance', color_discrete_sequence=color_palette,
                  labels={'Type_Assurance': "Type d'Assurance", 'Nombre_de_Contrats': 'Nombre de Contrats'})
    fig2.write_image("temp_charts/fig2.png", scale=2)
    document.add_picture("temp_charts/fig2.png", width=Inches(6.0))
    sinistres_df = df_filtered[df_filtered['Statut_Sinistre'] != 'Aucun']
    if not sinistres_df.empty:
        document.add_heading("3. Répartition des Sinistres par Statut", level=2)
        fig3 = px.pie(sinistres_df, names='Statut_Sinistre', title='', color_discrete_sequence=color_palette)
        fig3.write_image("temp_charts/fig3.png", scale=2)
        document.add_picture("temp_charts/fig3.png", width=Inches(6.0))
    doc_io = io.BytesIO()
    document.save(doc_io)
    doc_io.seek(0)
    return doc_io

def get_table_download_link(df, filename, text):
    """Génère un lien pour télécharger un DataFrame en CSV."""
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="{filename}">{text}</a>'
    return href


# --- BARRE LATÉRALE (SIDEBAR) ---
with st.sidebar:
    st.header("1. Personnalisation")
    if 'theme' not in st.session_state:
        st.session_state.theme = 'Clair'
    def change_theme():
        st.session_state.theme = st.session_state.theme_radio
    st.radio(
        "🎨 Choisissez un thème",
        ('Clair', 'Sombre'),
        key='theme_radio',
        on_change=change_theme
    )
    if st.session_state.theme == 'Sombre':
        pio.templates.default = "plotly_dark"
        app_color_palette = px.colors.qualitative.Vivid
    else:
        pio.templates.default = "plotly_white"
        app_color_palette = px.colors.qualitative.Pastel
    st.header("2. Chargement des Données")
    uploaded_files = st.file_uploader(
        "Uploadez les fichiers CSV des agences ici",
        type=["csv"],
        accept_multiple_files=True
    )
    st.header("3. Filtres de l'Analyse")


# --- TITRE ET INTRODUCTION ---
# Le CSS est injecté ici pour s'adapter au thème clair/sombre
if st.session_state.theme == 'Sombre':
    st.markdown("""
    <style>
    .title-container { background-color: #1a1a2e; border: 2px solid #a9a9a9; padding: 20px; border-radius: 10px; text-align: center; margin-bottom: 20px; }
    .title-container h1 { color: #e0e0e0; }
    .footer { position: fixed; left: 0; bottom: 0; width: 100%; background-color: #0E1117; color: #a9a9a9; text-align: center; padding: 10px; font-size: 12px; }
    .footer a { color: #87cefa; }
    </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
    .title-container { background-color: #f0f2f6; border: 2px solid #4F8BF9; padding: 20px; border-radius: 10px; text-align: center; margin-bottom: 20px; }
    .title-container h1 { color: #0033A0; }
    .footer { position: fixed; left: 0; bottom: 0; width: 100%; background-color: #f0f2f6; color: #555; text-align: center; padding: 10px; font-size: 12px; }
    .footer a { color: #0033A0; }
    </style>
    """, unsafe_allow_html=True)

with st.container():
    st.markdown('<div class="title-container"><h1>📊 Dashboard de Pilotage Stratégique - NCA Togo</h1></div>', unsafe_allow_html=True)
st.markdown("""
**Bienvenue sur l'outil d'analyse interactive de NCA Togo.** 
Cette application vous permet de charger, traiter et visualiser les données de performance des agences. 
Utilisez les filtres dans la barre latérale pour explorer les données en profondeur et générez des rapports PDF ou Word en un clic pour vos réunions.
""")
st.markdown("---")


# --- CHARGEMENT ET FILTRAGE DES DONNÉES ---
df = pd.DataFrame()
if not uploaded_files:
    st.info("💡 Mode Démo : Chargement des données pré-générées de 2020 à 2025.")
    demo_files_path = "donnees_brutes_agences"
    if os.path.exists(demo_files_path) and len(os.listdir(demo_files_path)) > 0:
        all_files = [os.path.join(demo_files_path, f) for f in os.listdir(demo_files_path)]
        df_list = [pd.read_csv(f, sep=';') for f in all_files]
        df_raw = pd.concat(df_list, ignore_index=True)
        df = clean_data(df_raw)
    else:
        st.error("Dossier de démo 'donnees_brutes_agences' non trouvé ou vide. Veuillez d'abord exécuter `generate_data.py`.")
        st.stop()
else:
    df_list = [pd.read_csv(file, sep=';') for file in uploaded_files]
    df_raw = pd.concat(df_list, ignore_index=True)
    with st.spinner("Nettoyage et traitement des données en cours..."):
        df = clean_data(df_raw)
    st.sidebar.success(f"{len(df)} lignes de données traitées avec succès !")

if df.empty:
    st.stop()

with st.sidebar:
    regions = sorted(df['Region'].unique())
    selected_regions = st.multiselect("Régions", regions, default=regions)
    types_assurance = sorted(df['Type_Assurance'].unique())
    selected_types = st.multiselect("Types d'Assurance", types_assurance, default=types_assurance)
    statuts_contrat = sorted(df['Statut_Contrat'].unique())
    selected_statuts = st.multiselect("Statut du Contrat", statuts_contrat, default=statuts_contrat)
    min_date = df['Date_Souscription'].min().date()
    max_date = df['Date_Souscription'].max().date()
    start_date = st.date_input("Date de début", min_date, min_value=min_date, max_value=max_date)
    end_date = st.date_input("Date de fin", max_date, min_value=min_date, max_value=max_date)

df_filtered = df[
    (df['Region'].isin(selected_regions)) &
    (df['Type_Assurance'].isin(selected_types)) &
    (df['Statut_Contrat'].isin(selected_statuts)) &
    (df['Date_Souscription'].dt.date >= start_date) &
    (df['Date_Souscription'].dt.date <= end_date)
]

if df_filtered.empty:
    st.error("Aucune donnée ne correspond aux filtres sélectionnés. Veuillez élargir votre sélection.")
    st.stop()


# --- CORPS PRINCIPAL DE L'APPLICATION ---
st.header("Analyse Exploratoire Interactive")
total_primes = df_filtered['Montant_Prime_FCFA'].sum()
nombre_contrats = len(df_filtered)
montant_moyen_prime = df_filtered['Montant_Prime_FCFA'].mean()
total_sinistres = df_filtered['Montant_Sinistre_FCFA'].sum()
col1, col2, col3, col4 = st.columns(4)
col1.metric("Primes Collectées (FCFA)", f"{total_primes:,.0f}")
col2.metric("Nombre de Contrats", f"{nombre_contrats:,}")
col3.metric("Prime Moyenne (FCFA)", f"{montant_moyen_prime:,.0f}")
col4.metric("Coût des Sinistres (FCFA)", f"{total_sinistres:,.0f}")
st.markdown("---")
col_graph1, col_graph2 = st.columns(2)
with col_graph1:
    st.subheader("Répartition des contrats par Région")
    fig_region = px.pie(df_filtered, names='Region', hole=0.3, color_discrete_sequence=app_color_palette)
    st.plotly_chart(fig_region, use_container_width=True)
with col_graph2:
    st.subheader("Répartition par Type d'Assurance")
    df_type_counts = df_filtered['Type_Assurance'].value_counts().reset_index()
    df_type_counts.columns = ['Type_Assurance', 'Nombre_de_Contrats']
    fig_type = px.bar(df_type_counts, x='Type_Assurance', y='Nombre_de_Contrats',
                      color='Type_Assurance', color_discrete_sequence=app_color_palette,
                      labels={'Type_Assurance': "Type d'Assurance", 'Nombre_de_Contrats': 'Nombre de Contrats'})
    st.plotly_chart(fig_type, use_container_width=True)
st.subheader("Évolution des Primes Collectées dans le Temps")
df_temporel = df_filtered.set_index('Date_Souscription').resample('M')['Montant_Prime_FCFA'].sum().reset_index()
fig_temporel = px.line(df_temporel, x='Date_Souscription', y='Montant_Prime_FCFA',
                       labels={'Date_Souscription': 'Mois', 'Montant_Prime_FCFA': 'Total des Primes (FCFA)'})
fig_temporel.update_traces(line_color='#4F8BF9')
st.plotly_chart(fig_temporel, use_container_width=True)
st.subheader("Analyse des Sinistres")
sinistres_df = df_filtered[df_filtered['Sinistre_Declare'] == True]
if not sinistres_df.empty:
    col_sinistre1, col_sinistre2 = st.columns(2)
    with col_sinistre1:
        fig_statut_sinistre = px.pie(sinistres_df, names='Statut_Sinistre', title="Statut des Sinistres Déclarés",
                                     color_discrete_sequence=app_color_palette)
        st.plotly_chart(fig_statut_sinistre, use_container_width=True)
    with col_sinistre2:
        fig_cout_sinistre = px.bar(sinistres_df.groupby('Region')['Montant_Sinistre_FCFA'].sum().reset_index(),
                                   x='Region', y='Montant_Sinistre_FCFA', title="Coût Total des Sinistres par Région",
                                   color='Region', color_discrete_sequence=app_color_palette)
        st.plotly_chart(fig_cout_sinistre, use_container_width=True)
else:
    st.info("Aucun sinistre déclaré pour la sélection actuelle.")


# --- Section d'Export ---
st.markdown("---")
st.header("Export des Résultats")
st.markdown(get_table_download_link(df_filtered, "donnees_filtrees.csv", "📥 Télécharger les données filtrées en CSV"), unsafe_allow_html=True)
st.subheader("Générer un Rapport Synthétique")
format_choisi = st.selectbox(
    "Choisissez le format du rapport :",
    ('PDF (non éditable)', 'Word (éditable)')
)
if st.button(f"📄 Générer le Rapport en {format_choisi.split(' ')[0]}"):
    if format_choisi == 'PDF (non éditable)':
        with st.spinner("Création du rapport PDF en cours..."):
            pdf_report = create_pdf_report(df_filtered, start_date, end_date)
            b64_pdf = base64.b64encode(pdf_report.output(dest='S').encode('latin-1')).decode()
            href_pdf = f'<a href="data:application/octet-stream;base64,{b64_pdf}" download="rapport_analyse.pdf">📥 Télécharger le rapport PDF</a>'
            st.success("Rapport PDF généré avec succès !")
            st.markdown(href_pdf, unsafe_allow_html=True)
    elif format_choisi == 'Word (éditable)':
        with st.spinner("Création du document Word en cours..."):
            word_report_io = create_word_report(df_filtered, start_date, end_date)
            b64_word = base64.b64encode(word_report_io.read()).decode()
            href_word = f'<a href="data:application/vnd.openxmlformats-officedocument.wordprocessingml.document;base64,{b64_word}" download="rapport_analyse.docx">📥 Télécharger le document Word</a>'
            st.success("Document Word généré avec succès !")
            st.markdown(href_word, unsafe_allow_html=True)


# --- PIED DE PAGE (FOOTER) ---
st.markdown("""
    <style>
        .footer {
            position: fixed;
            bottom: 0;
            width: 100%;
            background-color: #f8f9fa;
            padding: 10px;
            text-align: center;
            font-size: 14px;
            color: #333;
            border-top: 1px solid #ddd;
        }
        .footer a {
            color: #007bff;
            text-decoration: none;
        }
        .footer a:hover {
            text-decoration: underline;
        }
    </style>
    <div class="footer">
        <p>Développé par <strong>Abdou-Latifou KEDJERI</strong> dans le cadre de son stage chez <strong>DigiJob</strong></p>
        <p>📞🇹🇬 +228 72 12 17 71 | ✉️ <a href="mailto:akedjeri@wearedigijob.com">akedjeri@wearedigijob.com</a></p>
        <p>🌐 <a href="https://github.com/Abdou-Latifou" target="_blank">Mon GitHub</a></p>
    </div>
    """, unsafe_allow_html=True)
