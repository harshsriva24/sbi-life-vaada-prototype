# Vaada: an SBI Life SmartCare add-on

**Team Challengers, IMT Ghaziabad · SBI Life IdeationX 3.0 · Idea Screening Submission**

> Concept work for a student competition. Not an official SBI Life product. Demo data only.

## The idea in one paragraph
Young India is aware of life insurance (85%) but few own it (28%). SmartCare begins at a policy number, so a first-salary customer with no policy has no door in. **Vaada** (वादा, "promise") adds that door: list who you look after, see one protection number with the sum shown, start from about ₹3 a day, let cover grow at life moments through SBI Life's own Smart Shield Plus Future Proofing, and give the nominee a WhatsApp card and claim kit. Consent is off by default, and a person confirms every sale.

## What is in this folder
| Path | What it is |
|---|---|
| `deck/SBI_Life_IdeationX3_Vaada_TeamChallengers.pdf` | The submission: cover, 2 content slides, thank-you, 9 annexures (PPTX alongside, editable, Montserrat font, native charts) |
| `docs/` | Clickable prototype in a lookalike of the current SmartCare app (English and Hindi). See `docs/README.md` |
| `research/impact_model.xlsx` | 3-year impact model with live formulas; change an input and everything recalculates |
| `research/survey_summary.json`, `market_data.json` | Aggregated survey counts and public market series that feed the deck's charts (`survey_summary.py` and `market_data.py` regenerate them; raw survey rows and Statista files stay private) |
| `research/SBI_Life_research_notes.md` | Sources, SmartCare teardown, how this differs from other ideas |
| `deck/build_deck.py`, `capture_screens.py`, `impact_model.py` | Scripts that regenerate the deck, the phone screenshots and the model |

## Try the prototype
Live: https://harshsriva24.github.io/sbi-life-vaada-prototype/

Or run it locally:
```bash
python3 -m http.server 8765 --directory docs
```
Then open http://localhost:8765. No install, no API key, no cost.

## Honest limits
- Primary survey: 31 respondents from the team's own networks; 74% aged 45–64, none under 25. Used as direction, not proof. A validation survey of 18–30 year-olds is the planned next step.
- Premiums, conversion rates and costs are team assumptions, listed in Annexure 2.
- Hindi strings are drafted and need a native speaker's review.
- The SBI Life logo is redrawn for the concept; swap in the official file if permitted.
