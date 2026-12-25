# Gestion locative – Quittances et charges

Ce projet Python permet de générer automatiquement :

- des quittances de loyer mensuelles
- des récapitulatifs annuels de charges locatives

à partir d’un fichier Excel, avec génération de fichiers PDF et envoi automatique par courriel.

---

## Fonctionnalités

- Interface graphique (Tkinter)
- Lecture des données depuis Excel
- Génération de PDF via templates HTML (Jinja2 + wkhtmltopdf)
- Gestion des changements d’avances en cours d’année
- Envoi automatique des documents par email
- Envoi conditionnel uniquement si une adresse courriel est fournie
- Comptage des PDF générés et des courriels envoyés

---

## Arborescence du projet

Location/
├── assets/ # Images (signature)
├── core/ # Code Python principal
├── data/ # Fichier Excel source
├── templates/ # Templates HTML (Jinja2)
├── output/ # PDF générés
└── README.md

---

## Prérequis

- Python ≥ 3.9
- wkhtmltopdf installé et accessible dans le PATH
- Librairies Python :
  - pandas
  - jinja2
  - pdfkit
  - openpyxl

## Installation des dépendances :

```bash
pip install pandas jinja2 pdfkit openpyxl
```

---

## Lancement de l’application

Depuis la racine du projet :

```bash
pip python core/menu.py
```

## Fichier Excel attendu

Le fichier data/locations.xlsx doit contenir une feuille "Récapitulatif" avec les colonnes utilisées dans le projet (identité, montants, avances, courriel, etc.).

Les valeurs suivantes sont interprétées comme vides :
NA
N/A
-

## Auteur

Benoît Foltz
Projet personnel de gestion locative automatisée