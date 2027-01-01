#!/usr/bin/env python3
"""Corrige une copie de ygf1-sim.exe, build Slura 01012719.

1. Démarrage : la limite du noyau passe de 4 Mio à 4,875 Mio et la table système
   UEFI est déplacée de 0x80400000 à 0x804E0000 (firmware ygf1-fw embarqué).
2. Montre : la posture Montre affiche l'écran de Slura, plus la photo du simulateur.

    python corriger_simulateur.py ygf1-sim.exe ygf1-sim-corrige.exe

L'original n'est pas modifié. Solution d'attente : corrigez aussi les sources.
"""
import hashlib, shutil, sys
SHA = "8ada4149373c760696ade8262f74d65657187dcaa2544b617f611b4da00ef3ac"
PATCH = [  # décalage dans le fichier, avant, après, rôle
    (0x5552D590, "0808b052", "c809b052", "table UEFI, 1/3"),
    (0x5552D5AC, "1608b072", "d609b072", "table UEFI, 2/3"),
    (0x55535788, "0108b052", "c109b052", "table UEFI, 3/3"),
    (0x55535058, "5f015071", "5f815371", "limite du noyau"),
    (0x000764FD, "745b", "eb5b", "posture Montre : image de Slura"),
]
src, dst = sys.argv[1], sys.argv[2]
h = hashlib.sha256()
with open(src, "rb") as f:
    for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
if h.hexdigest() != SHA: sys.exit("Ce n'est pas le simulateur du build 01012719 : rien n'a été écrit.")
shutil.copyfile(src, dst)
with open(dst, "r+b") as f:
    for off, a, b, role in PATCH:
        f.seek(off); assert f.read(len(a) // 2).hex() == a, role
        f.seek(off); f.write(bytes.fromhex(b)); print("ok :", role)
