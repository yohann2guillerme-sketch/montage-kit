"""Vérifie que tout ce dont le logiciel de montage a besoin est là. Lancé à la fin de l'installation."""
import importlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

manque = []
for mod, nom in [("PIL", "Pillow"), ("numpy", "numpy"), ("scipy", "scipy"), ("cv2", "opencv"), ("librosa", "librosa"),
                 ("soundfile", "soundfile"), ("faster_whisper", "faster-whisper"), ("rembg", "rembg")]:
    try:
        importlib.import_module(mod)
        print(f"  ok  {nom}")
    except Exception as e:  # noqa: BLE001
        print(f"  MANQUE  {nom} ({e.__class__.__name__})")
        manque.append(nom)
for prog in ["ffmpeg", "ffprobe", "node", "npm"]:
    chemin = shutil.which(prog)
    print(f"  {'ok' if chemin else 'MANQUE'}  {prog}")
    if not chemin:
        manque.append(prog)
if not manque:
    try:
        sortie = subprocess.run([sys.executable, "montage/montage.py", "sons"], capture_output=True, text=True, timeout=120)
        print("  ok  logiciel de montage" if sortie.returncode == 0 else "  MANQUE  logiciel de montage : " + sortie.stderr[-300:])
        if sortie.returncode != 0:
            manque.append("logiciel")
    except Exception as e:  # noqa: BLE001
        print("  MANQUE  logiciel de montage :", e)
        manque.append("logiciel")
if not manque:
    # vrai petit essai, comme un montage : projet de démonstration (aucune image de client), fiche vérifiée (tempo de la
    # musique compris), puis une planche rendue par le moteur vidéo. La première fois, le moteur télécharge son navigateur.
    import tempfile
    essai = Path(tempfile.mkdtemp(prefix="atelier-essai-")) / "demo"
    etapes = [("projet d'essai", [sys.executable, "montage/exemples/demo/fabrique.py", str(essai)], 300),
              ("fiche et musique", [sys.executable, "montage/montage.py", "verifier", str(essai)], 600),
              ("moteur vidéo (planche)", [sys.executable, "montage/montage.py", "planche", str(essai)], 1500)]
    print("  essai d'un petit montage (2 à 10 minutes la première fois)…")
    for nom, cmd, limite in etapes:
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=limite, encoding="utf-8", errors="replace",
                               env={**os.environ, "PYTHONUTF8": "1"})
            bon = r.returncode == 0 and (nom != "fiche et musique" or "[erreur]" not in r.stdout)
        except Exception as e:  # noqa: BLE001
            r, bon = None, False
            print(f"  MANQUE  essai : {nom} ({e.__class__.__name__})")
        if bon:
            print(f"  ok  essai : {nom}")
        else:
            if r is not None:
                print(f"  MANQUE  essai : {nom}\n" + ((r.stdout or "") + (r.stderr or ""))[-600:])
            manque.append("essai " + nom)
            break
    shutil.rmtree(essai.parent, ignore_errors=True)
if manque:
    print("\nIl manque : " + ", ".join(manque) + ". Relance l'installation, ou demande à Claude de finir l'installation (README.md).")
    sys.exit(1)
print("\nTout est prêt.")
