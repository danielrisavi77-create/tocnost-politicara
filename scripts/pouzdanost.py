"""Slaganje dvaju kodera: ponderirani Cohenov kappa za ocjenu, obični za akter, temu i kontekst."""
import sys

import pandas as pd
from sklearn.metrics import cohen_kappa_score

prvi = pd.read_csv("data/kodirano/faktograf_kodirano_v1.csv")
drugi = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "data/pouzdanost/uzorak_drugi_koder_DANIEL.csv")
m = drugi.merge(prvi, on="tvrdnja_id", suffixes=("_2", "_1"))
print(f"Parova: {len(m)}")
oc = m.dropna(subset=["ocjena_1", "ocjena_2"])
oc = oc[(oc.ocjena_1 > 0) & (oc.ocjena_2 > 0)]
print(f"Ocjena (kvadratni ponderi): kappa = {cohen_kappa_score(oc.ocjena_1, oc.ocjena_2, weights='quadratic'):.2f} (n={len(oc)})")
for v in ["akter", "tema", "kontekst"]:
    p = m.dropna(subset=[f"{v}_1", f"{v}_2"])
    print(f"{v}: kappa = {cohen_kappa_score(p[f'{v}_1'], p[f'{v}_2']):.2f} (n={len(p)})")
