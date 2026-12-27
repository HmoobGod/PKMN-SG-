# Milestone 7 partner timing

Source 9709a6a33a4b7ccb398d69b5f90531eaa7447fb9 branch milestone-7-partner-timing. Apply milestones/timing7/milestone7.patch to M6 battle_util.c from 64b940d295e9fa66d181fb2e3ad8d05829ec441c. Source SHA256 a7938cf2cd1f0986917aa6f35f3ac9a82ee4e3c02ccad196585b62d70fc3c72c.

The team can focus an exposed opponent with a faster draining move. The follow-up checks partner damage and whether the attack can finish the target. With one enemy left, the AI considers earlier recovery if the slower partner is threatened by two ordinary hits. Critical survival checks remain independent. The forecast assumes repeated targeting is possible. It does not know the opponent's future actions.

Against Walrein and Sealeo seed 199 changed from a stop to a win with Chikorita and Gible at 166 and 50 HP. Seed 200 stayed a win but changed from 103 and 116 to 166 and 17, a 36 HP total cost. Seed 198 Chikorita improved from 187 to 231 while Gible still fainted. The other four benchmark stops retained identical actions, PP use and observed HP transitions. The five benchmark stops remain open. The separate production candidate was linked but never promoted or played.

Rejected early switching moved the faint to Wigglytuff and lost a previous win. Delaying the second drain against paired Walrein left more enemy HP. Do not repeat those experiments. Next evaluate safe interventions before Gible takes a second hit and before Litten enters lethal range. Compare a switch plus the next incoming volley against the damage prevented by attacking. Penalize shifting losses onto the teammate. Retain the new seed 199 win while improving seed 200 survival. Use the controlled native lab only and preserve native mechanics, legality, PP, RNG, enemy AI, manual and shiny fallbacks, owner decisions and originals. Story and automated navigation remain shelved.

Verified native results 74/79 and 93/99 unchanged, 105/117 versus 104/117, all prior wins retained. Manual override passed.
