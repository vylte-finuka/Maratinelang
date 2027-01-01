#!/usr/bin/env python3
"""Refait le paquet Chocolatey de Maratine avec le simulateur corrigé (Slura 01012719).

    python corriger_paquet.py maratine.0.1.0-beta.nupkg corrige/maratine.0.1.0-beta.nupkg

Placer corriger_simulateur.py dans le même dossier. L'original n'est pas modifié.
"""
import hashlib, pathlib, subprocess, sys, tempfile, zipfile
SIM = "tools/simulator/ygf1-sim.exe"
src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
if src.resolve() == dst.resolve(): sys.exit("Choisissez un autre fichier de sortie.")
outil = pathlib.Path(__file__).with_name("corriger_simulateur.py")
dst.parent.mkdir(parents=True, exist_ok=True)
def copier(a, b):
    while (m := a.read(1 << 22)): b.write(m)
with tempfile.TemporaryDirectory(dir=dst.parent) as t, zipfile.ZipFile(src) as zi:
    brut, corr = pathlib.Path(t, "sim.exe"), pathlib.Path(t, "corrige.exe")
    with zi.open(SIM) as a, open(brut, "wb") as b: copier(a, b)
    subprocess.run([sys.executable, str(outil), str(brut), str(corr)], check=True)
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as zo:
        for i in zi.infolist():
            n = zipfile.ZipInfo(i.filename, i.date_time); n.compress_type = i.compress_type; n.external_attr = i.external_attr
            n.file_size = i.file_size
            with (open(corr, "rb") if i.filename == SIM else zi.open(i)) as a, zo.open(n, "w") as b: copier(a, b)
h = hashlib.sha256()
with open(dst, "rb") as f:
    while (m := f.read(1 << 22)): h.update(m)
print(f"{dst} : {dst.stat().st_size} octets\nSHA-256 : {h.hexdigest()}")
