# Patch343 — midbattle physical recovery

Controlled laboratory checkpoint based on accepted342 dcee02f198efdc474420883df5f983af7f297b71. Source 2702ccebbe8e72d765bd5327d67279dd55499f31 on patch343-physical-drain. No production edits.

## Native results

15 new full-health paired scenarios with fixed seed 198, level 100 allies and level 90 opponents. Treecko and Mr. Mime had Drain Punch and Pound. Kabuto, Kabutops and Litten had Leech Life and Scratch. Wigglytuff used Swift against paired Spheal, Sealeo or Walrein using Water Gun. Only native decisions, including unresolved holds. No existing frozen parent replay.

- Treecko vs Walrein changed from HOLD with both allies fainted to victory in seven decision turns. Drain Punch healed 189 to 221. Treecko and Wigglytuff finished with 71 and 59 HP in battle, 72 and 60 in the postbattle party. Swift spent six PP instead of five.
- Treecko vs Sealeo healed 159 to 197, +25 team HP. Mr. Mime vs Sealeo healed 167 to 203, +36.
- Kabuto vs Spheal healed 159 to 197 with Leech Life, +40 team HP.
- Across the 15 pairs, victories rose from 10 to 11, observed final in-battle team HP from 4925 to 5156, foe HP removed from 8149 to 8175 and partner PP spent from 52 to 53. Total allied PP fell from 110 to 109 and decision turns from 65 to 63. Direct recovery was 144 HP. Four holds remain, Mr. Mime and Kabuto vs Walrein and Litten vs Sealeo and Walrein. No success inferred for those cases.

## Boundaries

All four changes have prior injury, both opponents live, phase 3, mask 12 and 10 PP in the parent. The candidate must show a native response, PP debit, damage and actual healing. The shared ranker compares physical contact drains with simple Normal contact hits. This proof covers clean field conditions and reviewed traits, special threats, no items, and excludes cutting attacks boosted by Sharpness. Physical defense applies to the drain, special defense to partner offense. Ice Scales does not halve a physical hit. No healing credit before surviving independent full critical hits.

The first experiment cost 15 HP against Sealeo and one turn against Spheal for Treecko. The revision conserves drain PP with a fast spread partner unless the drain independently secures a knockout with at least half the capped recovery usable. This is a bounded heuristic. All 23 prior controls matched, including previous holds. The manual override retained HP/PP through 383 samples. For unchanged Mr. Mime vs Walrein, phase/mask visibility differed on ordinary Pound turns 6 and 8. Both traces retained identical actions, PP and HP events. Missing receipts were not treated as positive evidence.

## Recovery

Use tools/make343.py with the private accepted342 source. Apply tools/audit343.py to the freshly repinned auditor once. The private archive includes HANDOFF343.md, rejected trial evidence and the incremental inventory. ROM 97.21%, EWRAM 97.52%, IWRAM 73.72%. Inherited unused variable and RWX linker warnings remain.

- Lab SHA256 1d2338dbf5cf7fa1e31a867b6b0093237df414b3f6e75dba118e671f5fe478fb
- Archive 5c84a94fd42fd136316c652ea24e1ad04f41f28e0c4f973f5757ca71e1a573ab
- Manifest 09d3b9bbb8b3ed954d47e091e1b80b6d3ef71af7ab9d6e11b7a840fb4326f736 (831 files)
- Inventory 4430eddd7860bb40c770360e3e551cd4b61d00eaa4478df9bd41428903b8ca48
