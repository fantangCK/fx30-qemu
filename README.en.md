# FX30 QEMU enhanced (ILME-FX30 6.01)

[Chinese guide and upstream notes](README.md) | [Third-party licenses](THIRD-PARTY.md)

Use Linux or WSL2 on ext4, Python 3.11+, and your own firmware. No overlay installer or external camera modules are required. For a fresh WSL experiment, save any work in other distributions before running `wsl --shutdown` in PowerShell, then wait ten seconds before reopening Ubuntu.

```bash
bash build-qemu.sh /path/to/qemu-11.1.2.tar.xz
bash start.sh prepare --bodydata /path/to/BODYDATA.DAT
bash tools/build-ui.sh
python3 tools/stage-ui.py
bash tools/fx30-web.sh --power-save-off
```

Open `http://127.0.0.1:8765/` for the LCD, input and serial log. Use `--port` to change the port or Ctrl+C to stop. The power-save sequence is positional and applies only to this session. Run `python3 runtime/analysis/keypad.py` in another terminal for keyboard control. Logs and frames stay under `runtime/analysis/menu-runs/`.

Stage with `FX30_RAW_MENU=1` for the RAW menu, optionally alongside `FX30_APPFW_BURST=1`. For batch runs match these with `--raw-menu` and `--appfw-burst` on `tools/run-ui.py`. Web options `--raw-test` and `--shoot` replay keys, not patches. Restage without flags to return to baseline. Menu visibility does not verify capture, sensor bit depth or CP behavior.
