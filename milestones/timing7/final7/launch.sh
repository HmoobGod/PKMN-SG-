set -eu
bash rebuild.sh >build.log 2>&1
python -B manual.py
python -B override354.py manual_case.json override --save ../sg213/fixtures/disposable142.sav >manual.log
python -B verify_manual341.py >manual.json
python -B compare7.py >verify.log 2>&1 & audit=$!
python -B ../link7.py >../link7.log 2>&1 & prod=$!
python -B ../extra6.py . >extra.log 2>extra.err & probes=$!
python -B screen.py . >runs
wait $audit
wait $prod
wait $probes
python -B test_sustain.py >sustain.log
python -B test_auditor.py >physical.log
python -B test_grass.py >grass.log
