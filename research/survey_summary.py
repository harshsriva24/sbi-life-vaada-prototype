"""Turns the raw survey sheet into aggregate counts (research/survey_summary.json).
Only counts and a few hand-picked quotes leave this script: no names, phones or emails exist in the sheet anyway.
Run:  python3 research/survey_summary.py     (needs survey/survey_responses_n31.xlsx, kept off GitHub for privacy)"""
import json, pathlib, collections, openpyxl

ROOT = pathlib.Path(__file__).resolve().parent.parent
ws = openpyxl.load_workbook(ROOT/"survey"/"survey_responses_n31.xlsx").active
rows = list(ws.iter_rows(values_only=True)); H = rows[0]; D = rows[1:]; N = len(D)

def col(prefix):                       # find a column by the start of its question text
    return next(i for i, h in enumerate(H) if h and str(h).startswith(prefix))
def count(i, rows=D):                  # single-choice tally
    return dict(collections.Counter(str(r[i]) for r in rows))
def multi(i, rows=D, skip=("None", "Not applicable")):   # multi-select tally (comma separated)
    c = collections.Counter()
    for r in rows:
        v = r[i]
        if not v: continue
        for part in str(v).replace("Family decides, not me", "Family decides (not me)").split(", "):
            if not part.startswith(skip): c[part.strip()] += 1
    return dict(c.most_common())

AGE, LOC, OCC, INS = 1, 3, 5, 8
young = [r for r in D if r[AGE] == "25–34"]; older = [r for r in D if r[AGE] != "25–34"]

trust_src = ["Family or friends", "An agent I know personally", "Bank relationship manager", "Insurance company website / app",
             "Comparison website", "YouTube / Instagram creators", "A trained local person"]
trust = {}
for k, s in enumerate(trust_src):
    c = count(15 + k); trust[s] = {"a_lot": c.get("Trust a lot", 0), "somewhat": c.get("Somewhat", 0), "not_much": c.get("Not much", 0)}

comfort_src = ["Reading WhatsApp text", "Voice notes in my language", "Typing to a chatbot", "Voice bot on a call", "Agent using an AI app"]
comfort = {}
for k, s in enumerate(comfort_src):
    c = count(23 + k); comfort[s] = {"very": c.get("Very comfortable", 0), "ok": c.get("OK", 0), "not": c.get("Not comfortable", 0)}

def very(rows, i): return sum(1 for r in rows if r[i] == "Very comfortable")
pay_i = col("How would you like to pay premiums")
S = {
 "n": N,
 "age": count(AGE), "metro": sum(1 for r in D if str(r[LOC]).startswith("Metro")), "tier23": sum(1 for r in D if not str(r[LOC]).startswith("Metro")),
 "occupation": count(OCC), "insured": sum(1 for r in D if r[INS] == "Yes"), "language": count(7),
 "trust": trust, "comfort": comfort,
 "prefer_buy": count(22),
 "how_bought": count(9),
 "ai_consider": count(28),
 "ai_worry": multi(29),
 "lapse": count(11), "lapse_reason": multi(12), "help_pay": multi(13),
 "pay_pref": count(pay_i),
 "afford": count(32),
 "barriers": multi(14, skip=("None",)), "trust_drivers": multi(31),
 "young_n": len(young), "older_n": len(older),
 "young": {
    "whatsapp_very": very(young, 23), "ai_agent_very": very(young, 27), "ai_agent_ok_or_very": sum(1 for r in young if r[27] in ("Very comfortable", "OK")),
    "upi_autopay": sum(1 for r in young if r[pay_i] == "UPI AutoPay (auto-debit)"), "privacy": sum(1 for r in young if "privacy" in str(r[29])),
    "barriers": multi(14, young, skip=("None",)), "uninsured": sum(1 for r in young if r[INS] == "No"),
    "afford": count(32, young), "prefer_buy": count(22, young), "trust_family": sum(1 for r in young if r[15] == "Trust a lot"),
    "trust_app": sum(1 for r in young if r[18] == "Trust a lot")},
 "older": {"whatsapp_very": very(older, 23), "ai_agent_very": very(older, 27), "upi_autopay": sum(1 for r in older if r[pay_i] == "UPI AutoPay (auto-debit)"),
           "privacy": sum(1 for r in older if "privacy" in str(r[29])), "trust_family": sum(1 for r in older if r[15] == "Trust a lot"),
           "trust_app": sum(1 for r in older if r[18] == "Trust a lot")},
 # verbatim answers to "what would make buying or renewing easier?" (light spelling fixes only), with who said it
 "quotes": [
   ("If it's hassle-free and doesn't give me a 1000 notifications every day.", "Student, 25–34, Odisha"),
   ("Better benefits and clear terms and coverage.", "Salaried, 25–34, Maharashtra"),
   ("A user-friendly platform.", "Salaried, 25–34, Uttar Pradesh"),
   ("Inform me through a WhatsApp message, where you do not feel disturbed by anyone.", "Homemaker, 45–54, Uttar Pradesh"),
   ("A known person explaining it well.", "Salaried, 45–54, Maharashtra"),
   ("Door-step facility by a knowledgeable agent.", "Government employee, 45–54, Uttar Pradesh")],
}
out = ROOT/"research"/"survey_summary.json"; out.write_text(json.dumps(S, indent=1, ensure_ascii=False)); print("wrote", out)
print(json.dumps({k: S[k] for k in ("barriers", "trust_drivers", "ai_worry", "afford", "pay_pref", "help_pay", "lapse_reason")}, indent=1, ensure_ascii=False))
print(json.dumps(S["young"], indent=1, ensure_ascii=False)); print(S["older"])
