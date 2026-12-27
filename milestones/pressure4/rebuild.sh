set -eu
patch -s -o battle_util.c ../final3/battle_util.c < ../milestone4.patch
echo '5f3c1d159f800694dfa3d8940f51e877107a345342f1a2e2f0ad60dfccde3a4e  battle_util.c' | sha256sum -c -
python ../base/rebuild.py candidate --source battle_util.c --kind lab
python repin.py
python ../p353/pin.py ../p353 candidate preflight341.py
python opening_audit.py candidate/lab/host/tactical_audit32.py
python observer.py
touch observer.ready
