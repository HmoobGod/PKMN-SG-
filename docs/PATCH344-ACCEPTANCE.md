# Patch344 — early offense for a threatened partner

Native laboratory only. Parent 6f9f2053332e56ffb8c1a55ec4284fc8ef7dc05b. Source 88218b2ce1dd54db70445b9ae937add041df5420 on patch344-partner-pressure. Production unchanged.

## Changed battle

Mr. Mime and Wigglytuff against two Walrein. The frozen parent reached a manual hold after both allies fainted and one opponent retained 71 HP. The candidate won with 128 and 104 battle HP (129 and 105 in the party after battle). All 37 other controls matched, including three unresolved physical cases and three older holds. The 15 physical cases now have 12 wins, up from 11.

The first turn was unchanged. Wigglytuff fell from 421 to 294 before Swift. Mr. Mime was at 221/221. Both opponents were live at 258 and 265. Both runs witnessed phase 3, mask 12 and 10 Drain Punch PP. The candidate used Drain Punch for 92 damage instead of Pound for 25. No HP was recovered then. A later Drain Punch dealt 66 and healed 126 to 159. Both had native PP debits and concurrent Swift requests.

Seven decision turns instead of nine. Foe HP removed rose from 579 to 650. Allied PP stayed at 13. Swift use rose from four to six. Two fewer allied faints. This single paired result does not establish a general win rate or identical later damage rolls.

## Scope and verification

The shared ranker can consider a full-health physical drain after ordinary actions if an injured spread partner cannot reliably act first against two Ice Scales foes. The ally must survive the current independent full critical ceiling but face danger across two such rounds. The minimum damage capped to target HP must reach twice each ordinary alternative's high roll on both foes. Existing order, move legality, contact, item, trait, partner offense and earlier-hit checks remain. No healing is assumed. The narrow scope needs new evidence before expansion.

The auditor separates full-health offense from injured recovery. The existing B override passed with 383 samples, no spent HP or PP and no outcome. All 38 parent recordings were reused. The private recovery contains HANDOFF344.md and verify344.py. Rebuild with tools/make344.py against the private Patch343 source and apply tools/audit344.py to the repinned host auditor once.

ROM 97.21%, EWRAM 97.52%, IWRAM 73.72%. Inherited unused-variable and RWX linker warnings remain.

- Lab 5b21f046bfdf0da99bd00e29614190e61e1ca8841daaed6f7371cbba25b624c1
- Archive afeba392ecdd83ec8fe458f450b34a44c55bc25df4883f068cb5157907b30ef7
- Manifest 94a5578b967c30afccdb14cf05a10616000150c626032eb01662a23d2df16bcb (540 files)
- Inventory 3e9dd95533a1727fe1d21fcf5373dd0082e73e24d10cd2ff30cd1194b1d97a67
