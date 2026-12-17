set -eu
v=../virtualkarting
$v/toolchain/vasm/vasmm68k_mot -quiet -DSTARTUP_FLYOVER=1 -DRTGV_NATIVE_TEST=1 -m68030 -Fhunkexe -kick1hunks -Inative -I$v/prototype/include -I$v/prototype -I$v/vendor/kalms-c2p -o build/VK2-HI native/RTG.s
