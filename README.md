<!-- Profile README for KernelGhost-gif -->
<p align="center">
  <img src="assets/profile-banner.svg" alt="KernelGhost — building below the surface" width="100%">
</p>

<p align="center">
  <strong>Systems · Linux · Language runtimes · Developer tools</strong><br>
  <a href="https://github.com/KernelGhost-gif?tab=repositories">Explore repositories</a>
  ·
  <a href="https://github.com/KernelGhost-gif?tab=activity">Recent activity</a>
</p>

---

## About

I build software close to the metal: programming-language runtimes, Linux userspaces, operating-system tooling, desktop environments, and the systems that bring them together.

My work spans source code, build pipelines, bootable images, and working desktop sessions. I value reproducible builds, inspectable systems, and testing what actually runs.

## Selected projects

<p align="center">
  <img src="assets/project-gallery.svg" alt="Selected projects: Tell Code, SZH Toybox Linux, BrainOS Desktop, and uDroid" width="100%">
</p>

**[01 · Tell Code](https://github.com/KernelGhost-gif/Tell-Code)** — A sentence-shaped programming language with a standalone Go runtime, parser, CLI, tests, and experiments in bytecode and native compilation.

**[02 · SZH — Toybox Linux](https://github.com/KernelGhost-gif/szh)** — A minimal Linux system combining the kernel, Toybox utilities, a musl-based userspace, startup configuration, and a Wayland foundation.

**[03 · BrainOS Desktop](https://github.com/KernelGhost-gif/brainos-desktop)** — A Qt 6 / QML Wayland desktop shell with windows, a dock, system panels, built-in utilities, and integration tooling for SZH.

**[04 · uDroid Download](https://github.com/KernelGhost-gif/udroid-download)** — Build tooling for ARM64 Ubuntu and Debian desktop images, including GNOME and Plasma workflows designed for Termux:X11.

### More experiments

- **[CarFramework](https://github.com/KernelGhost-gif/CarFramework)** — Raspberry Pi camera streaming and a desktop viewer, with optional AI tracking and an Arduino controller bridge.
- **[Linux kernel fork](https://github.com/KernelGhost-gif/linux)** — A personal kernel source tree tracked against upstream Linux.
- **[uDroid Wiki](https://github.com/KernelGhost-gif/udroid-wiki)** — Documentation for the uDroid ecosystem.

<p align="center">
  <img src="assets/project-map.svg" alt="Project map spanning language tooling, operating systems, Linux deployment, and edge systems" width="100%">
</p>

## Engineering proof ledger

A compact, automatically compiled view of public engineering evidence across the projects above. It reports the latest default-branch CI result, latest commit date, latest published release, and the freshness of the source data.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="profile/engineering-pulse-light.svg?v=3df9e9239d41">
  <img src="profile/engineering-pulse-dark.svg?v=3df9e9239d41" alt="Engineering proof ledger showing CI outcomes, latest commits, releases, and source freshness across public projects" width="100%">
</picture>

**How to read it:** PASS / FAIL / RUNNING describe the latest visible default-branch workflow run, not a code-quality score. NO SIGNAL means no verifiable CI status was exposed by GitHub. CACHED means the API was unavailable and the last successful observation is being retained; UNKNOWN means no trustworthy observation exists yet. A missing release is reported as “NO RELEASE”, not inferred from tags.

The collector reads public repositories only. It uses GitHub's REST API without a cross-repository personal access token, retains the last good response when an endpoint fails, and refreshes on a six-hour schedule. The SVGs are generated locally with Python and contain no JavaScript, remote images, or runtime API calls.

## Current focus

- Language tooling, runtime development, and compiler experiments.
- Repeatable Linux builds, initramfs generation, and boot testing.
- ARM64 Linux desktop images and Android-based desktop workflows.

## Toolbox

**Languages:** Go · C · C++ · Python · Kotlin · JavaScript

**Systems:** Linux · musl · Toybox · QEMU · initramfs · Wayland

**Desktop and devices:** Qt 6 · QML · Termux:X11 · Raspberry Pi · Arduino

**Workflow:** Git · GitHub Actions · reproducible builds · CI · testing

---

<p align="center">
  <a href="https://github.com/KernelGhost-gif?tab=repositories"><strong>Explore the code</strong></a><br><br>
  <sub>Build it. Boot it. Break it. Understand it.</sub>
</p>
