#!/bin/bash
set -e
cd /mnt/data/healer58/host
exec 3<>cmd
SG_PATCH58_HEALER_SETUP_AUTHORIZED=yes TEST_ROM="$PWD/test.gba" TEST_SAVE="$PWD/test.sav" LD_PRELOAD="$PWD/healer_bridge.so" timeout 850 ./mgba-rom-test -l 0 "$PWD/test.gba" <&3 >setup.log 2>setup.err
