set -eu
patch -s -o battle_util.c ../combined/battle_util.c < ../milestone3.patch
echo 'f3d1a29d49824d49bb0c859940a39925db94bebcd3599c592b78e5c153a4381a  battle_util.c' | sha256sum -c -
python ../base/rebuild.py candidate --source battle_util.c --kind lab
python repin.py
python ../p353/pin.py ../p353 candidate preflight341.py
python -B opening_audit.py candidate/lab/host/tactical_audit32.py
touch observer.ready
