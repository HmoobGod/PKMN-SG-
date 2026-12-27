set -eu
patch -s -o battle_util.c ../final4/battle_util.c < ../milestone5.patch
echo '872043f0031c60c287a521d6c0ec004a78ebd83363342d7cd07418ad9e48de59  battle_util.c' | sha256sum -c -
python ../base/rebuild.py candidate --source battle_util.c --kind lab
python repin.py
python ../p353/pin.py ../p353 candidate preflight341.py
python opening_audit.py candidate/lab/host/tactical_audit32.py
python observer.py
touch observer.ready
