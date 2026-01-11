import csv
from openpyxl import Workbook
from openpyxl.worksheet.table import Table, TableStyleInfo

def classer_csv_en_excel(
    fichier_csv,
    fichier_excel="resultat_classe.xlsx",
    colonne_tri="src"
):
    # Lire le CSV
    with open(fichier_csv, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        donnees = list(reader)

    if not donnees:
        print("❌ CSV vide")
        return

    # Vérifier la colonne de tri
    if colonne_tri not in donnees[0]:
        raise ValueError(f"Colonne '{colonne_tri}' introuvable dans le CSV")

    # Trier les données
    donnees.sort(key=lambda x: x[colonne_tri])

    # Créer le classeur Excel
    wb = Workbook()
    ws = wb.active
    ws.title = "Données classées"

    en_tetes = list(donnees[0].keys())
    ws.append(en_tetes)

    # Ajouter les lignes
    for ligne in donnees:
        ws.append([ligne[h] for h in en_tetes])

    # Créer une table Excel (filtres automatiques)
    table = Table(
        displayName="TableCSV",
        ref=f"A1:{chr(64+len(en_tetes))}{len(donnees)+1}"
    )

    style = TableStyleInfo(
        name="TableStyleMedium9",
        showRowStripes=True,
        showColumnStripes=False
    )
    table.tableStyleInfo = style
    ws.add_table(table)

    # Ajuster la largeur des colonnes
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = 18

    wb.save(fichier_excel)
    print(f"✔ Fichier Excel généré : {fichier_excel}")


# ======================
# UTILISATION
# ======================
if __name__ == "__main__":
    classer_csv_en_excel(
        fichier_csv="extracted_headers.csv",
        fichier_excel="extracted_headers.xlsx",
        colonne_tri="src"   # colonne à classer
    )