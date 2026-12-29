# CNC-Controller

Work-in-progress dedicated CNC control appliance for a Shapeoko-class GRBL machine, using a Raspberry Pi Zero 2 W, Raspberry Pi OS Lite, a 1024×600 HDMI touchscreen, CNCjs backend, and native Python interface.

## Development checkpoint — 2026-12-29

- CNCjs 1.14.2 runs on Node.js v24.24.0.
- A development-only GRBL simulator and virtual serial bridge work with CNCjs.
- CNCjs HTTP API connectivity was tested.
- A Node.js planned-toolpath generator (`gcode-toolpath@3.0.0`) and native planned/live path viewer were prototyped.
- A test job of approximately 86,000 lines generated a planned path in approximately 7.3 seconds on the prototype system.
- Touchscreen and touch input were tested. Independent screen power resolved flicker.
- A temporary startup launcher exists; automated boot startup and real-machine validation remain future work.

## Architecture

```text
Native touchscreen UI <--> CNCjs <--> GRBL controller
                            |
                    development simulator
```

The intended production UI is a dark industrial touchscreen with machine/work coordinates, planned/live toolpath visualization, ZERO XY, GO TO XY ZERO, and HOME MACHINE actions. Physical jog controls, enable/hold controls and feed override are planned. Machine motion actions and physical safety features are not yet validated on a real machine.

## Source backup status

This documentation checkpoint records the current development state. The exact tested custom source files remain on the prototype Pi and must be exported, reviewed, and added separately.

Expected custom source inventory:

- `cncjs_api.py` — backend API prototype
- `cnc-plan-test.py` — planned/live path viewer
- `cnc-ui-tools/generate-path.js` — toolpath generation
- `start-cnc.sh` — temporary launcher
- Earlier display test and dependency manifests, if present

Generated toolpaths, private configuration, credentials, private job files and dependency trees are not repository source. Simulator files should be included only as permitted by upstream licensing.
