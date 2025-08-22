# Dashboard de Pilotage Stratégique pour Compagnie d'Assurance

## 📖 À propos du projet

Ce projet, développé dans le cadre d'un stage de fin d'études, est une application web interactive conçue pour moderniser le pilotage des activités d'une compagnie d'assurance. L'application transforme des rapports bruts (fichiers CSV) issus de différentes agences régionales en un tableau de bord dynamique et décisionnel.

Elle a été développée avec **Python** en utilisant les bibliothèques **Streamlit** pour l'interface web, **Pandas** pour la manipulation des données et **Plotly** pour les visualisations interactives.

![Aperçu de l'application en thème clair](https://imgur.com/a/MLrwRE7.png )
*(Vous pouvez ajouter une capture d'écran de votre application ici pour un rendu plus visuel)*

## ✨ Fonctionnalités principales

*   **Chargement de Données Dynamique :** Permet aux utilisateurs d'uploader un ou plusieurs fichiers de données brutes directement via l'interface.
*   **Nettoyage et Traitement Automatisé :** Un pipeline de nettoyage robuste s'exécute en arrière-plan pour gérer les données manquantes, corriger les types et standardiser les informations.
*   **Tableau de Bord Interactif :** Visualisation des indicateurs de performance clés (KPIs) tels que les primes collectées, le nombre de contrats et le coût des sinistres.
*   **Filtrage Avancé :** Les utilisateurs peuvent explorer les données en filtrant par région, type d'assurance, statut de contrat et période.
*   **Personnalisation de l'Interface :** Choix entre un thème **Clair** et **Sombre** pour l'ensemble de l'application, offrant un confort visuel optimal.
*   **Export Multi-format :** Génération de rapports synthétiques en un clic, avec le choix entre un format **PDF** (non éditable) et **Word (.docx)** (éditable), idéal pour les réunions et le partage d'informations.

## 🚀 Comment lancer l'application

1.  **Cloner le dépôt :**
    ```bash
    git clone https://github.com/VOTRE_NOM_UTILISATEUR/VOTRE_NOM_DE_PROJET.git
    cd VOTRE_NOM_DE_PROJET
    ```

2.  **Installer les dépendances :**
    Il est recommandé de créer un environnement virtuel (`python -m venv venv` ).
    ```bash
    pip install -r requirements.txt
    ```

3.  **Générer les données de démonstration (Optionnel) :**
    Pour tester l'application sans avoir de fichiers à uploader, vous pouvez générer un jeu de données fictif.
    ```bash
    python generate_data.py
    ```
    Cette commande créera un dossier `donnees_brutes_agences` avec des fichiers CSV.

4.  **Lancer l'application Streamlit :**
    ```bash
    streamlit run app.py
    ```
    L'application s'ouvrira automatiquement dans votre navigateur web.

## 🛠️ Outils et Bibliothèques

*   **Langage :** Python 3.9+
*   **Interface Web :** Streamlit
*   **Manipulation de données :** Pandas, NumPy
*   **Visualisation :** Plotly Express
*   **Export PDF :** FPDF
*   **Export Word :** python-docx
*   **Export d'images (pour les rapports) :** Kaleido
