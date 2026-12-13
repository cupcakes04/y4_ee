"""Build 20617556_CW2.zip from submission/ once analysis.pdf (your scan) is in there.
Run:  python make_zip.py
"""
import os, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SUB = os.path.join(HERE, "submission")
OUT = os.path.join(HERE, "20617556_CW2.zip")

files = [
    "cw2_main.m", "cw2_figures.m", "cw2_explore.m",          # supplied (unchanged) + your C = 4 change
    "cw_params.m", "load_faces.m", "face_labels.m", "prepare_photos.m",  # supplied helpers
    "results_cw2.mat", "explore_cw2.mat", "table4_cw2.csv",
    "results.pdf", "analysis.pdf",
]
missing = [f for f in files if not os.path.isfile(os.path.join(SUB, f))]
if missing:
    sys.exit("Missing in submission/: " + ", ".join(missing))

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(os.path.join(SUB, f), f)
    for f in sorted(os.listdir(os.path.join(SUB, "faces"))):
        z.write(os.path.join(SUB, "faces", f), "faces/" + f)
print("Wrote", OUT)
