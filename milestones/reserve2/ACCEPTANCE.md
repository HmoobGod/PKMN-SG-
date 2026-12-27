# Accelerated milestone 2

Native controlled doubles lab. Source 651533f13e0f443f22ed137253982367de55d6af on milestone-2-reserve-cover. Apply combined.patch alone to Patch353 battle_util353.c, source b34f3664e02d3941d283b6bc011d9a118d918a64. Result SHA256 6b31c6b10457d047e7cfbb3d8bd93ef39dc3fb7da17860139c58ae41d305b5a3. Earlier reserve.patch is intermediate only.

The old reserve rules retain priority. Two new fallback decisions compare predicted incoming damage against both remaining allies independently. One forecasts two turns of Water pressure before withdrawing a threatened teammate. The opening switch considers faster Rock attacks, budgets the full critical entry for each ally, and does not discount damage for a screen that has yet to take effect. It can choose a slower reserve. Neither rule matches fixture, species or move IDs. Both have limited applicability to clean, ordinary special attacks and compatible teammates. Later critical hits can still change the outcome.

- Seed 198 benchmark improved from 57/79 to 64/79, with all existing wins retained.
- Nine previously recurring reserve stops across three seeds improved from 0/27 to 14/27.
- Combined matched set improved from 58/99 to 76/99. These counts overlap.
- All 18 new victories retained three allies. Four existing victories finished at the same turn with 324 additional combined postbattle HP and four fewer PP.
- One sampled Swift difference verified against native action notice, response and matching combat events. Manual intervention passed with no allied HP or PP spent.
- Private production link checked separately. No production gameplay, installation, owner save or navigation test.

Use screen.py, audit.py and rescue.py in the restored combined lab directory with the existing preflight, host, parent verifier, certified disposable save and Batch1 evidence. Use fresh output directories. Preserve full native controls at acceptance. Investigate the five remaining reserve stops, particularly spread partner coverage, then the ten no-reserve stops.
