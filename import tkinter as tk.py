import tkinter as tk
from tkinter import filedialog, messagebox
import re
import csv

# =========================
# Sélection du fichier
# =========================
def choisir_fichier():
    chemin_fichier = filedialog.askopenfilename(
        title="Sélectionner un fichier tcpdump",
        filetypes=[("Fichiers texte", "*.txt"), ("Tous les fichiers", "*.*")]
    )

    if chemin_fichier:
        label_chemin.config(text=f"Fichier sélectionné : {chemin_fichier}")
        extraire_donnees(chemin_fichier)
    else:
        label_chemin.config(text="Aucun fichier sélectionné")


# ================================
# Extraction des données tcpdump
# ================================

def extraire_donnees(chemin_fichier):
    try:
        # En-tête TCP uniquement (IPv4, ports nommés ou numériques)
        header_pattern = re.compile(
            r'(?P<time>\d+:\d+:\d+\.\d+)\s+IP\s+'
            r'(?P<src>[\w\.-]+)\.(?P<src_port>[\w\-]+)\s+>\s+'
            r'(?P<dst>[\w\.-]+)\.(?P<dst_port>[\w\-]+):\s+'
            r'(?P<rest>.+)'
        )

        field_patterns = {
            "flags": re.compile(r'Flags\s+\[(.*?)\]'),
            "seq": re.compile(r'seq\s+([\d:]+)'),
            "ack": re.compile(r'ack\s+(\d+)'),
            "win": re.compile(r'win\s+(\d+)'),
            "length": re.compile(r'length\s+(\d+)'),
            "options": re.compile(r'options\s+\[(.*?)\]')
        }

        extracted_data = []

        with open(chemin_fichier, 'r', encoding='utf-8') as file:
            for line in file:
                line = line.strip()

                # 🔴 Ignorer les dumps hexadécimaux
                if line.startswith("0x"):
                    continue

                m = header_pattern.match(line)
                if not m:
                    continue

                data = m.groupdict()
                rest = data.pop("rest")

                # Champs par défaut
                for field in field_patterns:
                    data[field] = ""

                # Extraction souple
                for field, pattern in field_patterns.items():
                    match = pattern.search(rest)
                    if match:
                        data[field] = match.group(1)

                extracted_data.append(data)

        # CSV
        if extracted_data:
            with open("extracted_headers.csv", "w", newline="", encoding="utf-8") as csvfile:
                fieldnames = [
                    "time", "src", "src_port",
                    "dst", "dst_port",
                    "flags", "seq", "ack",
                    "win", "length", "options"
                ]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(extracted_data)

        label_chemin.config(
            text=f"Fichier sélectionné : {chemin_fichier}\n"
                 f"{len(extracted_data)} en-têtes TCP extraits\n"
                 f"Sauvegarde : extracted_headers.csv"
        )

    except Exception as e:
        messagebox.showerror(
            "Erreur",
            f"Impossible d'extraire les données tcpdump :\n{str(e)}"
        )


# =========================
# Interface graphique
# =========================
fenetre = tk.Tk()
fenetre.title("Analyseur de fichier tcpdump")
fenetre.geometry("550x220")

tk.Button(
    fenetre,
    text="Choisir un fichier tcpdump",
    command=choisir_fichier,
    width=30
).pack(pady=20)

label_chemin = tk.Label(
    fenetre,
    text="Aucun fichier sélectionné",
    wraplength=500
)
label_chemin.pack(pady=10)

tk.Button(
    fenetre,
    text="Quitter",
    command=fenetre.quit,
    width=15
).pack(pady=20)

fenetre.mainloop()