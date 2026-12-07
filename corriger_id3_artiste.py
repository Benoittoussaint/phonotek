"""Remplace le nom d'artiste (TPE1 et TPE2, tags ID3) de tous les morceaux WAV d'un dossier de l'Eversolo.

Même sécurité que les autres outils : copie locale, vérification que la musique est identique octet pour
octet, puis remplacement sur l'Eversolo via un nom temporaire.

Usage : python3 corriger_id3_artiste.py <dossier sur l'Eversolo> "<nouvel artiste>"
"""
import os
import shutil
import sys
import tempfile

from mutagen.id3 import TPE1, TPE2
from mutagen.wave import WAVE

import corriger_artiste as ca


def main(folder, artist):
    tmpdir = tempfile.mkdtemp(prefix="phonotek-")
    for name in sorted(os.listdir(folder)):
        if not name.lower().endswith(".wav") or name.startswith("."):
            continue
        src = os.path.join(folder, name)
        tags = WAVE(src).tags
        old = str(tags.get("TPE1")) if tags and tags.get("TPE1") else ""
        if old == artist and tags and str(tags.get("TPE2") or "") in ("", artist):
            continue
        work = os.path.join(tmpdir, name)
        shutil.copyfile(src, work)
        audio = WAVE(work)
        if audio.tags is None:
            audio.add_tags()
        audio.tags.setall("TPE1", [TPE1(encoding=3, text=artist)])
        if audio.tags.get("TPE2"):
            audio.tags.setall("TPE2", [TPE2(encoding=3, text=artist)])
        audio.save()
        if ca.data_digest(src, ca.read_chunks(src)) != ca.data_digest(work, ca.read_chunks(work)):
            sys.exit("ARRÊT : la musique de %s ne serait pas identique. Rien n'a été remplacé." % name)
        tmp_target = os.path.join(folder, ".phonotek-" + name)
        shutil.copyfile(work, tmp_target)
        if not ca.same_content(tmp_target, work):
            os.remove(tmp_target)
            sys.exit("ARRÊT : copie incomplète de %s." % name)
        os.replace(tmp_target, src)
        os.remove(work)
        print("  %s : %s -> %s" % (name, old, artist))
    os.rmdir(tmpdir)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
