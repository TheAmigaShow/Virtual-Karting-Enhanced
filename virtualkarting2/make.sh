set -eu
v=../virtualkarting
$v/.venv/bin/python menu_decode.py
python3 menu_gen.py
python3 save_gen.py
python3 mip_gen.py
$v/.venv/bin/python sound_gen.py
$v/.venv/bin/python track_gen.py
$v/.venv/bin/python native_gen.py
python3 viewport_gen.py
python3 rtg_tune.py native
python3 aga_tune.py
for mode in AGA RTG; do
 flags=""
 if [ "$mode" = AGA ]; then flags="-DAGA_DIRECT_LOW=1 -DVK2_SKY_PAIR=1 -DVK2_LOW_BFEXT=1"; fi
 $v/toolchain/vasm/vasmm68k_mot -quiet $flags -DSTARTUP_FLYOVER=1 -m68030 -Fhunkexe -kick1hunks -Inative -I$v/prototype/include -I$v/prototype -I$v/vendor/kalms-c2p -o build/VK2-$mode native/$mode.s
done
