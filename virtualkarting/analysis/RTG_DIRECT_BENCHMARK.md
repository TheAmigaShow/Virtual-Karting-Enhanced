# Direct bitmap versus R6 milestone

R6 milestone vs direct bitmap prototype; same AROS20261211 ROM/driver, FS-UAE68030. Two reversed-order runs,3 tracks,16 frames/case,384frames/build/resolution. Native CGX path; P96 validated only with API mocks. Rendering includes lock/unlock in direct mode. Presentation includes flip, safe/display-message wait and palette refresh. Milestone extra WaitTOF reported separately; direct skips redundant WaitTOF. Startup/audio/simulation excluded. Results are not hardware/WinUAE FPS.

| Mode | View | Samples | R6 render/present/pace ms | Direct render/present/pace ms | R6 total ms | Direct total ms |
|---|---|---|---:|---:|---:|---:|
|320x200|cockpit|1x1|5.17 / 15.03 / 8.17|5.35 / 14.66 / 0.01|28.37|20.02|
|320x200|cockpit|2x2|2.97 / 14.96 / 3.34|2.99 / 17.02 / 0.01|21.28|20.03|
|320x200|overhead|1x1|12.88 / 15.99 / 11.81|12.49 / 9.01 / 0.01|40.68|21.51|
|320x200|overhead|2x2|4.31 / 15.29 / 4.81|4.38 / 15.64 / 0.01|24.40|20.03|
|320x256|cockpit|1x1|9.79 / 19.66 / 11.02|9.29 / 10.73 / 0.01|40.47|20.03|
|320x256|cockpit|2x2|4.58 / 19.25 / 16.22|4.45 / 15.58 / 0.01|40.05|20.04|
|320x256|overhead|1x1|12.07 / 19.37 / 9.03|11.96 / 8.91 / 0.01|40.48|20.87|
|320x256|overhead|2x2|7.06 / 19.48 / 13.52|7.25 / 12.76 / 0.01|40.05|20.02|
