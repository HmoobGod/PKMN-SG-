/* Disposable test-only initializer. NEVER compile into a playable release. */
struct SGLabMon { u32 species, level, abilitySlot, item, hpPercent, status, moves[4]; };
struct SGLabScenario { u32 magic, seed, trainer, doubles, players, enemies; struct SGLabMon player[6], enemy[6]; };
_Static_assert(sizeof(struct SGLabScenario) == 504, "lab config ABI");
const struct SGLabScenario gSGLabScenario __attribute__((used)) = {
    .magic = 0x53474C42, .seed = 124, .trainer = TRAINER_JAKE, .doubles = 1, .players = 2, .enemies = 2,
    .player = {{SPECIES_TOGEKISS, 70, 0, ITEM_NONE, 100, 0, {MOVE_HEAL_PULSE, MOVE_AIR_SLASH, MOVE_THUNDER_WAVE, MOVE_PROTECT}},
               {SPECIES_CORVIKNIGHT, 70, 0, ITEM_NONE, 35, 0, {MOVE_ROOST, MOVE_TACKLE, MOVE_REFLECT, MOVE_PROTECT}}},
    .enemy = {{SPECIES_SNORLAX, 60, 0, ITEM_NONE, 100, 0, {MOVE_TACKLE, MOVE_NONE, MOVE_NONE, MOVE_NONE}},
              {SPECIES_MAGIKARP, 50, 0, ITEM_NONE, 100, 0, {MOVE_TACKLE, MOVE_NONE, MOVE_NONE, MOVE_NONE}}},
};
#define LAB ((const volatile struct SGLabScenario *)&gSGLabScenario)
static bool32 SGLabValidMon(const volatile struct SGLabMon *m)
{
    if (!m->species || m->species >= NUM_SPECIES || !m->level || m->level > 100 || m->abilitySlot >= ARRAY_COUNT(gSpeciesInfo[0].abilities)
        || !gSpeciesInfo[m->species].abilities[m->abilitySlot] || m->item >= ITEMS_COUNT || !m->hpPercent || m->hpPercent > 100
        || (m->status && (m->status & ~STATUS1_ANY)) || !m->moves[0]) return FALSE;
    for (u32 i=0; i<4; ++i) if (m->moves[i] >= MOVES_COUNT) return FALSE;
    return TRUE;
}
static bool32 SGLabValid(void)
{
    if (LAB->magic != 0x53474C42 || LAB->doubles > 1 || LAB->trainer == 0 || LAB->trainer >= TRAINERS_COUNT
        || LAB->players < 1+LAB->doubles || LAB->players > 6 || LAB->enemies < 1+LAB->doubles || LAB->enemies > 6) return FALSE;
    for (u32 i=0;i<LAB->players;i++) if (!SGLabValidMon(&LAB->player[i])) return FALSE;
    for (u32 i=0;i<LAB->enemies;i++) if (!SGLabValidMon(&LAB->enemy[i])) return FALSE;
    return TRUE;
}
static void SGLabMakeMon(struct Pokemon *mon, const volatile struct SGLabMon *m, u32 index)
{
    CreateMonWithIVs(mon, m->species, m->level, 0x12345600 + index*25, OTID_STRUCT_PRESET(0x89abcdef), 31);
    u32 value = m->abilitySlot;
    SetMonData(mon, MON_DATA_ABILITY_NUM, &value);
    value = m->item;
    SetMonData(mon, MON_DATA_HELD_ITEM, &value);
    for (u32 i=0;i<4;i++) SetMonMoveSlot(mon, m->moves[i], i);
    CalculateMonStats(mon);
    value = (mon->maxHP * m->hpPercent)/100;
    if (!value) value=1;
    SetMonData(mon, MON_DATA_HP, &value);
    value = m->status;
    SetMonData(mon, MON_DATA_STATUS, &value);
}
static void SGLabMakeParty(bool32 player)
{
    struct Pokemon *party = player ? gPlayerParty : gEnemyParty;
    u32 count = player ? LAB->players : LAB->enemies;
    const volatile struct SGLabMon *spec = player ? LAB->player : LAB->enemy;
    if (player) ZeroPlayerPartyMons(); else ZeroEnemyPartyMons();
    for (u32 i=0;i<count;i++) SGLabMakeMon(&party[i], &spec[i], i+(player?0:6));
    if (player) CalculatePlayerPartyCount(); else CalculateEnemyPartyCount();
}
/* Triggered only by an explicit A press at the pinned disposable starting map. */
bool32 SGLabStart(void)
{
    if (!SGLabValid() || gMain.inBattle || gSaveBlock1Ptr == NULL || gSaveBlock2Ptr == NULL
        || gSaveBlock1Ptr->location.mapGroup != 24 || gSaveBlock1Ptr->location.mapNum != 53) return FALSE;
    SeedRng(LAB->seed); SeedRng2(LAB->seed ^ 0x12345678);
    SGLabMakeParty(TRUE);
    memset(&gTrainerBattleParameter, 0, sizeof(gTrainerBattleParameter));
    TRAINER_BATTLE_PARAM.opponentA = LAB->trainer;
    TRAINER_BATTLE_PARAM.opponentB = 0xffff;
    TRAINER_BATTLE_PARAM.isDoubleBattle = LAB->doubles;
    gBattleTypeFlags = BATTLE_TYPE_TRAINER | (LAB->doubles ? BATTLE_TYPE_DOUBLE : 0);
    gIsDebugBattle = FALSE;
    gBattleEnvironment = BattleSetup_GetEnvironmentId();
    BattleSetup_StartTrainerBattle_Debug();
    return TRUE;
}
/* Only replace enemy initialization for this test entrance. The ordinary native
 * battle controller, move legality, PP, enemy AI, damage and receipts stay intact. */
static bool32 SGLabEnemy(void)
{
    if (!SGLabValid() || gSaveBlock1Ptr == NULL || gSaveBlock1Ptr->location.mapGroup != 24
        || gSaveBlock1Ptr->location.mapNum != 53 || TRAINER_BATTLE_PARAM.opponentA != LAB->trainer
        || !(gBattleTypeFlags & BATTLE_TYPE_TRAINER)) return FALSE;
    SeedRng(LAB->seed ^ 0xabcdef01); SeedRng2(LAB->seed ^ 0x10304050);
    SGLabMakeParty(FALSE);
    return TRUE;
}
