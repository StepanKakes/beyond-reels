# Četnosti stylu ze statistik po snímcích (statistika.py) pro víc videí najednou.
# Typ záběru: karta (tmavá plocha), černobílý B-roll (nízká sytost), A-roll. Střih podle skoku jasu.
# Titulek: bílý nebo limetkový řádek; výměna = změna šířky nebo polohy řádku. Výška řádku dává třídu velikosti.
# použití: cetnosti.py statistika/*.json > vystup.json
import json, sys, numpy as np

def typ(r):
    if r["plocha"] > 0.45: return "karta"
    if r["sat"] < 6: return "broll_cb"
    return "aroll"

vysledek = {}
for p in sys.argv[1:]:
    d = json.load(open(p)); S = d["snimky"]; fps = d["fps"]; H = d["H"]; W = d["W"]; n = len(S); dl = n / fps
    rez = np.array([r["rez"] for r in S]); prah = max(18.0, float(np.percentile(rez, 99.0)))
    strihy = [i for i in range(1, n) if rez[i] > prah and rez[i] > 2.5 * np.median(rez[max(0, i - 6):i + 6])]
    # sloučit střihy bližší než 3 snímky
    st2 = []
    for i in strihy:
        if not st2 or i - st2[-1] > 3: st2.append(i)
    typy = [typ(r) for r in S]
    # úseky typů (odfiltrované krátké výkyvy pod 6 snímků)
    useky = []
    for i, t in enumerate(typy):
        if useky and useky[-1][0] == t: useky[-1][2] = i
        else: useky.append([t, i, i])
    useky = [u for u in useky if u[2] - u[1] >= 5]
    slouc = []
    for u in useky:
        if slouc and slouc[-1][0] == u[0]: slouc[-1][2] = u[2]
        else: slouc.append(list(u))
    def pas(r, k):
        b = r.get(k)
        return b if b and 0.35 * H < b["y1"] < 0.85 * H and (b["x1"] - b["x0"]) > 0.03 * W else None
    tit = [pas(r, "w") or pas(r, "l") for r in S]
    s_tit = sum(1 for t in tit if t)
    s_lim = sum(1 for r in S if pas(r, "l"))
    vymeny = 0; prev = None; vysky = []; ypoz = []
    for r, t in zip(S, tit):
        if t:
            vysky.append(t["y1"] - t["y0"]); ypoz.append(t["y1"] / H)
            if prev is None or abs((t["x1"] - t["x0"]) - (prev["x1"] - prev["x0"])) > 0.02 * W or abs(t["x0"] - prev["x0"]) > 0.02 * W: vymeny += 1
        prev = t
    vysky = np.array(vysky) * 1920 / H if vysky else np.array([0])
    hist = {f"{a}-{a + 40}": int(((vysky >= a) & (vysky < a + 40)).sum()) for a in range(0, 240, 40)}
    sec = {t: round(sum((u[2] - u[1] + 1) for u in slouc if u[0] == t) / fps, 2) for t in ("aroll", "karta", "broll_cb")}
    vysledek[p.split("/")[-1][:-5]] = dict(
        delka_s=round(dl, 2), fps=fps, rozmer=f"{W}x{H}",
        strihu=len(st2), strihu_za_min=round(len(st2) / dl * 60, 1), casy_strihu=[round(i / fps, 2) for i in st2],
        prumerny_zaber_s=round(dl / (len(st2) + 1), 2),
        cas_typu_s=sec, podil_typu={k: round(v / dl, 3) for k, v in sec.items()},
        useky_typu=[[u[0], round(u[1] / fps, 2), round((u[2] + 1) / fps, 2)] for u in slouc if u[0] != "aroll"],
        podil_s_titulkem=round(s_tit / n, 3), podil_limetky_z_titulku=round(s_lim / max(1, s_tit), 3),
        vymen_titulku=vymeny, vymen_za_s=round(vymeny / dl, 2), snimku_na_titulek=round(s_tit / max(1, vymeny), 1),
        vyska_radku_px1920=dict(median=float(np.median(vysky)), p10=float(np.percentile(vysky, 10)), p90=float(np.percentile(vysky, 90)), histogram=hist),
        poloha_y_spodek=dict(median=round(float(np.median(ypoz)), 3) if ypoz else None, p10=round(float(np.percentile(ypoz, 10)), 3) if ypoz else None, p90=round(float(np.percentile(ypoz, 90)), 3) if ypoz else None),
    )
print(json.dumps(vysledek, indent=1, ensure_ascii=False))
