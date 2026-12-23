"""Crea en descargas/ un ZIP por skill, listo para subir a Claude. Ejecutar tras cada cambio."""
import os, zipfile
AQUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(AQUI, "descargas"), exist_ok=True)
for n in sorted(os.listdir(os.path.join(AQUI, "skills"))):
    raiz = os.path.join(AQUI, "skills", n)
    with zipfile.ZipFile(os.path.join(AQUI, "descargas", n + ".zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for d, sub, fs in os.walk(raiz):
            sub[:] = [s for s in sub if s != "__pycache__"]
            for f in sorted(fs):
                p = os.path.join(d, f)
                z.write(p, os.path.relpath(p, os.path.dirname(raiz)))
    print(n)
