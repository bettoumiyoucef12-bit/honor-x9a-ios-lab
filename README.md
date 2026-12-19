# X9a iOS Lab

Experimental Honor X9a evaluation build based on [iDroid](https://github.com/tiann/iDroid), upstream snapshot 1f530508f9319c1b3fc4b79989d5eb96613895c3.

**Status: startup failure reported on an Honor X9a on 19 December 2026. The app shows “iOS did not start”; the cause is not diagnosed. APK compilation and automated host checks passed, but this is not a working, device-validated build.**

**Firmware target: iPhone 14.** The appearance and display changes do not turn it into an iPhone 15 Pro Max firmware port. It runs as an Android app and does not replace MagicOS.

[Experimental APK package — startup failure reported](https://github.com/bettoumiyoucef12-bit/honor-x9a-ios-lab/actions/runs/50459440218/artifacts/17298344568) · [Build and test results](https://github.com/bettoumiyoucef12-bit/honor-x9a-ios-lab/actions/runs/50459440218)

The ZIP contains `X9a-iOS-Lab-acd0d53.apk`, its SHA-256 checksum, the prepared source archive and the build patch. The GitHub artifact expires on 19 March 2027. The build check does not verify boot or GPU support on physical hardware.

## What changes

- Uses the newer upstream graphics stack, bundled Mesa Turnip and Vulkan adapter. Capability checks remain in place.
- Separate Android package `org.x9alab.panel`, app name and original geometric artwork.
- Initial display defaults: 360 logical points, 2x rendering, 30 Hz cap and a decorative Dynamic Island. Settings remain adjustable and existing choices are preserved.
- Official iDroid update prompts are disabled for the independently signed build.
- No Apple firmware is included. The upstream setup downloads its supported firmware on the device.

The supplied screenshot shows the system Adreno 619 driver advertising Vulkan 1.1.128, below the regular 1.3 requirement. It also shows an attempt to load Turnip, but does not show that attempt's complete result. Newer fallback paths may help; this build does not guarantee that the required graphics features exist. CPU rendering remains an explicit user choice.

## Build

Run **Actions → X9a APK → Run workflow**. The workflow builds guest components on an Xcode runner, then the Android runtime, GPU libraries and APK on Linux. Download the artifact only after the build and checks succeed. It contains an APK, checksum and corresponding prepared source archive.

For local builds, use the requirements in [docs/building.md](docs/building.md), run `python3 scripts/prepare-x9a.py` once, then follow the component build sequence in the workflow. Set `VERSION_NAME=0.1-x9a-experimental` and an integer `VERSION_CODE` when building from a source archive.

The build uses a generated development signing key. Future independently generated builds may require uninstalling this app (losing its app data) unless a stable private signing key is configured. Do not uninstall the official app to install this separate package.

## Reported startup failure

The supplied setup screen confirms a verified firmware download and shows extraction in progress at 49%; that screenshot does not establish completed preparation. A separate screen reports “iOS did not start” and names `files/ikernel.log`. Neither screen identifies the cause. Do not infer that graphics support is fixed or that the firmware target is the cause of the failure.

To collect evidence, long-press the **X9a iOS Lab** icon in the Android launcher, choose **Settings → Feedback and diagnostics → Share logs**, and save the ZIP. This shortcut opens app settings without starting iOS. The archive includes available startup, GPU and firmware-preparation logs and a bounded previous-boot log. **Logs as text** in the same section provides an editable, smaller alternative. Review logs before sharing; they can contain device details and file names. Keep the app data until diagnostics have been saved.

## Device validation still required

1. Install the completed APK alongside official iDroid.
2. Run the setup device and graphics checks before downloading firmware.
3. If GPU support is refused, export the full diagnostics. The first screenshot alone does not identify the final Turnip/adapter failure.
4. If setup passes, test boot, Home Screen, Safari, rotation, sound and restart. Confirm actual frame rate and heat on the phone.

## Attribution and license

Based on iDroid, copyright its contributors, GPL-3.0-or-later. See [LICENSE](LICENSE) and [TRADEMARKS.md](TRADEMARKS.md). Third-party libraries retain their own notices. This fork is independent and is not endorsed by iDroid, HONOR or Apple. iOS and iPhone are Apple trademarks.
