PY := .venv/bin/python
VASM := toolchain/vasm/vasmm68k_mot
ASMFLAGS := -quiet -m68030 -Fhunkexe -kick1hunks
.DEFAULT_GOAL := prototypes

prototype/sky_direct.s: tools/build_sky_port.py analysis/unpacked.hunk00.bin
	$(PY) tools/build_sky_port.py

build/sky_direct.hunk: prototype/sky_direct.s
	$(VASM) $(ASMFLAGS) -o $@ $<

.PHONY: verify-sky-direct
verify-sky-direct: build/sky_direct.hunk
	$(PY) tools/verify_sky_direct.py

.PHONY: prototypes verify
prototypes: build/c2p_harness.hunk build/span1x1.hunk build/row1x1.hunk build/scaler1x1.hunk build/rtg_pixels.so

build/c2p_harness.hunk: prototype/c2p_harness.s vendor/kalms-c2p/normal/c2p1x1_8_c5_030.s prototype/include/lvo/exec_lib.i
	mkdir -p build
	$(VASM) $(ASMFLAGS) -Iprototype/include -Ivendor/kalms-c2p -o $@ $<

build/span1x1.hunk: prototype/span1x1.s
	mkdir -p build
	$(VASM) $(ASMFLAGS) -o $@ $<

build/rtg_pixels.so: prototype/rtg_pixels.c
	mkdir -p build
	gcc -std=c99 -Wall -Wextra -Werror -O2 -fPIC -shared -o $@ $<

verify: prototypes
	$(PY) tools/verify_unpack.py
	$(PY) tools/verify_scanline.py
	$(PY) tools/trace_display.py
	$(PY) tools/decode_tracks.py
	$(PY) tools/inspect_colors.py
	$(PY) tools/verify_c2p.py
	$(PY) tools/verify_span1x1.py
	$(PY) tools/verify_row1x1.py
	$(PY) tools/verify_scaler.py
	$(PY) tools/verify_rtg_pixels.py

build/AROS-C2P-Test: prototype/aros_c2p_test.s vendor/kalms-c2p/normal/c2p1x1_8_c5_030.s
	$(VASM) $(ASMFLAGS) -Iprototype/include -Ivendor/kalms-c2p -o $@ $<

.PHONY: verify-aros
verify-aros: build/AROS-C2P-Test
	$(PY) tools/run_aros_c2p.py

.PHONY: prepare-aga-display
prepare-aga-display:
	$(PY) tools/prepare_aga_display.py

build/AROS-AGA-Copper: prototype/aros_aga_copper.s prepare-aga-display
	$(VASM) $(ASMFLAGS) -Iprototype/include -Ivendor/kalms-c2p -o $@ $<

build/row1x1.hunk: prototype/row1x1.s
	$(VASM) $(ASMFLAGS) -o $@ $<


build/VK-1x1-Preview: prototype/vk_1x1_preview.s prototype/preview_input.s prototype/row1x1.s prototype/span1x1.s prepare-aga-display
	$(VASM) $(ASMFLAGS) -Iprototype/include -Ivendor/kalms-c2p -o $@ $<

prototype/scaler1x1.s: tools/build_scaler_port.py analysis/unpacked.hunk00.bin analysis/unpacked.json
	$(PY) tools/build_scaler_port.py

build/scaler1x1.hunk: prototype/scaler1x1.s
	$(VASM) $(ASMFLAGS) -o $@ $<

build/VK-Diagnostic-Launcher: prototype/vk_diagnostic_launcher.s
	$(VASM) $(ASMFLAGS) -o $@ $<

.PHONY: verify-integration
verify-integration: build/scaler1x1.hunk build/VK-Diagnostic-Launcher
	$(PY) tools/trace_frame.py --snapshot emulation/runtime/race-memory.bin --prefix race-
	$(PY) tools/verify_race_scaler.py
	$(PY) tools/verify_diagnostic_launcher.py

build/cockpit_composite.hunk: prototype/cockpit_composite.s
	$(VASM) $(ASMFLAGS) -o $@ $<

.PHONY: verify-cockpit
verify-cockpit: build/cockpit_composite.hunk build/c2p_harness.hunk
	$(PY) tools/verify_cockpit_composite.py
	$(PY) tools/verify_c2p.py --frame build/cockpit-composited.chunky

build/cockpit_live.hunk: prototype/cockpit_live.s prototype/cockpit_composite.s
	$(VASM) $(ASMFLAGS) -Iprototype -o $@ $<

.PHONY: verify-cockpit-live
verify-cockpit-live: build/cockpit_live.hunk
	$(PY) tools/verify_cockpit_live.py

build/hud_composite.hunk: prototype/hud_composite.s prototype/hud_sprite2.s prototype/cockpit_composite.s
	$(VASM) $(ASMFLAGS) -Iprototype -o $@ $<

build/VK-Display-Integration: prototype/vk_display_integration.s prototype/hud_composite.s prototype/hud_sprite2.s prototype/cockpit_composite.s prototype/preview_input.s build/integration-background.bin build/integration-frames.bin build/integration-palette.copper
	$(VASM) $(ASMFLAGS) -Iprototype -Iprototype/include -Ivendor/kalms-c2p -o $@ $<

.PHONY: verify-hud-integration
verify-hud-integration: build/hud_composite.hunk build/cockpit_composite.hunk
	$(PY) tools/verify_hud_integration.py

build/race_frame1x1.hunk: prototype/race_frame1x1.s prototype/scaler1x1.s prototype/row1x1.s prototype/span1x1.s prototype/hud_composite.s prototype/hud_sprite2.s prototype/cockpit_composite.s
	$(VASM) $(ASMFLAGS) -Iprototype -o $@ $<

.PHONY: verify-race-frame
verify-race-frame: build/race_frame1x1.hunk
	$(PY) tools/trace_race_ticks.py --compose

build/VK-Race-Replay: prototype/vk_race_replay.s prototype/scaler1x1.s build/race-object-images.bin prototype/vk_display_integration.s prototype/race_replay_adapter.s prototype/race_frame1x1.s prototype/row1x1.s prototype/span1x1.s prototype/hud_composite.s prototype/hud_sprite2.s prototype/cockpit_composite.s prototype/preview_input.s build/race-records.bin build/race-layout.i build/race-texture.bin build/race-trig.bin
	$(VASM) $(ASMFLAGS) -Iprototype -Iprototype/include -Ivendor/kalms-c2p -o $@ $<

build/driving_input.hunk: prototype/driving_input.s
	$(VASM) $(ASMFLAGS) -o $@ $<

build/live_tick_bridge.hunk: prototype/live_tick_bridge.s
	$(VASM) $(ASMFLAGS) -o $@ $<

.PHONY: verify-live-input
verify-live-input: build/driving_input.hunk build/live_tick_bridge.hunk
	$(PY) tools/verify_live_input.py

build/VK-Live-AGA: prototype/vk_live_aga.s prototype/vk_display_integration.s prototype/live_race_adapter.s prototype/live_tick_bridge.s prototype/live_clock.s prototype/live_sky.s prototype/sky_direct.s prototype/live_affine.s prototype/affine1x1.s prototype/driving_input.s prototype/preview_input.s prototype/race_frame1x1.s prototype/scaler1x1.s build/live_snapshot.i
	$(VASM) $(ASMFLAGS) -Iprototype -Iprototype/include -Ivendor/kalms-c2p -o $@ $<

build/VK-Live-RTG: prototype/vk_live_rtg.s prototype/live_race_adapter.s prototype/live_tick_bridge.s prototype/live_clock.s prototype/live_sky.s prototype/sky_direct.s prototype/live_affine.s prototype/affine1x1.s prototype/driving_input.s prototype/preview_input.s prototype/race_frame1x1.s prototype/scaler1x1.s build/live_snapshot.i build/rtg-palette32.bin
	$(VASM) $(ASMFLAGS) -Iprototype -o $@ $<

.PHONY: prepare-live-snapshot
prepare-live-snapshot:
	$(PY) tools/build_live_snapshot.py

build/live_clock.hunk: prototype/live_clock.s
	$(VASM) $(ASMFLAGS) -o $@ $<


build/affine1x1.hunk: prototype/affine1x1.s
	$(VASM) $(ASMFLAGS) -o $@ $<

.PHONY: verify-affine
verify-affine: build/affine1x1.hunk
	$(PY) tools/verify_affine1x1.py

.PHONY: verify-live-affine
verify-live-affine: build/VK-Live-AGA build/VK-Live-RTG
	$(PY) tools/verify_live_affine.py


build/VK-Flyover-AGA: prototype/vk_live_aga.s prototype/vk_display_integration.s prototype/live_flyover.s prototype/live_race_adapter.s prototype/race_frame1x1.s prototype/affine1x1.s prototype/live_affine.s build/live_snapshot.i
	$(VASM) $(ASMFLAGS) -DSTARTUP_FLYOVER=1 -Iprototype -Iprototype/include -Ivendor/kalms-c2p -o $@ $<

build/VK-Flyover-RTG: prototype/vk_live_rtg.s prototype/live_flyover.s prototype/live_race_adapter.s prototype/race_frame1x1.s prototype/affine1x1.s prototype/live_affine.s build/live_snapshot.i
	$(VASM) $(ASMFLAGS) -DSTARTUP_FLYOVER=1 -Iprototype -o $@ $<

.PHONY: verify-flyover-transition
verify-flyover-transition: build/VK-Flyover-AGA build/VK-Flyover-RTG
	$(PY) tools/verify_flyover_transition.py
