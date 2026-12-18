# Patch345 — recovery after an opposing faint

Native lab only. Direct parent c293eafe60b20b4310524a039b854226e91d3d02. Source 0874fb830b5d8f41ee0448ad93bf8236d00ac660 on patch345-cleanup-drain.

## Gameplay

All six changed battles remained victories and finished one decision turn earlier. Across those six, remaining in-battle team HP increased from 1803 to 2344 (+541), direct healing from 191 to 459 (+268), and damage remained 3684. Allied PP decreased from 71 to 60, including Swift from 33 to 28 across 38 versus 32 turns. Swift was still selected alongside each new drain. No additional victory or prevented faint.

- Mr. Mime with Wigglytuff gained 32 HP against Walrein and Spheal, 170 against Walrein and Sealeo and 46 against paired Walrein.
- Treecko with Wigglytuff gained 76, 137 and 80 respectively.

Eight new frozen, full-health mixed opponent battles used seed 198 and levels 100/90. The other 38 parents came from accepted344 recordings. Of all 46 pairs, 36 were victories and 10 holds on both sides. All other 40 matched move, outcome and HP/PP events. One additional ordinary Swift request/mask sample was visible in the unchanged Kabuto Walrein/Spheal candidate (turn index 6). No missing observations were credited. No resolution of the earlier Kabuto or Litten holds.

## Scope

The shared evaluator checks an injured actor, both allies present, one confirmed absent zero-HP foe without reserves, and a remaining Ice Scales target. The physical drain's capped minimum must be at least twice the ordinary high roll. All prior contact, accuracy, order, PP, item, trait and independent full critical survival checks remain. Each changed decision had a phase 3 request, mask 12, remaining PP, witnessed debit, damage and healing. Benefits shown for Drain Punch only.

92 native reports checked. Manual override passed 383 samples with HP and PP unspent. The private archive was downloaded afresh and all 730 files verified by streaming extraction against the manifest. Use tools/make345.py on the private accepted344 source and tools/audit345.py on the repinned candidate auditor. See HANDOFF345.md in recovery.

ROM 97.21%, EWRAM 97.52%, IWRAM 73.72%. Inherited unused variable and RWX linker warnings remain. No production changes.

- Lab a71d8c2b47724535573dffaa73c57bf0981995166d9646c5e07714e7974bbaf8
- Archive 3e91c7588882f45138ce3d5195341e7a112ac57f3c4b3d0e98284ebcd7899ccc
- Manifest 90d4afa1a358df597b8346a3b4d777246907029024eaace935176d80aea193c7
- Inventory cac4fd5fa7487577007514d1d1c8e54efce8ba58f3393e8ba39d4b5fd71d5638
