#!/usr/bin/env python3
"""Offices (approved 2026-12-26): an item-valued property, P81 «carica» (office held; Wikidata P39), two office items
of the Nguyễn administration, «án sát» and «cai tổng», and the source item for them: Hạnh các Thánh Tử đạo Việt Nam
(Hội đồng Giám mục Việt Nam; Tôn Giáo, 2018; ISBN 978-604-61-5634-5), as hdgmvietnam.com reproduces its entries.
Then the three martyrs of Quần Cống whose Roman Martyrology names carry the titles «Án» and «Cai»:
Dominic Phạm Trọng Khảm (Q1288), án sát; Joseph Phạm Trọng Tả (Q1287), former cai tổng («Vì là cựu chánh tổng nên
được gọi là Cai Tả»); Luke Phạm Trọng Thìn (Q1289), cai tổng. Cai tổng is the 1859 title: it became chánh tổng in
November 1885 (Tạp chí Hán Nôm 1 (98), 2010, pp. 53-59). Each statement cites the book (P4) with the entry's title as
locator (P28). Items found by Italian label and description; dry run unless --apply."""
import json, sys, time, hashlib
import check_rules as C
from create_foundation import Api

PID = "P81"
L = ["it", "en", "la", "es", "fr", "de", "pt"]
PROP = {"labels": {"it": "carica", "en": "office held", "la": "munus gestum", "es": "cargo ocupado", "fr": "fonction occupée",
                   "de": "ausgeübtes Amt", "pt": "cargo ocupado"},
        "descriptions": {"it": "carica civile, militare o di governo che la persona ha ricoperto",
                         "en": "civil, military or governmental office the person held",
                         "la": "munus civile, militare vel regiminis quod persona gessit",
                         "es": "cargo civil, militar o de gobierno que la persona ocupó",
                         "fr": "fonction civile, militaire ou de gouvernement que la personne a occupée",
                         "de": "ziviles, militärisches oder Regierungsamt, das die Person innehatte",
                         "pt": "cargo civil, militar ou de governo que a pessoa ocupou"}}
ITEMS = {
  "an_sat": {"labels": {l: "án sát" for l in L + ["vi"]},
             "aliases": {"it": ["án sát sứ", "quan án"], "vi": ["án sát sứ", "quan án"], "en": ["provincial judicial commissioner"]},
             "descriptions": {
               "it": "carica provinciale del Vietnam sotto la dinastia Nguyễn: il commissario giudiziario (án sát sứ), capo dell'ufficio per la giustizia, le cause penali e l'ordine pubblico della provincia",
               "en": "provincial office of Vietnam under the Nguyễn dynasty: the judicial commissioner (án sát sứ), head of the province's office for justice, criminal cases and public order",
               "la": "munus provinciale Vietnamiae sub dynastia Nguyễn: commissarius iudicialis (án sát sứ), officio iustitiae, causarum criminalium et ordinis publici provinciae praepositus",
               "es": "cargo provincial de Vietnam bajo la dinastía Nguyễn: el comisario judicial (án sát sứ), jefe de la oficina de justicia, causas penales y orden público de la provincia",
               "fr": "fonction provinciale du Vietnam sous la dynastie Nguyễn : le commissaire judiciaire (án sát sứ), chef du bureau de la justice, des causes pénales et de l'ordre public de la province",
               "de": "Provinzamt Vietnams unter der Nguyễn-Dynastie: der Justizkommissar (án sát sứ), Leiter des Amtes für Justiz, Strafsachen und öffentliche Ordnung der Provinz",
               "pt": "cargo provincial do Vietname sob a dinastia Nguyễn: o comissário judicial (án sát sứ), chefe do gabinete da justiça, das causas penais e da ordem pública da província",
               "vi": "chức quan đứng đầu ty Án sát của tỉnh dưới triều Nguyễn, phụ trách hình án, luật pháp và an ninh trật tự"}},
  "cai_tong": {"labels": {l: "cai tổng" for l in L + ["vi"]},
               "aliases": {"it": ["chánh tổng"], "vi": ["chánh tổng"], "en": ["canton chief", "chánh tổng"]},
               "descriptions": {
                 "it": "carica civile del Vietnam sotto la dinastia Nguyễn: il capo di un tổng (cantone, tra il distretto e i villaggi); detto chánh tổng dal 1885",
                 "en": "civil office of Vietnam under the Nguyễn dynasty: the head of a tổng (canton, between the district and the villages); called chánh tổng from 1885",
                 "la": "munus civile Vietnamiae sub dynastia Nguyễn: praefectus tổng (pagi inter districtum et vicos); ab anno 1885 chánh tổng appellatus",
                 "es": "cargo civil de Vietnam bajo la dinastía Nguyễn: el jefe de un tổng (cantón, entre el distrito y las aldeas); llamado chánh tổng desde 1885",
                 "fr": "fonction civile du Vietnam sous la dynastie Nguyễn : le chef d'un tổng (canton, entre le district et les villages) ; appelé chánh tổng à partir de 1885",
                 "de": "ziviles Amt Vietnams unter der Nguyễn-Dynastie: das Haupt eines tổng (Kanton, zwischen Bezirk und Dörfern); ab 1885 chánh tổng genannt",
                 "pt": "cargo civil do Vietname sob a dinastia Nguyễn: o chefe de um tổng (cantão, entre o distrito e as aldeias); chamado chánh tổng a partir de 1885",
                 "vi": "chức đứng đầu một tổng (giữa huyện và xã) dưới triều Nguyễn; từ năm 1885 đổi gọi là chánh tổng"}},
  "book": {"labels": {l: "Hạnh các Thánh Tử đạo Việt Nam" for l in L + ["vi"]},
           "descriptions": {
             "it": "vite dei santi martiri del Vietnam, a cura della Conferenza Episcopale del Vietnam (Hội đồng Giám mục Việt Nam); Hà Nội, Tôn Giáo, 2018 (ISBN 978-604-61-5634-5); voci riprodotte su hdgmvietnam.com",
             "en": "lives of the holy martyrs of Vietnam, edited by the Catholic Bishops' Conference of Vietnam (Hội đồng Giám mục Việt Nam); Hanoi, Tôn Giáo, 2018 (ISBN 978-604-61-5634-5); entries reproduced on hdgmvietnam.com",
             "la": "vitae sanctorum martyrum Vietnamiae, cura Conferentiae Episcopalis Vietnamiae (Hội đồng Giám mục Việt Nam); Hanoi, Tôn Giáo, 2018 (ISBN 978-604-61-5634-5)",
             "es": "vidas de los santos mártires de Vietnam, editadas por la Conferencia Episcopal de Vietnam (Hội đồng Giám mục Việt Nam); Hanói, Tôn Giáo, 2018 (ISBN 978-604-61-5634-5)",
             "fr": "vies des saints martyrs du Vietnam, éditées par la Conférence épiscopale du Vietnam (Hội đồng Giám mục Việt Nam) ; Hanoï, Tôn Giáo, 2018 (ISBN 978-604-61-5634-5)",
             "de": "Leben der heiligen Märtyrer Vietnams, herausgegeben von der Vietnamesischen Bischofskonferenz (Hội đồng Giám mục Việt Nam); Hanoi, Tôn Giáo, 2018 (ISBN 978-604-61-5634-5)",
             "pt": "vidas dos santos mártires do Vietname, editadas pela Conferência Episcopal do Vietname (Hội đồng Giám mục Việt Nam); Hanói, Tôn Giáo, 2018 (ISBN 978-604-61-5634-5)",
             "vi": "Hội đồng Giám mục Việt Nam biên soạn; Hà Nội, Nhà xuất bản Tôn Giáo, 2018 (ISBN 978-604-61-5634-5)"}}}
# person, office, the book's entry (the locator)
HOLDERS = [("Q1288", "an_sat", "Thánh Đaminh Phạm Trọng Khảm, tử đạo ngày 13 tháng 01 năm 1859"),
           ("Q1287", "cai_tong", "Thánh Giuse Phạm Trọng Tả, tử đạo ngày 13 tháng 1 năm 1859"),
           ("Q1289", "cai_tong", "Thánh Luca Phạm Trọng Thìn, tử đạo ngày 13 tháng 01 năm 1859")]

def multi(d): return {l: {"language": l, "value": v} for l, v in d.items()}
def item_payload(k):
    v = ITEMS[k]; p = {"labels": multi(v["labels"]), "descriptions": multi(v["descriptions"])}
    if "aliases" in v: p["aliases"] = {l: [{"language": l, "value": a} for a in al] for l, al in v["aliases"].items()}
    return p
def item_snak(p, q): return {"snaktype": "value", "property": p, "datavalue": {"type": "wikibase-entityid", "value": {"entity-type": "item", "numeric-id": int(q[1:]), "id": q}}}
def str_snak(p, v): return {"snaktype": "value", "property": p, "datavalue": {"type": "string", "value": v}}
def office_st(office_q, book_q, entry):
    return {"mainsnak": item_snak(PID, office_q), "type": "statement", "rank": "normal",
            "references": [{"snaks": {"P4": [item_snak("P4", book_q)], "P28": [str_snak("P28", entry)]}, "snaks-order": ["P4", "P28"]}]}

api = Api(); E = C.load(api)
if PID in E:
    lab = api.call(action="wbgetentities", ids=PID, props="labels")["entities"][PID]["labels"].get("it", {}).get("value")
    if lab != PROP["labels"]["it"]: sys.exit(f"STOPPED: {PID} exists as {lab!r}")
elif 1 + max(int(k[1:]) for k in E if k[0] == "P") != int(PID[1:]):
    sys.exit("STOPPED: the next property ID is not " + PID)
make = PID not in E
def find(k):
    lab, desc = ITEMS[k]["labels"]["it"], ITEMS[k]["descriptions"]["it"]
    hits = [r["id"] for r in api.call(action="wbsearchentities", search=lab, language="it", type="item", limit=50)["search"]
            if r.get("label") == lab and r.get("description") == desc]
    return hits[0] if hits else None
qs = {k: find(k) for k in ITEMS}
print(PID, "to create" if make else "exists", "; items:", {k: v or "to create" for k, v in qs.items()})
tmp = {k: v or f"Q{90020 + i}" for i, (k, v) in enumerate(qs.items())}
def pay_for(q): return {p: {"claims": [office_st(q[o], q["book"], entry)]} for p, o, entry in HOLDERS
                         if q[o] not in C.vals(E[p], PID)}
X = E
for k, v in tmp.items():
    if not qs[k]: X = C.overlay(X, v, item_payload(k))
for p, d in pay_for(tmp).items(): X = C.overlay(X, p, d)
base = set(C.check(E)); bad = [b for b in C.check(X) if b not in base]
if bad: sys.exit("refused by the consistency rules: " + "; ".join(bad[:10]))
print("statements to write:", len(pay_for(tmp)), "; rules: everything passes")
if "--apply" not in sys.argv: sys.exit("Dry run: nothing written.")

ok = set(); guard = api.guard
api.guard = lambda k: None if k.get("action") == "wbeditentity" and hashlib.sha256(k["data"].encode()).hexdigest() in ok else guard(k)
tok = api.login()
def send(**k):
    ok.add(hashlib.sha256(k["data"].encode()).hexdigest())
    for attempt in range(6):
        try: return api.call(True, token=tok, bot=1, **{"assert": "bot"}, **k)
        except (SystemExit, OSError) as err:
            if attempt == 5 or not any(s in str(err) for s in ("failed-save", "timed out", "Connection", "unreachable", "502", "503", "504")): raise
            print("retry", attempt, k.get("id"), err, flush=True); time.sleep(10 * (attempt + 1))
if make:
    got = send(action="wbeditentity", new="property", summary="Office held",
               data=json.dumps({**{k: multi(v) for k, v in PROP.items()}, "datatype": "wikibase-item"}, ensure_ascii=False))["entity"]["id"]
    print("created", got)
    if got != PID: sys.exit(f"STOPPED: expected {PID}, got {got}")
    time.sleep(2)
for k in ITEMS:
    if not qs[k]:
        qs[k] = send(action="wbeditentity", new="item", data=json.dumps(item_payload(k), ensure_ascii=False),
                     summary="Office of the Nguyễn administration, or its source" )["entity"]["id"]
        print("created", qs[k], ITEMS[k]["labels"]["it"]); time.sleep(1)
for p, d in pay_for(qs).items():
    send(action="wbeditentity", id=p, data=json.dumps(d, ensure_ascii=False),
         summary="Office held, from Hạnh các Thánh Tử đạo Việt Nam (Hội đồng Giám mục Việt Nam)")
    time.sleep(0.4)
time.sleep(3)
F = api.call(action="wbgetentities", ids="|".join(h[0] for h in HOLDERS), props="claims")["entities"]
wrong = [p for p, o, _ in HOLDERS if qs[o] not in C.vals(F[p], PID)]
print("read back:", "all correct" if not wrong else f"WRONG {wrong}", qs)
