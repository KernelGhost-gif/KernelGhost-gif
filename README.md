<!--
  KernelGhost-gif · Profile README
  All custom SVG assets are static, accessible, and validated by scripts/validate_pulse.py.
  The Engineering Proof Ledger refreshes automatically every 6 hours via GitHub Actions.
-->

<p align="center">
  <a href="https://kernelghost-gif.github.io/">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="assets/profile-banner.svg">
      <img src="assets/profile-banner.svg" alt="KernelGhost — Building below the surface" width="100%">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://kernelghost-gif.github.io/"><img src="https://img.shields.io/badge/Website-kernelghost--gif.github.io-0F172A?style=for-the-badge&logo=googlechrome&logoColor=34D399" alt="Website"></a>
  <a href="https://github.com/KernelGhost-gif/kernelghost-studio"><img src="https://img.shields.io/badge/Studio-KernelGhost-0F172A?style=for-the-badge&logo=sparkles&logoColor=22D3EE" alt="KernelGhost Studio"></a>
  <a href="https://github.com/KernelGhost-gif?tab=repositories"><img src="https://img.shields.io/badge/Repos-26-0F172A?style=for-the-badge&logo=github&logoColor=60A5FA" alt="Repositories"></a>
  <a href="https://github.com/KernelGhost-gif"><img src="https://komarev.com/ghpvc/?username=KernelGhost-gif&style=for-the-badge&color=1E293B&labelColor=0F172A&label=VIEWS" alt="Profile views"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/FOCUS-Linux%20%C2%B7%20Rust%20%C2%B7%20AI%2FRL-A78BFA?style=flat-square&labelColor=0F172A" alt="Current focus">
</p>

---

## Profile

Systems builder focused on Linux, operating systems, developer infrastructure, and applied AI. I design, boot, debug, and verify software from the kernel boundary through to the tools built on top of it.

## About

I build software close to the machine: Linux systems, operating-system tooling, programming-language runtimes, distributed infrastructure, and applied AI experiments. I care about the full engineering loop — designing the system, building it reproducibly, testing what actually runs, and documenting the evidence.

My work moves between low-level Linux engineering and higher-level tools that make complex systems easier to understand.

## Flagship builds

<p align="center">
  <img src="assets/project-gallery.svg" alt="Flagship projects: Orbit, ReplayLab, LunaOS, and Physical World Engine" width="100%">
</p>

<table>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/KernelGhost-gif/orbit">01 · Orbit</a></h3>
      Distributed container orchestration built from scratch in Rust — powered by Linux kernel primitives, custom consensus, scheduling, and networking.
      <p><sub><code>Rust</code> · <code>Linux</code> · <code>Consensus</code> · <code>Containers</code></sub></p>
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/KernelGhost-gif/replaylab">02 · ReplayLab</a></h3>
      Experimental systems-debugging platform for deterministic execution recording, time-travel replay, causal bug analysis, and verified fixes.
      <p><sub><code>Rust</code> · <code>Time-Travel Debug</code> · <code>Causality</code></sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/KernelGhost-gif/lunaos">03 · LunaOS</a></h3>
      A security-hardened operating system crafted for security enthusiasts, exploring isolation, boot integrity, and low-level system architecture.
      <p><sub><code>Rust</code> · <code>OS</code> · <code>Security</code> · <code>Kernel</code></sub></p>
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/KernelGhost-gif/physical-world-engine">04 · Physical World Engine</a></h3>
      AI-powered reconstruction and simulation engine transforming real-world video into interactive 3D environments with physical dynamics.
      <p><sub><code>Rust</code> · <code>AI</code> · <code>3D Simulation</code> · <code>Physics</code></sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/KernelGhost-gif/agent-engineering-toolkit">05 · Agent Engineering Toolkit</a></h3>
      Local-first framework for AI coding agents — task enforcement, evidence-based verification, deep bug discovery, and real-browser visual QA.
      <p><sub><code>Python</code> · <code>AI Agents</code> · <code>Verification</code> · <code>QA</code></sub></p>
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/KernelGhost-gif/Tell-Code">06 · Tell Code</a></h3>
      A readable, sentence-shaped programming language featuring a standalone Go runtime, parser, CLI, test suite, and compiler experiments.
      <p><sub><code>Go</code> · <code>Language Design</code> · <code>Runtime</code> · <code>Compilers</code></sub></p>
    </td>
  </tr>
</table>

## Systems map

<p align="center">
  <img src="assets/project-map.svg" alt="KernelGhost systems architecture map across four engineering domains" width="100%">
</p>

<details>
<summary><b>Browse the full workbench</b> &nbsp;<sub>(14 additional active repositories)</sub></summary>
<br>

#### Observability, Security & Diagnostics
| Repository | Focus |
|---|---|
| [boottrace](https://github.com/KernelGhost-gif/boottrace) | Complete Linux boot-chain analysis and debugging toolkit |
| [resource-autopsy](https://github.com/KernelGhost-gif/resource-autopsy) | Root-cause investigation for why a system becomes slow |
| [runtime-permission-observer](https://github.com/KernelGhost-gif/runtime-permission-observer) | Discover what applications actually do while running |
| [dependency-trust-engine](https://github.com/KernelGhost-gif/dependency-trust-engine) | Security intelligence engine for software dependencies |
| [device-test-farm](https://github.com/KernelGhost-gif/device-test-farm) | Turn spare PCs, Android devices, and SBCs into a hardware test cluster |

#### OS, Userspace & Networking
| Repository | Focus |
|---|---|
| [szh](https://github.com/KernelGhost-gif/szh) | Minimal Toybox Linux system with C, musl userspace, and Wayland foundation |
| [brainos-desktop](https://github.com/KernelGhost-gif/brainos-desktop) | Qt 6 and QML Wayland desktop shell with dock, panels, and SZH integration |
| [peer-grid](https://github.com/KernelGhost-gif/peer-grid) | Self-organizing P2P network with replicated storage and fault-tolerant compute |
| [udroid-download](https://github.com/KernelGhost-gif/udroid-download) | ARM64 Ubuntu/Debian desktop builder for Termux:X11 |
| [linux](https://github.com/KernelGhost-gif/linux) | Personal Linux kernel source fork tracked against upstream |
| [udroid-wiki](https://github.com/KernelGhost-gif/udroid-wiki) | Documentation and wiki for the uDroid ecosystem |

#### AI, Studio & Edge
| Repository | Focus |
|---|---|
| [atlas-ai](https://github.com/KernelGhost-gif/atlas-ai) | An AI built from scratch, engineered to evolve |
| [kernelghost-studio](https://github.com/KernelGhost-gif/kernelghost-studio) | Systems studio UI and visual showcase |
| [CarFramework](https://github.com/KernelGhost-gif/CarFramework) | Unified framework for Raspberry Pi and Arduino UNO robotics |

</details>

## Engineering proof ledger

Evidence beats vanity metrics. This panel refreshes automatically every 6 hours via GitHub Actions — tracking CI outcomes, latest commits, releases, and source freshness across tracked repositories using static, zero-JS SVGs.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="profile/engineering-pulse-light.svg?v=86ea9e4e8300">
  <img src="profile/engineering-pulse-dark.svg?v=86ea9e4e8300" alt="Engineering proof ledger showing CI outcomes, latest commits, releases, and source freshness across public projects" width="100%">
</picture>

<sub>`PASS` / `FAIL` / `RUNNING` reflect the latest visible default-branch workflow run. `NO SIGNAL` means GitHub exposed no verifiable CI status; `CACHED` retains the last valid observation if an API call fails; missing releases are shown explicitly as `NO RELEASE`.</sub>

## Stack

<p align="center">
  <img src="https://skillicons.dev/icons?i=rust,c,cpp,go,python,bash,js,linux,ubuntu,docker,git,github,githubactions,cmake,qt,raspberrypi,arduino&perline=9" alt="Stack icons: Rust, C, C++, Go, Python, Bash, JavaScript, Linux, Ubuntu, Docker, Git, GitHub, GitHub Actions, CMake, Qt, Raspberry Pi, Arduino">
</p>

| Layer | Technologies |
|---|---|
| **Languages** | Rust · C · C++ · Go · Python · Bash · JavaScript · QML · Kotlin |
| **Systems & OS** | Linux · musl · Toybox · QEMU · initramfs · UEFI · Wayland |
| **AI & Infra** | Reinforcement Learning · AI Agents · 3D Simulation · Containers · P2P |
| **Tooling** | Git · GitHub Actions · Docker · CMake · Qt 6 · Raspberry Pi · Arduino |

## Activity

<p align="center">
  <a href="https://github.com/KernelGhost-gif">
    <img height="170" src="https://github-readme-stats.vercel.app/api?username=KernelGhost-gif&show_icons=true&hide=stars,issues&hide_border=true&bg_color=070B12&title_color=34D399&text_color=CBD5E1&icon_color=22D3EE&font_family=Inter&include_all_commits=true&cache_seconds=1800" alt="KernelGhost GitHub activity, excluding star and issue counts">
  </a>
  <a href="https://github.com/KernelGhost-gif">
    <img height="170" src="https://github-readme-stats.vercel.app/api/top-langs/?username=KernelGhost-gif&layout=compact&hide_border=true&bg_color=070B12&title_color=34D399&text_color=CBD5E1&font_family=Inter&langs_count=8&cache_seconds=1800" alt="Most used programming languages">
  </a>
</p>

---

<p align="center">
  <b>Build it. Boot it. Break it. Understand it.</b><br>
  <sub><a href="https://kernelghost-gif.github.io/">Website</a> · <a href="https://github.com/KernelGhost-gif?tab=repositories">Repositories</a> · <a href="https://github.com/KernelGhost-gif?tab=activity">Activity</a></sub>
</p>
