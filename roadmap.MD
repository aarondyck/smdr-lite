# SMDR Collector Lite: Roadmap

## Goal

Deliver SMDR Collector Lite as:

1. **A standalone Windows executable** (`smdr.exe`) that runs with no Python install.
2. **A Windows installer** (`SMDR-Collector-Lite-Setup.exe`) that installs the program, creates a Start menu entry, optionally installs it as a Windows service, and opens the firewall port.
3. **A Linux bash script** (`install_smdr_lite.sh`) that sets up and runs the Python version on most Linux distributions.

This roadmap assumes you have not built a Windows application before. Each phase explains the Windows-specific concepts it depends on.

---

## Where we start (current state)

| Area | Current state | Impact |
|------|---------------|--------|
| Source | `smdr.py`, single file, about 180 lines | Good starting point, small surface area |
| Windows-only code | Uses `msvcrt` (keypresses) and `os.system('cls')` (clear screen) | Must be made portable before it can run on Linux. The Windows build will still work. |
| Config | Port and filename are command-line arguments only | Installer and service modes need defaults that persist |
| Output | Writes `smdr.csv` to the current folder | An installed program must write to a fixed, writable location |
| Tests | None | Needed before packaging |
| Docs | `USAGE.md` describes `smdr.exe` but no build steps exist | Build and install docs are needed |
| License | GPLv3 | PyInstaller and Inno Setup are compatible with distributing a GPLv3 app; no changes needed |

---

## Concepts you need before starting (Windows)

These are the terms the rest of this roadmap uses.

- **Python interpreter vs. executable.** Right now users need Python installed to run `smdr.py`. PyInstaller bundles Python and your code into one `.exe`, so the user needs nothing else.
- **Build on Windows.** PyInstaller creates executables only for the OS it runs on. To produce a Windows `.exe`, you build on Windows (a PC, a Windows VM, or a GitHub Actions Windows runner). You cannot build the `.exe` on Linux.
- **Installer.** A setup program that copies files, creates shortcuts, and registers the app in "Apps & features" so it can be uninstalled. The common free tool is **Inno Setup**.
- **Windows service.** A background program that starts at boot, runs without a logged-in user, and is managed with `services.msc` or `sc.exe`. A console program that waits for a keypress cannot be a service, so service mode needs its own code path (see Phase 5).
- **Administrator rights.** Installing into `C:\Program Files`, creating services, and adding firewall rules need administrator rights. Writing to `C:\ProgramData` needs them too unless permissions are set. Plan for a UAC prompt.
- **UAC (User Account Control).** The Windows prompt that asks "Do you want to allow this app to make changes?". An installer or service should request elevation in its manifest.
- **SmartScreen and code signing.** Unsigned executables show a "Windows protected your PC" warning. Signing with a code-signing certificate reduces this (see Phase 6).
- **PATH.** The list of folders Windows searches for commands. The installer can add the install folder to PATH, but most users will just use the Start menu shortcut.
- **Line endings.** Windows uses CRLF and Linux uses LF. Configure Git so `.bat`, `.ps1`, and `.iss` files stay CRLF and `.sh` files stay LF (see Phase 0).

---

## Phase 0: Decisions and Windows setup

**Goal:** Make the product decisions and set up a Windows machine you can build on.

### 0.1 Decide product behavior (discovery)

**Decided (discovery answers):**

| # | Topic | Decision |
|---|-------|----------|
| 1 | Run mode | Both console and Windows service |
| 2 | Windows versions | Windows 10 22H2, Windows 11, and Windows Server 2019/2022 |
| 3 | Install location | Program in `C:\Program Files\SMDR Collector Lite\`; config and data in `C:\ProgramData\SMDR Collector Lite\` |
| 4 | Output file | One file per day, `smdr_YYYY-MM-DD.csv` |
| 5 | Firewall | Installer opens the TCP port chosen at install |
| 6 | Code signing | Not for the first release. Store distribution avoids the certificate requirement. An OV certificate may be added after development ends. |
| 7 | Linux distributions | Rocky/RHEL 9, Debian 12, Ubuntu 22.04 and 24.04 |
| 8 | Distribution | Microsoft Store, plus GitHub Releases |

Impact on later phases:
- **Phase 4 (installer):** the Store channel uses an MSIX package instead of, or alongside, the Inno Setup installer. Keep Inno Setup for GitHub Releases. Phase 6 covers the Store submission.
- **Phase 8 (test matrix):** add a Windows Server 2019 and 2022 column.
- **Store prerequisites:** a Microsoft Partner Center developer account (one-time fee, paid per account type) and a privacy policy URL.

The original questions and recommendations are kept below for reference. Each answer changes the work.

1. **Run mode:** Should the Windows program run as a console window (the current behavior), as a background service, or both? *Recommendation: both. Console mode for testing, service mode for production.*
2. **Windows versions:** Which Windows versions must be supported? *Recommendation: Windows 10 22H2 and Windows 11. Python 3.9+ supports both. Windows 7/8 are not supported by current Python.*
3. **Install location:** *Recommendation: `C:\Program Files\SMDR Collector Lite\` for the program and `C:\ProgramData\SMDR Collector Lite\` for the CSV output and config file.*
4. **Output file:** Should records go to one rolling CSV file, or one file per day? *Recommendation: one file per day (`smdr_YYYY-MM-DD.csv`) to keep files manageable. This is a change from the current single file.*
5. **Firewall:** Should the installer open the TCP port automatically? *Recommendation: yes, with the port chosen during install.*
6. **Code signing:** Is there a budget for a code-signing certificate? See Phase 6 for options.
7. **Linux target:** Which distributions must the bash script support? *Recommendation: Rocky/RHEL 9, Debian 12, and Ubuntu 22.04 and 24.04.*
8. **Distribution:** Will the `.exe` and installer be published on GitHub Releases? *Recommendation: yes.*

### 0.2 Set up the Windows build machine

You need a Windows machine for building and testing. Options:

- **Option A (easiest):** Use a physical or VM Windows 10/11 machine you control.
- **Option B:** Use GitHub Actions with a `windows-latest` runner. Builds run in the cloud and produce downloadable artifacts. Good for releases, but harder to debug interactively.

Recommended: do both. Use a VM for development and let GitHub Actions do the official builds.

**Install on the Windows machine:**

1. Download Python 3.12 (or the current 3.x) from python.org. In the installer, **check "Add python.exe to PATH"** and choose "Install Now".
2. Download and install **Git for Windows** from git-scm.com. Accept the defaults, but choose "Checkout as-is, commit Unix-style line endings" for line endings if you plan to share files with Linux.
3. Download and install **Inno Setup** (jrsoftware.org) for building installers. Phase 4 needs it.
4. Open **PowerShell** and verify:

   ```powershell
   py --version
   git --version
   ```

5. If PowerShell blocks running scripts later, allow locally created scripts for your user only:

   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   ```

### 0.3 Repository conventions for Windows

Add a `.gitattributes` file to the repo so line endings stay correct on both systems:

```
*.py  text eol=lf
*.sh  text eol=lf
*.bat text eol=crlf
*.ps1 text eol=crlf
*.iss text eol=crlf
*.md  text
```

Also add a `.gitignore` entry for build output so you do not commit the `.exe` or build folders:

```
build/
dist/
*.spec
__pycache__/
.venv/
*.csv
```

**Done when:** Decisions are recorded in this file, and `py --version` works in PowerShell on the Windows machine.

---

## Phase 1: Make the core portable

**Goal:** One Python codebase that runs on both Windows and Linux. This is required by Phase 7 and removes the Windows-only parts.

### 1.1 Isolate platform code

Keep the network and CSV logic shared. Put keyboard handling behind two small functions:

- Windows: `msvcrt.kbhit()` and `msvcrt.getch()`
- Linux: `select` on stdin plus `termios`/`tty` cbreak mode

Clear the screen with `cls` on Windows and `clear` on Linux, and only when output is a terminal.

### 1.2 Fix known defects found in review

These affect both platforms. Fix them in this phase so later phases test correct behavior.

- **Buffered writes:** Records are not flushed to disk after each write. Flush after every row so a crash or kill does not lose data.
- **Partial final record:** If a client disconnects without a trailing newline, the record is dropped. Process any remaining buffer when the connection closes.
- **Screen refresh:** `cls` runs on every record. Redraw only when the status changes, or run the refresh on a timer.

### 1.3 Add configuration

Add a small config file (`smdr_lite.ini`) so the installed program remembers its port, output folder, and file naming. Read it when present; command-line flags override it.

On Windows this file lives in `C:\ProgramData\SMDR Collector Lite\`. On Linux it lives in `/etc/smdr-lite/` or `~/.config/smdr-lite/`.

### 1.4 Add tests

Use `pytest`. Test:

- CSV parsing of a sample record (the header must match the 36 IP Office fields).
- Malformed lines are skipped.
- Partial final record is written.
- Port binding error is reported.

Add a tiny **SMDR simulator** script that sends sample records over TCP. You can use it on both platforms without an IP Office.

**Done when:** `pytest` passes on Windows and Linux, and the simulator produces identical CSV output on both.

---

## Phase 2: Run as a Windows console program

**Goal:** `smdr.py` runs on Windows with the same behavior as today, using the portable core.

### 2.1 Test in the Windows dev environment

From the repo folder in PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install --upgrade pip
py smdr.py --port 5000 --filename smdr.csv
```

When you are done, deactivate with `deactivate`.

### 2.2 Test the firewall

Windows Defender Firewall blocks inbound connections by default. The first time a program listens, Windows asks whether to allow it. For development, either:

- Click **Allow access** on the prompt, or
- Add a rule from an administrator PowerShell:

  ```powershell
  New-NetFirewallRule -DisplayName "SMDR Lite (dev)" -Direction Inbound -Protocol TCP -LocalPort 5000 -Action Allow
  ```

Remove the rule when testing is done: `Remove-NetFirewallRule -DisplayName "SMDR Lite (dev)"`.

### 2.3 Test from another machine

Find the Windows machine's IP with `ipconfig`. From the simulator on another machine (or the Linux box), send records to that IP and port.

**Done when:** Records from the simulator appear in the CSV on Windows, and the console shows the correct count.

---

## Phase 3: Build the standalone `smdr.exe`

**Goal:** A single `smdr.exe` that runs on a Windows PC with no Python installed.

### 3.1 Install PyInstaller

In the activated venv:

```powershell
py -m pip install pyinstaller
```

### 3.2 Build a one-file console executable

```powershell
pyinstaller --onefile --console --name smdr smdr.py
```

Output: `dist\smdr.exe`.

Key options:

- `--onefile` bundles everything into one file. Startup is a few seconds slower because the file unpacks to a temp folder on each run.
- `--console` keeps the console window (required for console mode).
- `--name smdr` sets the output name.

### 3.3 Test the executable on a clean machine

A clean test catches missing files. Copy `dist\smdr.exe` to a Windows machine that does **not** have Python installed (or to a new VM) and run:

```powershell
.\smdr.exe --port 5000
```

If it fails silently, run it from PowerShell so you can see the error, and check the PyInstaller `build\smdr\warn-smdr.txt` file for missing modules.

### 3.4 Commonly encountered problems

- **Missing modules:** Add `--hidden-import <module>` for modules PyInstaller does not detect.
- **Antivirus false positives:** PyInstaller executables are often flagged by antivirus heuristics. Mitigations: submit the file to the vendor for review, use a code-signing certificate (Phase 6), and avoid `--onefile` if false positives persist (use `--onedir` and zip the folder instead).
- **Slow startup:** Expected with `--onefile`. Use `--onedir` for faster startup.

### 3.5 Build script

Create `build_windows.ps1` so the build is repeatable:

```powershell
$ErrorActionPreference = "Stop"
.\.venv\Scripts\activate
py -m pip install -r requirements.txt pyinstaller
pyinstaller --onefile --console --name smdr smdr.py
Write-Host "Built dist\smdr.exe"
```

**Done when:** `build_windows.ps1` produces `dist\smdr.exe` that runs on a clean Windows machine.

---

## Phase 4: Windows installer

**Goal:** `SMDR-Collector-Lite-Setup.exe` installs, upgrades, and uninstalls the program cleanly.

### 4.1 Tooling

Use **Inno Setup**. It is free, widely used, and produces a standard setup program. You write a script file (`smdr_lite.iss`) and compile it with the Inno Setup Compiler.

### 4.2 What the installer does

1. Requests administrator rights (UAC prompt).
2. Shows the install folder (default `C:\Program Files\SMDR Collector Lite\`).
3. Asks for the listening TCP port (default 5000) and the data folder (default `C:\ProgramData\SMDR Collector Lite\data`).
4. Copies `smdr.exe` and a README.
5. Writes `smdr_lite.ini` with the chosen settings.
6. Creates a firewall rule for the port.
7. Creates Start menu shortcuts: "SMDR Collector Lite" (console mode) and "Uninstall".
8. Optionally installs the Windows service (Phase 5).
9. Registers the program in "Apps & features" so users can uninstall it.

### 4.3 Example skeleton (`smdr_lite.iss`)

```ini
#define AppName "SMDR Collector Lite"
#define AppVersion "1.0.0"

[Setup]
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={autopf}\SMDR Collector Lite
DefaultGroupName=SMDR Collector Lite
PrivilegesRequired=admin
OutputBaseFilename=SMDR-Collector-Lite-Setup
Compression=lzma
SolidCompression=yes
UninstallDisplayName={#AppName}

[Files]
Source: "dist\smdr.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\SMDR Collector Lite"; Filename: "{app}\smdr.exe"; Parameters: "--port 5000"
Name: "{group}\Uninstall SMDR Collector Lite"; Filename: "{uninstallexe}"

[Run]
Filename: "netsh"; Parameters: "advfirewall firewall add rule name=""SMDR Collector Lite"" dir=in action=allow protocol=TCP localport=5000"; Flags: runhidden
```

Fill in the port and config steps with Inno Setup's Pascal scripting once the decisions in Phase 0 are final. The `netsh` rule must be removed on uninstall too:

```ini
[UninstallRun]
Filename: "netsh"; Parameters: "advfirewall firewall delete rule name=""SMDR Collector Lite"""; Flags: runhidden
```

### 4.4 Upgrades

Use a fixed `AppId` (a GUID you generate once and never change). This lets a new installer replace the old version instead of installing a second copy. Keep CSV data in `ProgramData`, so uninstalling the program does not delete recorded call data unless the user chooses to.

### 4.5 Testing the installer

Test on a clean Windows VM and check:

- Install, uninstall, reinstall.
- Upgrade from the previous version keeps the config and data.
- Firewall rule is created and removed.
- Running as a non-admin user is blocked with a clear message.

Take a VM snapshot before each install test so you can roll back.

**Done when:** Install, upgrade, and uninstall all pass on a clean VM.

---

## Phase 5: Windows service mode

**Goal:** SMDR Collector Lite runs in the background, starts at boot, and keeps running when no user is logged in.

Service mode is the right choice for production. Console mode is for testing.

### 5.1 Add a headless mode

Add a `--service` flag (or a separate entry point) that:

- Does not read keypresses or clear the screen.
- Writes logs to a file in `ProgramData` instead of the console.
- Stops cleanly when Windows asks it to stop.

### 5.2 Choose how to run as a service

| Option | How | Pros | Cons |
|--------|-----|------|------|
| **pywin32 service** | Write a class using `win32serviceutil.ServiceFramework` and install with `smdr.exe install` | Native, no extra tools | More code; Python-specific |
| **NSSM** (Non-Sucking Service Manager) | Wrap `smdr.exe --service` with `nssm install SMDRLite` | Simple, very little code | Third-party tool to bundle and license |
| **Windows Task Scheduler** | Run at startup | No service code | Not a true service; harder to manage |

*Recommendation: pywin32 service. It keeps everything in Python and avoids bundling another tool.*

### 5.3 Install and manage the service

From an administrator PowerShell:

```powershell
sc.exe query SMDRLite
sc.exe stop SMDRLite
sc.exe start SMDRLite
```

Or use `services.msc` to view and change the startup type to "Automatic".

### 5.4 Testing

- Start the service, reboot, and confirm it is running with no user logged in.
- Stop the service and confirm it closes the port and flushes the CSV.
- Check the Windows Event Viewer (Application log) for startup or crash messages.

**Done when:** The service starts at boot, records data with no user logged in, and stops cleanly.

---

## Phase 6: Signing and release

**Goal:** Users can download and run the installer without SmartScreen blocking it.

### 6.1 Code signing options

| Option | Typical cost | Notes |
|--------|--------------|-------|
| **Unsigned** | Free | Users see "Windows protected your PC". Acceptable for a small internal user base. |
| **OV code-signing certificate** | About $200–$400 per year from a CA | Signed; SmartScreen reputation builds over time |
| **EV code-signing certificate** | About $300–$600+ per year | Requires a hardware token; SmartScreen trust is faster |
| **Azure Trusted Signing** | Low monthly cost | Microsoft-hosted signing; needs an Azure account and identity verification |

Verify the current prices and requirements with each provider before buying.

### 6.2 Signing steps (once you have a certificate)

Use `signtool.exe` (part of the Windows SDK) to sign both `smdr.exe` and the installer:

```powershell
signtool sign /fd SHA256 /tr http://timestamp.digicert.com /td SHA256 /a dist\smdr.exe
signtool sign /fd SHA256 /tr http://timestamp.digicert.com /td SHA256 /a Output\SMDR-Collector-Lite-Setup.exe
```

Sign the `.exe` before building the installer, then sign the installer too.

### 6.3 Automate releases with GitHub Actions

Create `.github/workflows/release.yml` that:

1. Runs on `windows-latest` for every tag like `v1.0.0`.
2. Installs Python, runs tests, runs PyInstaller, and runs Inno Setup.
3. Signs the files (if a certificate is available as a secret).
4. Uploads `SMDR-Collector-Lite-Setup.exe` and `smdr.exe` to the GitHub Release.

Store the certificate and password as encrypted repository secrets. Never commit them.

### 6.4 Versioning

Use semantic versioning (`MAJOR.MINOR.PATCH`). Keep the version in one place (for example, `smdr.py` as `__version__`) and feed it into the Inno Setup `AppVersion` define.

**Done when:** Pushing a tag creates a GitHub Release with a signed (or clearly documented unsigned) installer.

---

## Phase 7: Linux bash script

**Goal:** A single bash script that installs and runs the Python version on Linux.

### 7.1 What the script does

`install_smdr_lite.sh`:

1. Checks for Python 3.9 or newer and tells the user how to install it if missing. It supports `dnf` (Rocky/RHEL), `apt` (Debian/Ubuntu), and falls back to printing instructions for other distros.
2. Creates a virtual environment in `/opt/smdr-lite/venv` (or a path the user chooses).
3. Copies `smdr.py` to `/opt/smdr-lite/`.
4. Asks for the port (default 5000) and output folder (default `/var/lib/smdr-lite/`).
5. Writes a config file (`/etc/smdr-lite/smdr_lite.ini`).
6. Opens the port with `firewall-cmd` (firewalld) or `ufw`, when either is active.
7. Optionally installs a **systemd** service so it runs at boot. This is the Linux equivalent of Phase 5.
8. Supports `--uninstall`.

### 7.2 Linux-specific details

- **Ports below 1024** need root or `CAP_NET_BIND_SERVICE`. Default to 5000 to avoid this.
- **SELinux** (default on Rocky/RHEL) can block writing to non-standard folders. Use `semanage fcontext` and `restorecon`, or write to a folder under `/var/lib` which SELinux allows by default.
- **Running as root** is only needed for installing. The service should run as a dedicated `smdr` system user with write access only to its data folder.

### 7.3 Example systemd unit

```ini
[Unit]
Description=SMDR Collector Lite
After=network-online.target

[Service]
User=smdr
ExecStart=/opt/smdr-lite/venv/bin/python /opt/smdr-lite/smdr.py --port 5000 --filename /var/lib/smdr-lite/smdr.csv
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

### 7.4 Testing

Test on each target distribution in a VM or container:

- Fresh install, service start, simulator records appear in CSV.
- Reboot: service starts automatically.
- `--uninstall` removes the service, firewall rule, and program files but keeps the data folder unless the user confirms deletion.
- `shellcheck install_smdr_lite.sh` passes with no errors.

**Done when:** The script installs and runs cleanly on each supported distribution.

---

## Phase 8: Testing, documentation, and handoff

### 8.1 Test matrix

| Test | Windows 10 | Windows 11 | Rocky 9 | Ubuntu 24.04 |
|------|:---:|:---:|:---:|:---:|
| Unit tests (`pytest`) | | | | |
| Simulator to console mode | | | | |
| Clean install / uninstall | | | n/a | n/a |
| Upgrade keeps data | | | n/a | n/a |
| Service starts at boot | | | | |
| Real IP Office SMDR feed | | | | |

Fill in the table as you test. Use the real IP Office feed as the final check.

### 8.2 Documentation to write

- **README.md:** What the program does, supported platforms, quick start for each platform.
- **INSTALL_WINDOWS.md:** Step-by-step installer walkthrough with screenshots.
- **INSTALL_LINUX.md:** Script usage, supported distributions, and manual install.
- **BUILDING.md:** How a developer builds the `.exe` and installer.
- **USAGE.md:** Update the existing file to cover both platforms and the config file.

### 8.3 Handoff checklist

- [ ] All Phase 0 decisions recorded in this file.
- [ ] Tests pass on Windows and Linux.
- [ ] Signed or documented unsigned installer published on GitHub Releases.
- [ ] Linux script passes `shellcheck` and is tested on each supported distro.
- [ ] Documentation updated.
- [ ] Known limitations listed (for example, unsigned binary, antivirus warnings).

---

## Open questions for discovery

1. Run mode: console only, service only, or both? (See 0.1)
2. Output: one CSV file, or one file per day?
3. Will there be a code-signing budget?
4. Which Windows and Linux versions are required?
5. Should the Linux script install a systemd service by default?
6. Who will install the program, and do they have administrator access to the target machines?
7. Is there a web or API view of the data, or only CSV files for now? (Affects scope of the service.)
