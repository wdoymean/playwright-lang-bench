Environment: {"platform": "Linux-5.15.146.1-microsoft-standard-WSL2-x86_64-with-glibc2.39", "cpu": "x86_64", "node": "v26.13.1", "python": "3.12.3", "java": "openjdk version \"21.0.13.1\" 2026-11-17", "started": "2026-12-02 02:57:44", "cpus": 16, "finished": "2026-12-02 03:28:22"}

## Startup, wall time of the process, ms (median, min-max)

- node: 530 (510-555)
- python-sync: 596 (587-827)
- python-async: 590 (579-791)
- java: 1580 (1560-1614)
- java-skip-install: 1273 (1229-1483)
- java-skip-install-system-node: 771 (737-1059)

## Scenarios, ms: warm median (cold median)

| scenario | node | python-sync | python-async | java |
|---|---|---|---|---|
| launch | 70 (74) | 71 (71) | 69 (73) | 71 (74) |
| context | 896 (920) | 944 (957) | 928 (1013) | 921 (953) |
| evaluate | 556 (579) | 814 (843) | 773 (800) | 672 (781) |
| locator | 764 (903) | 923 (1011) | 883 (999) | 843 (960) |
| form | 4183 (4305) | 4236 (4222) | 4242 (4271) | 4199 (4253) |
| table | 142 (189) | 224 (270) | 223 (260) | 118 (175) |
| screenshot | 13791 (13737) | 14000 (14081) | 14051 (14027) | 14187 (14271) |

## Suite of 40 tests through the native runner, wall time ms (median, min-max)

- workers=1 node: 7464 (7290-7577)
- workers=1 python: 6893 (6726-6909)
- workers=1 java: 9710 (9622-9830)
- workers=4 node: 3783 (3489-4145)
- workers=4 python: 3680 (3438-3850)
- workers=4 java: 5912 (5702-6414)
- maven `-o -q validate` alone: 981 (966-1109)
