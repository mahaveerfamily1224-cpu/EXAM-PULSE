# EXAM PULSE — Ad monetization plan

## Recommended network
Use Google AdMob for the first Android release. AdMob is the most straightforward starting point for a small Android app and supports standard banner and native placements.

## Recommended placements
- A small adaptive banner at the bottom of the Home and Vacancy List screens, outside navigation and action controls.
- One native ad card after several organic vacancy cards (for example, after every 8–10 listings), clearly labelled “Ad”.
- Do not place ads beside Apply buttons, notification permissions, or navigation controls.
- Avoid interstitial ads during vacancy reading, application-link opening, or back navigation. If ever used, show only at a natural transition and keep frequency low.

## Setup checklist
1. Publish EXAM PULSE on Google Play with a complete store listing and privacy policy.
2. Create/verify a Google AdMob account and add EXAM PULSE as an Android app.
3. Create banner and native ad units. Use Google's test ad unit IDs during development; never click your own live ads.
4. Add the official Google Mobile Ads SDK through a Capacitor-compatible Android integration.
5. Configure the AdMob App ID in AndroidManifest.xml and the ad-unit IDs in app configuration. Keep IDs out of source control if the repository is public.
6. Add a consent flow using Google's User Messaging Platform (UMP) SDK where required, and respect the user's consent and privacy choices.
7. Publish an app-ads.txt file at the developer website root and verify it in AdMob when required.
8. Complete AdMob's app-readiness review and monitor policy centre, ad serving and finalized earnings.

## Privacy and policy
- Add ads, analytics and consent disclosures to the privacy policy and Play Data safety form.
- Request only the consent and permissions needed. Do not collect unnecessary personal data.
- Never encourage users to click ads, reward ad clicks, or place ads so they can be mistaken for vacancy cards or Apply buttons.
- Use test ads while developing and testing. Invalid traffic can disable ad serving or the account.
- Do not show personalized ads unless the applicable consent and legal requirements are satisfied.

## Revenue expectations
Ad revenue depends on active users, ad impressions, geography, format, fill rate and eCPM. There is no guaranteed amount. A useful estimate is:
monthly revenue ≈ (monthly impressions ÷ 1,000) × realized eCPM.

## Account and payment
The AdMob account owner must complete the requested identity, address, tax and bank/payment verification. Google currently documents a USD 10 (or local equivalent) earning/verification step and a USD 100 payment threshold for USD reporting accounts; the exact payment threshold depends on the account's reporting currency.


## Release gate and owner credentials

The current repository does not have an AdMob SDK, production App ID, banner unit ID, or publisher app-ads.txt details configured. Keep ads disabled until the owner supplies the real AdMob App ID and banner ad-unit ID, a public developer contact email, and the public privacy-policy URL. AdMob app readiness normally requires a publicly listed app in a supported store and a review; do not expect instant ad revenue from a debug APK or private testing track. Never click your own ads.
