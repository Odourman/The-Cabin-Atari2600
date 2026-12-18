# Alla gamla och nya svårighetsvärden

CT = tidigare Classic. ET = tidigare Expert. NC = ny Classic (exakt ET). NE = ny Expert. Intervall anges som min–max (medel), 32 bildrutor per tick. Minut 6 gäller fortsatt. För dörrklass stängd avses dödad slots dörr; en öppen betyder den dödade slots dörr öppen och den andra stängd. Formeln är bas + (nästa Rand & mask). Koder och full precision i tables.json.

| Dörrklass | Minut | CT | ET = NC | NE | Kortare medel |
|---|---:|---|---|---|---:|
| Dödad slots dörr stängd | 0 | 16–31 (23.5) | 10–25 (17.5) | 8–19 (13.5) | 22.9 % |
| Dödad slots dörr stängd | 1 | 15–30 (22.5) | 9–24 (16.5) | 7–18 (12.5) | 24.2 % |
| Dödad slots dörr stängd | 2 | 14–29 (21.5) | 8–23 (15.5) | 6–17 (11.5) | 25.8 % |
| Dödad slots dörr stängd | 3 | 13–28 (20.5) | 7–14 (10.5) | 6–9 (7.5) | 28.6 % |
| Dödad slots dörr stängd | 4 | 12–19 (15.5) | 6–13 (9.5) | 6–8 (7) | 26.3 % |
| Dödad slots dörr stängd | 5 | 10–17 (13.5) | 5–12 (8.5) | 5–8 (6.5) | 23.5 % |
| Dödad slots dörr stängd | 6 | 9–16 (12.5) | 4–11 (7.5) | 4–7 (5.5) | 26.7 % |
| En öppen | 0 | 7–14 (10.5) | 3–4 (3.5) | 2–3 (2.5) | 28.6 % |
| En öppen | 1 | 6–13 (9.5) | 3–4 (3.5) | 2–3 (2.5) | 28.6 % |
| En öppen | 2 | 5–12 (8.5) | 3–3 (3) | 2–3 (2.5) | 16.7 % |
| En öppen | 3 | 5–8 (6.5) | 3–3 (3) | 2–2 (2) | 33.3 % |
| En öppen | 4 | 4–7 (5.5) | 2–3 (2.5) | 2–2 (2) | 20.0 % |
| En öppen | 5 | 3–6 (4.5) | 2–3 (2.5) | 2–2 (2) | 20.0 % |
| En öppen | 6 | 3–4 (3.5) | 2–2 (2) | 2–2 (2) | 0.0 % |
| Båda öppna | 0 | 3–4 (3.5) | 2–3 (2.5) | 2–2 (2) | 20.0 % |
| Båda öppna | 1 | 3–4 (3.5) | 2–3 (2.5) | 2–2 (2) | 20.0 % |
| Båda öppna | 2 | 3–4 (3.5) | 2–2 (2) | 2–2 (2) | 0.0 % |
| Båda öppna | 3 | 3–3 (3) | 2–2 (2) | 2–2 (2) | 0.0 % |
| Båda öppna | 4 | 3–3 (3) | 2–2 (2) | 2–2 (2) | 0.0 % |
| Båda öppna | 5 | 2–3 (2.5) | 2–2 (2) | 2–2 (2) | 0.0 % |
| Båda öppna | 6 | 2–3 (2.5) | 2–2 (2) | 2–2 (2) | 0.0 % |

**Start (första / andra slot):** CT 6–7 / 15–22, ET = NC 4–5 / 11–14, NE 3–4 / 8–11. Slotordning och RNG-sekvens oförändrade.
**Dörrbonus (CT, ET, NC, NE):** +18 / +17 / +16 / +15 / +14 / +12 / +11 ticks för minut 0–6+, mättnad 255; aktiva slots får ingen väntetidsbonus.
**Rörelse:** fartackumulatorsteg för CT = 48 / 64 / 80 / 100 / 120 / 140 / 160 + RNG(0–31); ET = NC = NE adderar 16, alltså bas 64 / 80 / 96 / 116 / 136 / 156 / 176 + samma RNG. Därutöver oförändrad HP-minutböjning, stun, kollision och fysisk rörelse.
**Rankåterväxt:** laddning CT 56 ticks, ET = NC = NE 84.
**Antisynkronisering:** samma 3/4 och 1/2 (båda dörrar öppna) i alla fyra kolumner. Dödad-slot-timern har golv 2 för att inte förkorta bevarad likfas.
