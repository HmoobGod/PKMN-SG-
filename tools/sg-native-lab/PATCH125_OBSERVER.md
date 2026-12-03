# Patch125 lab-only observer and runner overlay

Production patch: a461f6068e419b4bf1bcec5bc898baa0fc669471 (apply to exact Patch123 production tree). Keep the lab separate. Link changed battle_util.o with previously compiled lab battle_main.o and field_control_avatar.o only in the lab variant; link production with original battle_main.o and field_control_avatar.o. The private incremental archives contain exact compiled objects, pinned host, complete build and observer sources, evidence, and restoration instructions.

## Observer addition (after X32 output, before P84)
```c
 /* Patch125: exact script and enemy party observer; no guest writes. */
 uint32_t cursor=r32(0x02001b40);
 printf("X125 %lu %08x %08x %u %u %08x ",frame,cursor,r32(0x03002e64),r8(0x02001ea9),r8(0x02038eb2),r32(0x02001d2c));
 print_hex_bytes(guest(0x02001b00,60),60);putchar(' ');print_hex_bytes(guest(0x02001bd4,8),8);putchar(' ');
 puts("0000000000000000"); /* ROM cursor resolved offline against pinned ELF */
 if(guest(0x02038eb8,576)){printf("E125 %lu ",frame);print_hex_bytes(guest(0x02038eb8,576),576);puts("");}
```
The addresses and record sizes are verified linked symbols; repin before reuse on a different build. Do not infer ROM bytes from the placeholder. Resolve the cursor against the exact ELF/ROM. Use audit_rosters.py on the matching E125/P84 frame to validate both parties, including reserve records.

In tactical_audit32.py, extend the existing double opponent-only spread test from move==157 to move in (157,129); preserve effect, target, category, both snapshot anchor, ownership, neutral, payload and PP checks. This is an audit adjustment, not a guest modification.

Final lab pins: ROM b741105be2df3090f5a52b6afc30f5e11d3f8dec165d89f4a411a3dadfa397c9, bridge b34ab689c2b18a0c7484dfbc86f4b811fc970d510ae71c8c434b41ef6e812f6c, scenario offset 0x466e08, 504 bytes. Certified disposable142 save SHA256 e4d7fcbe02935f585e61024bd5f0735744bdc3b2d37a57b3195b976692e23220. Same scenario JSON and seeds as Patch124. Production ROM 7f2815c4d93cb115f96914353566c3398fadfb6023135478d1382fbf6d22feda has no lab symbols. No lab trigger, RNG seed, custom team, or observer linked into production.

Before/after: four control victories and same automatic move sequences. 02 progresses beyond manual menu via two Swift selections/PP debits, beyond faint message to GiveExp+6. 03 progresses beyond owned final faint to LocalBattleLostPrintWhiteOut+4. 07 remains at FaintedMonSendOutNew+2. HOLDs are not certified terminal outcomes. Both six-slot initial parties audited. No production healing or adaptive switching change in this increment.
