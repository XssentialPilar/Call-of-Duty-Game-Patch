# Controller vibration in CoD and United Offensive

The four supported Windows clients read joystick input through WinMM. The local audit found **no controller motor output** in the checked builds. This is a static finding. Physical controller behavior remains unverified.

## Reproduce the check

Use the [build environment](BUILD.md) with `pefile` installed. From the repository root, run the following in PowerShell with a complete installation. The check works offline, reads files in memory and never starts a game or loads its DLLs.

```powershell
$game = Read-Host 'Game installation folder'
python -B renderer/verify_vibration.py "$game"
$LASTEXITCODE
```

The script verifies all four [original hashes](INSTALL.md#supported-originals) in `backup-og-exe`, falling back to installed originals when backups are absent. It inspects changed clients separately. Add `--candidate "path\to\CoDSP.exe"` for a staged build. Repeat that option for other clients or DLLs.

On the local Spanish installation the four backup hashes matched. The scan covered 16 loose DLLs, 21 DLL entries and 2,274 text and weapon entries across 30 PK3 archives, plus two loose configurations. Counts include repeated archive revisions. Only the original executable hashes establish a known build.

## Interpret the results

- `joyGetPosEx` and `XInputGetState` read input. Adding either to a client does not establish vibration support. `XInputSetState` and SDL rumble functions indicate possible output.
- Manual review of all 13 entries containing `rumble` found ambient audio and scene effects. Examples include tank sounds in `dawnville.gsc` and `bastogne1.gsc` and artillery sound blending in `stalingrad.gsc`. Screen shake and shell shock alone provide no evidence of controller output.
- Exit 0 means the scan completed without a recognized output API, ambiguous device API or feedback keyword. Exit 1 requests a review of those matches. Exit 2 indicates an incomplete scan. Review generic `rumble` references separately when files change.

The scan checks imports, delay imports and selected names in binaries and resources. Dynamically constructed names, custom device protocols and external drivers can escape detection. An API name alone cannot prove the game calls it. Confirm physical output during gameplay on supported hardware, including release on pause, focus loss and disconnection.
