<!-- b7032df3-c3e3-4a09-87a9-375b3b5a67dd 00d127e0-6c4b-4287-b408-ca858e7f4967 -->
# Public Release Prep: Rename, Cleanup, and Links

## Scope
- Rename project branding to UTILS_OutilsPDF; executable name: OutilsPDF.exe
- Remove/replace any occurrences of “RIHB” (code, docs, paths) with public-safe naming
- Update CI to build `OutilsPDF.exe` and upload artifact accordingly
- Update README: repo name, release links, badges, and usage; keep PayPal and Contribution

## Files to Update
- `README.md`
  - Title → UTILS_OutilsPDF; references from CollagePDF → UTILS_OutilsPDF where appropriate
  - Releases links → `https://github.com/Entonox13/UTILS_OutilsPDF/releases/latest[...]`
  - Download filename → `OutilsPDF.exe`
  - Any leftover “RIHB” → remove/replace
- `.github/workflows/build.yml`
  - PyInstaller: `-n OutilsPDF`
  - Upload artifact: name `OutilsPDF-windows-exe`; path `dist/OutilsPDF.exe`
- `src/ui/main_window.py`
  - Window title → "Outils PDF"
- `src/app.py`
  - No functional change; ensure logs/labels don’t reference old name
- Project-wide string scrub
  - Replace any `RIHB` occurrences (code, comments, filenames) with neutral or new name

## Additional Notes
- The repository path for Releases: Entonox13/UTILS_OutilsPDF
- We are not changing package import structure (`src/` stays). Binary name changes only.

## Validation
- Local run still works
- CI artifact is `dist/OutilsPDF.exe` and downloadable via Releases

## Todos
- update-readme-branding: Update README name, links, and executable name
- update-ci-exe-name: Set PyInstaller `-n OutilsPDF` and artifact names
- update-window-title: Change Tkinter title to "Outils PDF"
- scrub-rihb: Search/replace any lingering "RIHB" in code/docs
- smoke-ci-check: Ensure workflow path matches new binary name

### To-dos

- [ ] Parameterize overlay margins; default near-zero top-left
- [ ] Support per-file label mapping in merge and use minimal margins
- [ ] Translate UI to French; add Supprimer/Ajouter buttons; label double-click
- [ ] Update README with FR UI, add/remove, label editing and placement