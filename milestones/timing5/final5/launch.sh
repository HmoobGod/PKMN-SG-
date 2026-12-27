set -eu
bash rebuild.sh >build.log 2>&1
python -B manual.py
python -B override354.py manual_case.json override --save ../sg213/fixtures/disposable142.sav >manual.log
python -B verify_manual341.py >manual.json
python -B compare5.py >verify.log 2>&1 & audit=$!
python -B ../link5.py >../link5.log 2>&1 & prod=$!
(python -B ../probes5/check.py >../probes5/runs && python -B ../probes5/verify.py >../probes5/verdict) & probes=$!
python -B screen.py . >runs
wait $audit
wait $prod
wait $probes
python -B test_sustain.py >sustain.log
python -B test_auditor.py >physical.log
