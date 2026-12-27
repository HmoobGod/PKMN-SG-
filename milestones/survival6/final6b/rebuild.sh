set -eu
patch -s -o battle_util.c ../final5/battle_util.c < ../milestone6b.patch
echo '96e9f0e9b63216dee2aa6273548042180ad0183dc4737d90d2959d1365d1f61a  battle_util.c' | sha256sum -c -
python ../base/rebuild.py candidate --source battle_util.c --kind lab
python repin.py
python ../p353/pin.py ../p353 candidate preflight341.py
python opening_audit.py candidate/lab/host/tactical_audit32.py
python observer.py
touch observer.ready
