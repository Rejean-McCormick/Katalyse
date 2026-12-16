KATALYSE — Launcher local et logo
=================================
Extraire le contenu de ce ZIP à la racine du dépôt Katalyse,
à côté de pyproject.toml et de compose.yaml, en conservant les chemins.

Windows : double-cliquer Katalyse.bat (Python 3.11+, 3.12 recommandé).
Linux/macOS : python3 launcher.py
Premier démarrage : accès réseau nécessaire si les dépendances doivent
être installées. La console affiche les deux tokens de démonstration.
Le navigateur ouvre http://127.0.0.1:8000. Ctrl+C arrête les services.

Options : --port 8001, --no-browser, --install
Exemple : Katalyse.bat --port 8001

La base SQLite katalyse-v02.db est conservée ; aucune suppression.
Ce launcher n'est pas une configuration de production.
Les scripts d'origine restent inchangés. Les requêtes de métadonnées
publiques sont désactivées dans ce launcher.

Logo : frontend/facet/logo-k.svg
Le snapshot référence déjà ce chemin dans frontend/index.html et
contient la classe CSS brand-symbol-logo. Le SVG fourni est copié sans
modification ; aucune palette ni interface API ne change.
