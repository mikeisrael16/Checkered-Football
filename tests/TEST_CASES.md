# Checkered Football — test cases

Run before every release:

```
pip install playwright && playwright install chromium
python3 tests/run_tests.py            # full run (~8 min)
python3 tests/run_tests.py --quick    # one full match instead of two
```

| ID | What is checked | How |
|---|---|---|
| TC01 | Game loads, menu visible, version shown, no JS errors | open index.html |
| TC02 | 65 national teams in the picker, every flag is drawn | count tiles, scan flag canvases |
| TC03 | Every team has a full roster, RU+HE player names, commentator voice clip and crowd chant | iterate TEAMIDS |
| TC04 | Kits never clash — all 4160 team pairings keep shirt colours apart | kitColors() on every pair |
| TC05 | All 8 languages (ru, he, en, fr, de, it, es, zh): no untranslated string; RTL only for Hebrew | T() for every key |
| TC06 | Language screen opens from the menu and switches language | click 🌐 Language → Deutsch |
| TC07 | Offside: pass into the box is blocked when no outfield defender is inside; allowed with one; GK ignored | offside() |
| TC08 | Special ability goes on a 3–4 turn cooldown after use | useAb() |
| TC09 | 2 players on one screen: player 2 controls the second team, no AI move | 👥 mode, end turn |
| TC10 | A crash opens a bug report (version, device, game state, stack, last actions) that can be closed | throw an error |
| TC11 | Manual “Report a bug” button in the menu | click it |
| TC12 | World Cup draw: 32 teams = top-16 + player's team + random; 8 groups; bracket runs to a champion (63 games) | wcNew() ×4 teams |
| TC13 | Layout fits 320×568 … 1280×800, no button off-screen; landscape phone shows “rotate” | 6 viewports + 844×390 |
| TC14 | Training mode starts | 🎓 Training |
| TC15 | Full AI-vs-AI match plays to the final whistle; test ad after each half and after the match | ru + zh |
| TC17 | World Cup progress is saved after a finished match | localStorage fvk_wc_v3 |

Manual checks on a real phone before upload: sound/commentary plays, touch targets comfortable, ads close after 5 s, “Send” in the bug report opens the share sheet.
