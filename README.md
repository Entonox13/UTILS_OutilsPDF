# 📚 UTILS_OutilsPDF

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Application Python avec interface graphique pour concaténer des fichiers PDF, convertir des images et (optionnellement) des documents Office en PDF, puis produire un PDF unique.

## ✨ Fonctionnalités

### 📄 Entrées supportées
- PDF
- Images: PNG, JPG/JPEG, TIFF, BMP, GIF (converties en PDF via Pillow)
- Documents Office (si moteur installé): DOC/DOCX, XLS/XLSX, PPT/PPTX, ODT/ODS/ODP

### 🧠 Conversion Office (optionnelle)
- LibreOffice/OpenOffice en mode headless (`soffice --headless`) — recommandé
- Microsoft Office (Windows) via COM (pywin32)
- Si aucun moteur n’est présent, les fichiers Office sont ignorés avec un message clair

### 🖥️ Interface graphique (Tkinter, FR)
- Sélection du dossier source
- Liste des fichiers détectés avec possibilités:
  - Réordonner (Monter/Descendre)
  - Supprimer un élément
  - Ajouter des fichiers
  - Double‑cliquer pour éditer le libellé écrit sur la première page
- Options:
  - Inclure les sous-dossiers
  - Supprimer les pages blanches (heuristique rapide)
  - Ajouter un libellé en première page (Helvetica 16, texte rouge)
- Barre de progression et zone de logs

## 📦 Téléchargement (Releases)
- Dernière version Windows (.exe): `https://github.com/Entonox13/UTILS_OutilsPDF/releases/latest/download/OutilsPDF.exe`
- Page des Releases: `https://github.com/Entonox13/UTILS_OutilsPDF/releases/latest`

Publication: pousser un tag `v*` (ex: `v1.0.0`) déclenche la création d’une Release et l’upload automatique de `OutilsPDF.exe`.

## 🚀 Installation

### Prérequis
- Conda/Mamba recommandé (canal conda-forge)
- Windows pour la génération de l’exécutable CI (l’app tourne aussi sous Linux/Mac en Python)

### Environnement
```bash
conda env create -f environment.yml
conda activate collagepdf
```
Mise à jour si les dépendances changent (ex: `reportlab`):
```bash
conda env update -f environment.yml --prune
```

## ▶️ Lancement
```bash
python src/app.py
# ou
python -m src
```

## 🧭 Utilisation
1. Ouvrir l’application
2. Choisir le dossier source contenant vos fichiers PDF/images/Office
3. (Optionnel) Cocher « Inclure les sous-dossiers »
4. Gérer la liste: Monter/Descendre, Supprimer, Ajouter…
5. Double‑cliquer un élément pour éditer le libellé (écrit en première page)
6. (Optionnel) Activer « Supprimer les pages blanches » et/ou « Ajouter un libellé… »
7. Saisir le nom du fichier de sortie (ex: `collage.pdf`)
8. Cliquer sur « Démarrer »

Notes:
- Libellé: texte en rouge, Helvetica 16, placé en haut‑gauche avec marge ~25 pt pour ne pas déborder.
- Heuristique pages blanches: page sans texte et sans XObject/Image (rapide, non parfaite).

## 🏗️ Construction de l’exécutable Windows (.exe)
- CI GitHub Actions (Windows) pour builder un binaire portable mono‑fichier (PyInstaller)
- Workflow: `.github/workflows/build.yml`
- Artefact: `dist/OutilsPDF.exe`

Build local (Windows):
```bash
pyinstaller -F --noconsole -n OutilsPDF src/app.py
```

## 🧱 Architecture
```
src/
  app.py
  __main__.py
  services/
    conversion.py        # Images -> PDF
    office_conversion.py # Office -> PDF (engins externes)
    overlay.py           # Libellé en surimpression
    merge.py             # Pipeline de fusion
  ui/
    main_window.py       # Interface utilisateur
  utils/
    files.py             # Découverte/filtrage fichiers
```

## 🧪 Tests rapides
```bash
pytest -q
```

## 🤝 Contribution
1. Fork du projet
2. Créez une branche feature (`git checkout -b feature/nouvelle-fonctionnalite`)
3. Committez vos changements (`git commit -am 'Ajout nouvelle fonctionnalité'`)
4. Push vers la branche (`git push origin feature/nouvelle-fonctionnalite`)
5. Ouvrez une Pull Request

### Standards de développement
- Code clair et documenté (docstrings utiles)
- Tests unitaires pour les nouvelles fonctionnalités
- Respect de la structure existante

## 💝 Soutenir le projet

<p align="center">
  <a href="https://www.paypal.com/donate/?hosted_button_id=NVZ2K47TMT636">
    <img src="https://img.shields.io/badge/PayPal-Faire%20un%20don-0070ba.svg?style=for-the-badge&logo=paypal&logoColor=white" alt="Faire un don via PayPal" height="50">
  </a>
</p>

## 📄 Licence
MIT (voir `LICENSE`)
