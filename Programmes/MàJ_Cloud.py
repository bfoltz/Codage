from pathlib import Path
import shutil
import filecmp

# Dossier de travail
SOURCE = Path(r"D:\Codage")

# Dossier OneDrive
DESTINATION = Path(r"D:\OneDrive - UPEC\Codage")

# Sous-dossiers à mettre à jour
DOSSIERS = [
    "Infolettres",
    "Latex",
    "Stages",
]

def mettre_a_jour(source, destination):
    destination.mkdir(parents=True, exist_ok=True)
    for element in source.iterdir():
        cible = destination / element.name
        if element.is_dir():
            mettre_a_jour(element, cible)
        elif element.is_file():
            if (
                not cible.exists()
                or not filecmp.cmp(
                    element, cible, shallow=False
                )
            ):
                shutil.copy2(element, cible)
                print(f"Copié : {element.name}")

for nom in DOSSIERS:
    dossier_source = SOURCE / nom
    dossier_destination = DESTINATION / nom
    if dossier_source.exists():
        mettre_a_jour(
            dossier_source,
            dossier_destination
        )
        print(f"Dossier actualisé : {nom}")
    else:
        print(f"Dossier absent : {nom}")
print("Mise à jour terminée.")