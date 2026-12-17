"""Reads the Statista downloads in research/statista/ and writes the few series the deck charts use
to research/market_data.json (public statistics only). Run: python3 research/market_data.py"""
import json, pathlib, openpyxl, warnings
warnings.filterwarnings("ignore")
D = pathlib.Path(__file__).resolve().parent/"statista"
def data_rows(prefix):
    f = next(D.glob(prefix+"*.xlsx")); ws = openpyxl.load_workbook(f, data_only=True)["Data"]
    return [[c for c in r if c is not None] for r in ws.iter_rows(values_only=True) if any(c is not None for c in r)][2:]
out = {}
out["penetration_life"] = [(r[0], r[1]) for r in data_rows("penetration_of_life")]          # FY, life % of GDP
out["funnel"] = [(r[0], r[1]) for r in data_rows("awareness_and_ownership")]
out["reasons"] = [(r[0], r[1]) for r in data_rows("reasons_for_considering")]
out["nbp_fy25"] = [(r[0], r[1]) for r in data_rows("leading_life_insurers")]
out["share_lic_private"] = [(r[0], r[1], r[2]) for r in data_rows("market_share_of_life")[1:]]
out["channels"] = [(r[0], *r[1:6]) for r in data_rows("share_of_distribution")[1:]]
out["nps"] = [(r[0], r[1]) for r in data_rows("net_promoter_score")]
out["internet"] = [(r[0], r[1], r[2]) for r in data_rows("number_of_internet")[1:]]
(pathlib.Path(__file__).parent/"market_data.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
for k, v in out.items(): print(k, v[:3], "...", v[-1])
