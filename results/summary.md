Environment: {"platform": "Windows-10-10.0.26200-SP0", "cpu": "AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD", "node": "v24.12.0", "python": "3.11.9", "java": "openjdk version \"21\" 2023-09-19", "started": "2026-11-29 16:34:27", "finished": "2026-11-29 17:00:30"}

## Startup, wall time of the process, ms (median, min-max)

- node: 1095 (718-1205)
- python-sync: 1236 (860-1304)
- python-async: 1217 (818-1321)
- java: 3411 (3280-3719)
- java-skip-install: 3122 (2977-3225)
- java-skip-install-system-node: 1390 (1074-1563)

## Scenarios, ms: warm median (cold median)

| scenario | node | python-sync | python-async | java |
|---|---|---|---|---|
| launch | 166 (608) | 162 (615) | 162 (609) | 160 (577) |
| context | 1274 (1353) | 1300 (1319) | 1290 (1275) | 1286 (1356) |
| evaluate | 548 (560) | 669 (692) | 631 (704) | 517 (584) |
| locator | 793 (956) | 787 (855) | 780 (877) | 781 (819) |
| form | 4280 (4280) | 4185 (4155) | 4167 (4166) | 3965 (4149) |
| table | 125 (174) | 186 (225) | 193 (227) | 93 (137) |
| screenshot | 9215 (9191) | 9278 (9245) | 9241 (9221) | 9374 (9742) |

## Suite of 40 tests through the native runner, wall time ms (median, min-max)

- workers=1 node: 13551 (10608-13885)
- workers=1 python: 9778 (9222-12291)
- workers=1 java: 17600 (16247-18360)
- workers=4 node: 7450 (6825-7717)
- workers=4 python: 8851 (8289-9918)
- workers=4 java: 14391 (13217-16540)
- maven `-o -q validate` alone: 2284 (2258-2286)
