# RTG object path: before/after

frozen three tracks, both views,1x1/2x2,16 frames/case, two reverse-order repetitions; same64MB motherboard RAM headroom for both builds/modes. Capture copies outside timing; object group includes two ReadEClock calls. Native CGX direct bitmap path, requester bypassed. Not WinUAE or physical68030 FPS.

|Mode|Sampling|Objects before|Objects after|Change|Render before|Render after|Frame before|Frame after|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|320x256|1x1|0.38ms|0.35ms|9.4% lower|9.50ms|9.43ms|20.22ms|20.01ms|
|320x256|2x2|0.21ms|0.17ms|18.3% lower|4.86ms|4.59ms|20.23ms|20.01ms|
|1280x720|1x1|5.11ms|2.15ms|58.0% lower|97.53ms|95.97ms|110.78ms|107.03ms|
|1280x720|2x2|1.76ms|0.96ms|45.5% lower|43.51ms|43.78ms|60.10ms|60.41ms|
|1920x1080|1x1|11.40ms|4.72ms|58.6% lower|221.66ms|216.22ms|234.32ms|229.54ms|
|1920x1080|2x2|3.70ms|1.99ms|46.2% lower|99.60ms|98.95ms|111.03ms|112.48ms|

All captured scenes match the accepted milestone exactly; simulation traces match. This measures one frozen camera per track and both views, not a full-race performance distribution. Lower-resolution differences may be emulator noise because those modes already had the faster object path. Object time is a subset of render time. Present and pacing waits are included only in frame totals.

At1080p1x1, whole-frame time improved about2.0%. At1080p2x2, it increased about
1.3% despite lower object and renderer time: no overall2x2 frame improvement is
established. Object savings are reliable across both repeats; overall timings
remain sensitive to presentation waits and emulator/host variation. These
absolute rates are not predictions for the user's WinUAE configuration.
