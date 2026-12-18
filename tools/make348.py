"""Extend the last-foe withdrawal only when both allies cover a third full round."""
import hashlib, sys
from pathlib import Path
parent, output = map(Path, sys.argv[1:])
assert hashlib.sha256(parent.read_bytes()).hexdigest() == '2d3a51f43c002ff0935a8411ccebd01e266d933d6cdc1a38d0183bd2fd5cff63'
source = parent.read_text()
old = 'if (damage<=2 || damage-2+low[f]+(lastFoe?low[f]:0)<gBattleMons[f].hp) return PARTY_SIZE;'
new = '''if (damage<=2) return PARTY_SIZE;
            u32 damageFloor=damage-2;
            u32 finishFloor=damageFloor+low[f]+(lastFoe?low[f]:0);
            if (finishFloor<gBattleMons[f].hp) {
                /* One partner attack on entry, then two joint attacks.
                 * Charge full critical exposure before every attack. */
                if (!lastFoe || 3*cost>=gBattleMons[a].hp || 3*spent>=hp
                    || finishFloor+damageFloor+low[f]<gBattleMons[f].hp) return PARTY_SIZE;
            }'''
assert source.count(old)==1
output.write_text(source.replace(old,new))
