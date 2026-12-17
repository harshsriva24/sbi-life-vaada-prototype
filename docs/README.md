# Vaada prototype

A clickable, phone-sized prototype of **Vaada**, a concept add-on inside the SBI Life SmartCare app. Everything in the existing app (Home, My Policy, Pay Premium, Profile, Quick Services) is kept; Vaada adds new screens on top.

> Concept only. Not an official SBI Life app. Demo data only. No real login, no payments, nothing leaves your browser.

## Try it
Live: https://harshsriva24.github.io/sbi-life-vaada-prototype/

Or run it locally:
```bash
python3 -m http.server 8765 --directory docs
```
Open http://localhost:8765. On a laptop it shows an iPhone frame with a demo guide on the left; on a phone it fills the screen. Use the **English / हिन्दी** switch on the login screen.

## Suggested 2-minute walkthrough
1. **Login**: tap "Build my Vaada" in the "No policy yet?" card (new). The demo number is pre-filled and the OTP fills itself in.
2. **Promise Map**: switch promises on or off and drag the amounts. Tap "Why this number?" to see the sum.
3. **Start small**: pick ₹10 lakh (₹3 a day), choose a plan and a debit option, then confirm.
4. **Grows with you**: use the demo "fast-forward 3 years" to see a home-loan sanction and raise cover.
5. **Family Key**: preview the WhatsApp card the nominee gets and what Maa sees.
6. **Privacy and "Talk to a person"** from the Vaada home.

## Files
- `index.html`: layout, styles (SmartCare-style palette), phone frame, demo guide
- `app.js`: screens, actions and the premium/cover formulas (commented for learning)
- `strings.js`: all text in English and Hindi

## How the numbers work (illustrative)
Premium per month = cover in lakh × ₹8.8 (× 1.08 with Future Proofing). Recommended cover = sum of promises + 15% buffer, rounded up to the next ₹5 lakh. Real rates would come from SBI Life's rate card.

## Privacy by design
Consents are off by default, nudges are capped by the customer, and the only thing saved in the browser is the language choice.
