# z tracking for the 2D tracker

This branch (`z-tracking`) adds **z** to the tracker: how far each tracked microrobot or microsphere is
**above or below the focal plane**, measured from how blurred it looks in the normal brightfield camera image.
No z-stage scanning, no extra optics. Everything needed is in this repo: the z code ships in this folder, with
nothing extra to install or download.

**How well it works:** after a few-minute calibration at the start of a session, a blind test on 45 µm spheres
came out at **3.3 z units mean error per frame, with above/below right on every frame** (12 frames from -190 to
+170). Across 8 older 100 µm sessions, distance-from-focus error was 1.4-3.2 and above/below 97-99% right.
Details: [docs/FINDINGS.md](docs/FINDINGS.md).

## Start here
| I want to... | Read |
|---|---|
| install it on a PC (one time) | [docs/SETUP.md](docs/SETUP.md) |
| use it: exposure, finding focus, calibrating, tracking, troubleshooting | [docs/USER_GUIDE.md](docs/USER_GUIDE.md) |
| know how it works and how well | below, then [docs/FINDINGS.md](docs/FINDINGS.md) |

Short version: double-click `ztracking\start_tracker.bat`, find true focus with the Blur box, press **Save z frame**
at a few focus-knob positions, type the **sphere size**, press **Calibrate z**, click robots. z shows live and goes
into the Excel output.

## How it works
At the start of a session you photograph the spheres in focus and at a few known focus-knob offsets
(e.g. ±10, 20, 50, 75, 150). From those frames the software measures how fast spheres blur with distance *today*
(this depends on the condenser and aperture settings), simulates a full focus sweep for every sphere, trains a
small neural network (PyTorch CNN, 3 models averaged) on the simulated images to read distance from focus, and
corrects its output against the real frames. Above vs below focus is decided per sphere by comparing it with its
own calibration frames on each side. Calibrating per session is what makes it work across lighting settings and
sphere sizes. While tracking, z runs in a background thread so the tracker never waits for it.

## Limitations (know these before trusting a number)
- **z units = focus-knob units** (probably µm, not yet confirmed with a reference), measured from wherever the knob
  was zeroed, so zero it at true focus (user guide step 3).
- **Recalibrate whenever the illumination optics change** (condenser aperture/height, field stop). Keep lamp and
  exposure fixed within a session.
- **Near focus (|z| < ~15) is a dead zone:** small z reads ~0.
- **Two-sided mode needs each sphere to have been in place during calibration.** Spheres it can't match are shown
  as above focus. For moving robots use offset mode (calibrate one side, keep robots on that side of focus).
- **The sphere size in µm is turned into pixels with a fixed scale for our setup** (Zeiss Axiovert 200, 5x,
  FLIR Blackfly 2448x2048: 100 µm ≈ 152 px). Another objective or camera needs `REF_RADIUS_PX` in
  `defocus_z/imaging.py` changed.
- Tested on 45 and 100 µm spheres (some magnetic) in a thin water layer, brightfield. A GPU makes Calibrate z take
  ~2 minutes for 5 spheres, ~9 for 17 (training is capped at 20 spheres); on CPU it's much slower.

## What's in this folder
| | |
|---|---|
| `start_tracker.bat` | double-click to start the tracker with z (`--check` = setup check) |
| `run_tracker.py` | the launcher the .bat runs; makes the tracker run on any Windows PC without editing it (see SETUP.md) |
| `requirements.txt` | all packages for the tracker + z on Windows |
| `defocus_z/` | the z code: `imaging` (frames → spheres → crops), `simulate` (blur model), `cnn` (network), `zmap` (output correction), `side` (above/below), `calibration` (what Calibrate z runs), `estimator` (`ZEstimator`), `worker` (background thread the tracker uses), `tracking` |
| `docs/` | SETUP, USER_GUIDE, FINDINGS |
| `models/` | not in git; only used if you calibrate from Python without an output folder |

## What changed in the rest of the tracker (all additive; without a z calibration it behaves as before)
- `classes/gui_functions.py` (`MainWindow`): buttons **Load z calib** and **Save z frame** under the cropped view,
  the **sphere size (um)** box and **Calibrate z** below them (runs `defocus_z.calibration` in its own process, so
  the tracker keeps running; progress in the log; loads the result). With z on, the Blur LCD shows z; the Blur
  readout is smoothed over 1 s to make focusing readable. Puts `ztracking/` on the import path.
- `classes/Tracking/tracker_class.py` (`VideoThread`): hands each frame and the robot positions to the z worker
  (non-blocking, newest frame wins) and stores the latest z per robot.
- `classes/Tracking/robot_class.py`: `Robot.uid` (stable id), z lists; Excel robot sheets get
  **"Z (focus units)"** and **"Z Frame"** (the frame z was measured on) columns.
- `classes/Tracking/tracking_panel_class.py`: new robots start with no z; clearing robots clears z.
- `.gitignore` (caches, venv), and a short section at the top of the main README pointing here.

## Using the z code without the tracker
```python
import sys; sys.path.insert(0, r"<repo>\ztracking")
from defocus_z import calibrate, ZEstimator
calibrate("<folder with zero.tiff, z_plus_10.tiff, ...>", diameter_um=45, side="both", out_dir="<out>/calib_45um")
est = ZEstimator("<out>/calib_45um_plus", "<out>/calib_45um_minus")
zs = est.estimate_at(frame, [(x1, y1), (x2, y2)], ids=[1, 2])   # one dict per robot: z, z_abs, side_conf, note
```
Command-line tools for folders of images and live camera folders (`calibrate.py`, `predict.py`, `live.py`) are in
the research repo.

## Tested
- **The tracker's z equals running the z code directly** on the same frames (max difference 0.00 over 72
  robot-frames, real tracker GUI driven headless on the blind-test images), so the integration adds no error.
- Tracker 5.9 fps without z, 5.0 with z; z updates ~2.4 times per second per robot set.
- Calibrate z, headless, on real calibration frames: refuses without a size, calibrates both sides, loads
  two-sided, warns when the size box doesn't match the calibration.
- First live lab test 2026-11-30 (45 µm, 5x): live z followed the focus knob.

## Research, datasets, history
The experiments, datasets (710 labeled 100 µm crops plus 45 µm sweeps), results and the full research log are in
[DaddyDaveYA/defocus-tracking](https://github.com/DaddyDaveYA/defocus-tracking). This folder's `defocus_z` is a
copy of that repo's `defocus_z`.

Built by David Balogh (Das lab, University of Delaware) as an independent study, fall 2026, with an AI coding
assistant (Claude Code).

## License
This `ztracking/` folder is MIT licensed ([LICENSE](LICENSE)). The rest of the repository is the lab's tracker
and is not covered by it.
