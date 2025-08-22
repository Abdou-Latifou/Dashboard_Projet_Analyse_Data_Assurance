# generate_data.py
import pandas as pd
import numpy as np
import os

print("Début de la génération de données massives...")

# Créer le dossier de sortie s'il n'existe pas
output_dir = "donnees_brutes_agences"
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# Paramètres
regions = ["Maritime", "Plateaux", "Centrale", "Kara", "Savanes"]
types_assurance = ["Auto", "Habitation", "Santé", "Voyage", "Responsabilité Civile"]
statuts_contrat = ["Actif", "Expiré", "Résilié"]
statuts_sinistre = ["En cours", "Clôturé", "Rejeté", np.nan] # np.nan pour les contrats sans sinistre

# Générer un fichier par région et par année pour simuler des uploads multiples
for year in range(2020, 2026):
    for region in regions:
        # Simuler un nombre de contrats par an et par région
        n_contrats = np.random.randint(500, 1500)
        
        # Définir la plage de dates pour l'année en cours
        start_date = f"{year}-01-01"
        # Pour 2025, on s'arrête à la date actuelle (simulée)
        end_date = f"{year}-12-31" if year < 2025 else "2025-08-22"
        
        dates_souscription = pd.to_datetime(pd.to_datetime(start_date) + (pd.to_datetime(end_date) - pd.to_datetime(start_date)) * np.random.rand(n_contrats))
        
        data = {
            "ID_Contrat": [f"NCA-{year}-{region[:3].upper()}-{i:04d}" for i in range(n_contrats)],
            "Date_Souscription": dates_souscription,
            "Region": region,
            "Type_Assurance": np.random.choice(types_assurance, n_contrats, p=[0.4, 0.25, 0.2, 0.1, 0.05]),
            "Statut_Contrat": np.random.choice(statuts_contrat, n_contrats, p=[0.7, 0.2, 0.1]),
            "Montant_Prime_FCFA": np.random.randint(25000, 750000, n_contrats),
            "Sinistre_Declare": np.random.choice([True, False], n_contrats, p=[0.15, 0.85]) # 15% de sinistres
        }
        df = pd.DataFrame(data)
        
        # Ajouter les détails du sinistre pour les contrats concernés
        mask_sinistre = df["Sinistre_Declare"] == True
        n_sinistres = mask_sinistre.sum()
        
        df["Statut_Sinistre"] = np.nan
        df.loc[mask_sinistre, "Statut_Sinistre"] = np.random.choice(statuts_sinistre[:-1], n_sinistres, p=[0.3, 0.6, 0.1])
        
        df["Montant_Sinistre_FCFA"] = np.nan
        df.loc[mask_sinistre, "Montant_Sinistre_FCFA"] = np.random.randint(100000, 2000000, n_sinistres)
        
        # Introduire quelques erreurs à nettoyer
        if year == 2022 and region == "Kara":
            df.loc[df.sample(frac=0.1).index, "Montant_Prime_FCFA"] = "Non Renseigné"
        
        # Sauvegarder le fichier
        file_path = os.path.join(output_dir, f"Rapport_{region}_{year}.csv")
        df.to_csv(file_path, index=False, sep=';')

print(f"Génération terminée. Fichiers disponibles dans le dossier '{output_dir}'.")
