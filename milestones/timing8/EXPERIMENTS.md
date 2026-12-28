# Milestone 8 candidate screening
All four native variants were compared against M7 under the existing controlled lab. Original save and ROM were never used.
- d8: independently safe late drain for threatened slower partner. Seeds 198 and 199 unchanged; seed 200 pre-XP HP 165/16 to 196/37. Submitted to full 117-case gate.
- h8: stronger attack when the slower partner might not contribute damage. Paired Walrein improves the surviving actor's HP in seeds 199 and 200, but partner still faints. Seed 198 unchanged. Experimental, not integrated.
- r8: alternate spread-partner pivot. No gain; native results 198 HOLD, 199 VICTORY, 200 HOLD as before. Rejected.
- s8: earlier exposed-target priority. Three mixed Litten/Spheal seeds defeat both enemies sooner but Litten still faints; 6000-frame outcome HOLD. Experimental, not integrated; do not equate missing receipt with a certified victory. 

## h8 (not integrated)

```diff
--- a/battle_util.c
+++ b/battle_util.c
@@ -17876,7 +17876,28 @@
             if (GetMoveTarget(p)!=TARGET_SELECTED || !SG326Plain(h^2,p,FALSE) || !IsBattleMoveSpecial(p)) return FALSE;
             peak=max(peak,SGTacticalDamageRange(h^2,f,p,ally,foe).high);
         }
-        if (!peak || peak+SGTacticalDamageRange(h,f,old,my,foe).high+8>=gBattleMons[f].hp) return FALSE;
+        if (!peak) return FALSE;
+        if (peak+SGTacticalDamageRange(h,f,old,my,foe).high+8>=gBattleMons[f].hp) {
+            /* If the slower partner may faint before acting, do not count
+             * on its damage. An independently safe stronger hit can deny
+             * another volley. Preserve the original rule for a safe ally. */
+            if (!gBattleTurnCounter || SGTacticalEffectiveSpeed(h^2)>=SGTacticalEffectiveSpeed(f)
+                || gBattleMons[h^2].hp*2>gBattleMons[h^2].maxHP) return FALSE;
+            u32 own=0, threat=0;
+            for (u32 e=1;e<4;e+=2) {
+                enum Type et[3];GetBattlerTypes(e,FALSE,et);u32 worst=0,other=0;
+                for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(e,j)) {
+                    enum Move p=gBattleMons[e].moves[j];
+                    if (!SG326Plain(e,p,FALSE) || GetMoveAccuracy(p)!=100) return FALSE;
+                    worst=max(worst,SG143DamageRollsMode(e,h,p,et,my,GetMovePower(p),0,NULL,TRUE,FALSE).high+4);
+                    other=max(other,SG143DamageRollsMode(e,h^2,p,et,ally,GetMovePower(p),0,NULL,TRUE,FALSE).high+4);
+                }
+                own+=worst;threat+=other;
+            }
+            struct SGTacticalRange before=SGTacticalDamageRange(h,f,old,my,foe), after=SGTacticalDamageRange(h,f,m,my,foe);
+            if (own>=gBattleMons[h].hp || threat<gBattleMons[h^2].hp || after.low<=before.high
+                || before.low/2>=gBattleMons[f].hp) return FALSE;
+        }
     }
     for (u32 e=1;e<4;e+=2) {
         for (u32 j=0;j<=ARRAY_COUNT(gBattleMons[e].innates);j++) {
```

## r8 (not integrated)

```diff
--- a/battle_util.c
+++ b/battle_util.c
@@ -35118,6 +35118,80 @@
     }
     return PARTY_SIZE;
 }
+/* Withdraw an endangered low-impact spread partner before it can be
+ * removed. Require a healthy continuing attacker with strong contact
+ * recovery and a full-health special reserve that resists every threat.
+ * Never assume a particular target or take credit for a forecast KO. */
+static u32 SG8PartnerPivot(enum BattlerId h)
+{
+    enum BattlerId a=h^2;
+    if (!gBattleTurnCounter || SGDoubleLiveMask()!=15 || gAbsentBattlerFlags
+        || CountUsablePartyMons(0)!=1 || gChosenActionByBattler[a]==B_ACTION_SWITCH
+        || gBattleMons[h].hp*2>=gBattleMons[h].maxHP || gBattleMons[a].hp!=gBattleMons[a].maxHP
+        || !CanBattlerEscape(h) || !SG331ScopeMode(h,14) || !SG331EnemyScope()) return PARTY_SIZE;
+    const struct SGDoubleReceipt *r=SGDoubleReceiptFor(h), *ar=SGDoubleReceiptFor(a);
+    if (!r || !ar || !SGDoubleSameContext(h,r) || (r->phase!=SG_RECEIPT_FIGHT && r->phase!=SG_RECEIPT_SWITCH)
+        || ar->phase==SG_RECEIPT_MANUAL) return PARTY_SIZE;
+    enum Move spread=gLastMoves[h], hit=gLastMoves[a];
+    if (spread<=MOVE_NONE || spread>=MOVES_COUNT || hit<=MOVE_NONE || hit>=MOVES_COUNT
+        || gLastResultingMoves[h]!=spread || gLastResultingMoves[a]!=hit
+        || !SG331PlainSpread(h,spread) || !IsBattleMovePhysical(hit)
+        || GetMoveEffect(hit)!=EFFECT_ABSORB || !MoveMakesContact(hit)
+        || GetMoveAbsorbPercentage(hit)!=50 || GetMoveAccuracy(hit)!=100
+        || !SG253Legal(h,spread) || !SG253Legal(a,hit)) return PARTY_SIZE;
+    enum Type ht[3],at[3]; GetBattlerTypes(h,FALSE,ht);GetBattlerTypes(a,FALSE,at);
+    u32 bound[4]={0},progress[4]={0},pressure=0,allyThreat=0;
+    for (u32 f=1;f<4;f+=2) {
+        if (!SGTacticalTrait(f,ABILITY_ICE_SCALES)) return PARTY_SIZE;
+        enum Type ft[3];GetBattlerTypes(f,FALSE,ft);
+        u32 support=SG331SpreadLow(h,f,spread)/2;
+        u32 attack=SGTacticalDamageRange(a,f,hit,at,ft).high;
+        if (!support || !attack || attack+support+8>=gBattleMons[f].hp
+            || SGTacticalEffectiveSpeed(a)<=SGTacticalEffectiveSpeed(f)) return PARTY_SIZE;
+        progress[f]=support;
+        for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalEnemyMoveAvailable(f,j)) {
+            enum Move m=gBattleMons[f].moves[j];u32 pw=GetMovePower(m);
+            if (!pw || !SG326Plain(f,m,FALSE) || GetMoveType(m)!=TYPE_WATER
+                || !IsBattleMoveSpecial(m) || GetMoveAccuracy(m)!=100
+                || SGTacticalMovePower(f,a,m)!=pw || SGTacticalMovePower(f,h,m)!=pw) return PARTY_SIZE;
+            bound[f]=max(bound[f],pw);
+        }
+        if (!bound[f]) return PARTY_SIZE;
+        pressure+=SG346WaterCost(f,bound[f],SGTacticalStat(h,STAT_SPDEF),ht);
+        allyThreat=max(allyThreat,SG346WaterCost(f,bound[f],SGTacticalStat(a,STAT_SPDEF),at));
+    }
+    if (pressure<gBattleMons[h].hp || allyThreat>=gBattleMons[a].hp) return PARTY_SIZE;
+    for (u32 slot=0;slot<PARTY_SIZE;slot++) {
+        if (slot==gBattlerPartyIndexes[0] || slot==gBattlerPartyIndexes[2]) continue;
+        struct Pokemon *mon=&gPlayerParty[slot];u32 sp=GetMonData(mon,MON_DATA_SPECIES);
+        if (!sp || sp>=NUM_SPECIES || GetMonData(mon,MON_DATA_IS_EGG) || GetMonData(mon,MON_DATA_STATUS)
+            || GetMonData(mon,MON_DATA_HELD_ITEM) || GetMonData(mon,MON_DATA_HELD_ITEM_TWO)
+            || !SG346Quiet(GetMonAbility(mon))) continue;
+        u32 hp=GetMonData(mon,MON_DATA_HP),lv=GetMonData(mon,MON_DATA_LEVEL);
+        if (!hp || hp!=GetMonData(mon,MON_DATA_MAX_HP)) continue;
+        for (u32 k=1;k<=MAX_MON_INNATES;k++)
+            if (IsInnateUnlockedByLevel(k,lv) && !SG346Quiet(GetSpeciesInnate(sp,k))) return PARTY_SIZE;
+        enum Type types[3]={GetSpeciesType(sp,0),GetSpeciesType(sp,1),TYPE_MYSTERY};
+        u32 entry=0,cost=0;enum Move reserve=MOVE_NONE;
+        if (!SG135EntryCost(mon,types,&entry) || entry || SGTacticalTypeModifier(TYPE_WATER,types)>2048) continue;
+        for (u32 j=0;j<MAX_MON_MOVES;j++) if (GetMonData(mon,MON_DATA_PP1+j)) {
+            enum Move m=GetMonData(mon,MON_DATA_MOVE1+j);
+            if (reserve || !SG129Plain(m) || GetMoveType(m)!=TYPE_GRASS || !IsBattleMoveSpecial(m)
+                || GetMovePriority(m) || MoveMakesContact(m) || GetMoveAdditionalEffectCount(m)
+                || !SG133StableReserveType(mon,m) || GetMoveAccuracy(m) || GetMonData(mon,MON_DATA_PP1+j)<3)
+                return PARTY_SIZE;
+            reserve=m;
+        }
+        if (!reserve) continue;
+        for (u32 f=1;f<4;f+=2) {
+            cost+=SG346WaterCost(f,bound[f],GetMonData(mon,MON_DATA_SPDEF),types);
+            if (SG320ReserveHit(mon,types,f,reserve)/2<=progress[f]+2) return PARTY_SIZE;
+        }
+        if (2*cost<hp) return slot;
+    }
+    return PARTY_SIZE;
+}
+
 static u32 SG276Reserve(enum BattlerId b)
 {
     u32 slot=SG129Reserve(b);if (slot<PARTY_SIZE) return slot;
@@ -35138,6 +35212,7 @@
     slot=SG325DarkReserve(b);if (slot<PARTY_SIZE) return slot;
     slot=SG346Cover(b,FALSE);if (slot<PARTY_SIZE) return slot;
     slot=SG352FastCover(b);if (slot<PARTY_SIZE) return slot;
+    slot=SG8PartnerPivot(b);if (slot<PARTY_SIZE) return slot;
     slot=SG346Cover(b,TRUE);return slot<PARTY_SIZE?slot:SGOpeningPairCover(b);
 }
 
```

## s8 (not integrated)

```diff
--- a/battle_util.c
+++ b/battle_util.c
@@ -19167,7 +19167,27 @@
                             enum Move m=gBattleMons[battler^2].moves[j];
                             spread=max(spread,SGTacticalDamageRange(battler^2,bestTarget,m,at,ft).high);
                         }
-                        if (spread && peak+spread+4<gBattleMons[bestTarget].hp) bestTarget^=2;
+                        /* If two drains plus one spread can remove the exposed
+                         * attacker before it answers on turn two, prefer that
+                         * focus when the wall cannot be taken out as quickly. */
+                        bool32 exposedFinish=FALSE;
+                        if (!CountUsablePartyMons(0)
+                            && SGTacticalEffectiveSpeed(battler)>SGTacticalEffectiveSpeed(bestTarget)
+                            && SGTacticalEffectiveSpeed(battler)>SGTacticalEffectiveSpeed(bestTarget^2)) {
+                            enum Type wt[3]; GetBattlerTypes(bestTarget^2,FALSE,wt);
+                            u32 low=SGTacticalDamageRange(battler,bestTarget,info->moves[i],ht,ft).low;
+                            u32 highWall=SGTacticalDamageRange(battler,bestTarget^2,info->moves[i],ht,wt).high;
+                            u32 spreadLow=0,spreadWall=0;
+                            for (u32 j=0;j<MAX_MON_MOVES;j++) if (SGTacticalMovePPAvailable(battler^2,j)) {
+                                enum Move m=gBattleMons[battler^2].moves[j];
+                                if (!SG331PlainSpread(battler^2,m)) continue;
+                                spreadLow=max(spreadLow,SGTacticalDamageRange(battler^2,bestTarget,m,at,ft).low);
+                                spreadWall=max(spreadWall,SGTacticalDamageRange(battler^2,bestTarget^2,m,at,wt).high);
+                            }
+                            exposedFinish=low && spreadLow && 2*low+spreadLow>=gBattleMons[bestTarget].hp
+                                && 2*highWall+spreadWall<gBattleMons[bestTarget^2].hp;
+                        }
+                        if (spread && peak+spread+4<gBattleMons[bestTarget].hp && !exposedFinish) bestTarget^=2;
                     }
                     bestSlot=i;break;
                 }
```
