# Setting up the tracker with z on a Windows PC

One-time install, ~20 minutes plus downloads. Everything goes into one folder of your choice (below
`C:\Users\<you>\ztracker`) and nothing else on the PC changes: not the system Python, not SpinView, not any other
tracker install.

```
C:\Users\<you>\ztracker\
    venv\              Python environment for the tracker (step 2)
    MicroRoboScope\    this repo, branch z-tracking (step 1)
```

Run the commands one at a time, in cmd or PowerShell. Replace `<you>` with your Windows user name.

## 1. Get the code
With git:
```
git clone -b z-tracking https://github.com/DaddyDaveYA/MicroRoboScope.git C:\Users\<you>\ztracker\MicroRoboScope
```
Without git: on GitHub switch the branch to `z-tracking`, then Code > Download ZIP, and unzip it to
`C:\Users\<you>\ztracker\MicroRoboScope`.

Later updates: `git -C C:\Users\<you>\ztracker\MicroRoboScope pull`.

## 2. Python environment
Python 3.10, 3.11 or 3.12 from python.org (tested: 3.10 on the lab PC, 3.12 on a laptop).
```
py -3.10 -m venv C:\Users\<you>\ztracker\venv
```
```
C:\Users\<you>\ztracker\venv\Scripts\python.exe -m pip install --upgrade pip
```
**Never use plain `python` or `pip`** for this: on some lab PCs `python` is an old Python 2.7. Every command here
calls the venv's Python by its full path.

## 3. Packages
torch first. With an NVIDIA GPU (`nvidia-smi` lists one):
```
C:\Users\<you>\ztracker\venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cu126
```
or without one (CPU only; Calibrate z then takes much longer):
```
C:\Users\<you>\ztracker\venv\Scripts\python.exe -m pip install torch
```
Then the rest (the tracker's packages plus z's):
```
C:\Users\<you>\ztracker\venv\Scripts\python.exe -m pip install -r C:\Users\<you>\ztracker\MicroRoboScope\ztracking\requirements.txt
```
Don't use the repo's top-level `requirements.txt`: it was frozen on a Mac and fails on Windows.
Check torch and the GPU:
```
C:\Users\<you>\ztracker\venv\Scripts\python.exe -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

## 4. FLIR camera library (PySpin)
EasyPySpin needs FLIR's PySpin, which isn't on PyPI. Find the Spinnaker version installed on the PC (SpinView >
Help > About). Then, from Teledyne FLIR's Spinnaker download page (free account), download the matching
**Python** package for your Python version (cp310 = 3.10, cp312 = 3.12), Windows 64-bit. It's a zip with a
`spinnaker_python-<version>-cp310-cp310-win_amd64.whl` inside: unzip it, then:
```
C:\Users\<you>\ztracker\venv\Scripts\python.exe -m pip install <unzipped folder>\spinnaker_python-<version>-cp310-cp310-win_amd64.whl
```
Without PySpin the tracker still opens, but uses the webcam instead (`cv2.VideoCapture(0)`); video files work.

## 5. Setup check
No camera needed, no window opens:
```
C:\Users\<you>\ztracker\MicroRoboScope\ztracking\start_tracker.bat --check
```
It should print: PySpin found (FLIR camera will be used, BGR8), the data folder if there is no D: drive,
"tracker window OK", where `defocus_z` was loaded from (`...\MicroRoboScope\ztracking\defocus_z`), the torch
version and the GPU (or "none (CPU)").

## 6. Start it
Close SpinView first (only one program can have the camera), then double-click
`MicroRoboScope\ztracking\start_tracker.bat`. For a desktop shortcut: right-click the .bat > Send to > Desktop.
Keep the black window open while tracking: it shows the tracker's messages, closing it closes the tracker, and if
the tracker crashes it stays open with the error.

`start_tracker.bat` finds the environment as a folder named `venv` next to the repo (as above) or inside it.
To use another Python: `<that python> MicroRoboScope\ztracking\run_tracker.py`.

**Start it with `start_tracker.bat` / `run_tracker.py`, not `main.py`.** Without editing the tracker, the launcher:
- imports torch before PyQt5 (the other way round, torch fails to load: `c10.dll`, WinError 1114),
- redirects the RL model path hardcoded to `C:\Users\Das_Lab_Admin\Desktop\REPOS\...` to this checkout
  (MainWindow crashes otherwise on any other account),
- saves data to `Documents\Microrobots\Tracking Data` when there is no D: drive (with D:, `D:\Microrobots` as usual),
- sets the FLIR camera to BGR8 (step 7 of the tracker README, which otherwise means editing EasyPySpin),
- shrinks the window to fit a small or high-DPI screen (override with the environment variable `QT_SCALE_FACTOR`).

## In the tracker
- Set exposure in SpinView, then close it: the tracker's exposure box does nothing.
- Objective box: set it to the objective you use (**5** on our Axiovert; it defaults to 10, and the tracker's
  µm positions, velocities and sizes come out 2x off otherwise).
- Then follow [USER_GUIDE.md](USER_GUIDE.md).

## Known setups
- **Lab PC** (Windows 10, account `DasLab`, 2026-12-11): Python 3.10 at
  `C:\Users\DasLab\AppData\Local\Programs\Python\Python310` (`py -3.10`), plain `python` is Chocolatey Python 2.7.
  RTX 2060 (8 GB). Folder `C:\Users\DasLab\ztracker`. Got torch 2.14.1+cu126, numpy 2.2.6, scipy 1.15.3,
  pandas 2.3.3, opencv-python 5.1.0.95, PyQt5 5.15.11, stable_baselines3 2.9.2, EasyPySpin 2.0.1.
- **Laptop** (Windows 11, RTX 3050 Ti, 3456x2160 at 250%): Python 3.12, spinnaker_python 4.4.0.246.
