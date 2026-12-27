set -eu
patch -s -o battle_util.c ../final6b/battle_util.c < ../milestone7.patch
echo 'a7938cf2cd1f0986917aa6f35f3ac9a82ee4e3c02ccad196585b62d70fc3c72c  battle_util.c' | sha256sum -c -
python ../base/rebuild.py candidate --source battle_util.c --kind lab
python repin.py
python ../p353/pin.py ../p353 candidate preflight341.py
python opening_audit.py candidate/lab/host/tactical_audit32.py
python observer.py
touch observer.ready
