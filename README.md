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

The four original custom source files have been archived from the working prototype Pi and committed unchanged:

- `cncjs_api.py` — backend HTTP API prototype (sign-in, controllers, G-code)
- `cnc-plan-test.py` — fullscreen Tkinter/Pillow planned/live path viewer
- `cnc-ui-tools/generate-path.js` — toolpath generation from the loaded CNCjs program
- `start-cnc.sh` — temporary tmux and display launcher

The launcher still refers to the earlier `cnc-display-test.py`, which was not included in the source archive. The external simulator checkout and Node dependency manifests were also not included. Install the previously tested generator dependency with `npm install --prefix ~/cnc-ui-tools gcode-toolpath@3.0.0`. The viewer requires Tkinter, Pillow and ImageTk. The generator and viewer use `~/planned-toolpath.json`; generate it after loading a program into CNCjs. The viewer polls HTTP status at 250 ms and renders updates at 100 ms, with arc interpolation and a 4,000-point live history. Position readout is work coordinates converted to millimeters.

All four scripts passed syntax checks after import; the current hardware and simulator behavior is based on the prior Pi testing, not a new end-to-end test from this repository.

## Development workflow

GitHub is the source of truth for all project code. Commit each coherent change with a descriptive message, preserve the tested state and provide the user the corresponding complete files or exact deployment commands. Do not leave functional changes only in chat. Keep README and handoff context current. See [AGENTS.md](AGENTS.md).

Generated toolpaths, private configuration, credentials, private job files and dependency trees are not repository source. Simulator files should be included only as permitted by upstream licensing.
