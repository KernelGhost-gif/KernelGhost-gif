<!--
  KernelGhost-gif · Profile README
  Inspired by the visual clarity of MartinHeinz, adamalston and rafnixg.
  Existing project artwork and the engineering proof ledger are intentionally retained.
-->

<p align="center">
  <a href="https://github.com/KernelGhost-gif">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="assets/profile-banner.svg">
      <img src="assets/profile-banner.svg" alt="KernelGhost — systems engineering below the surface" width="100%">
    </picture>
  </a>
</p>

<h1 align="center">KernelGhost</h1>
<p align="center">
  <b>Systems engineer · Linux tinkerer · Open-source builder</b><br>
  Building operating-system foundations, developer tools, runtimes, and the infrastructure around them.
</p>

<p align="center">
  <a href="https://github.com/KernelGhost-gif?tab=repositories"><img src="https://img.shields.io/badge/Projects-Explore-8B5CF6?style=for-the-badge&logo=github&logoColor=white" alt="Explore projects"></a>
  <a href="https://github.com/KernelGhost-gif?tab=activity"><img src="https://img.shields.io/badge/Activity-Updates-06B6D4?style=for-the-badge&logo=githubactions&logoColor=white" alt="Recent activity"></a>
  <a href="https://github.com/KernelGhost-gif"><img src="https://komarev.com/ghpvc/?username=KernelGhost-gif&style=for-the-badge&color=64748b&label=PROFILE+VIEWS" alt="Profile views"></a>
</p>

<p align="center">
  <a href="https://github.com/KernelGhost-gif"><img src="https://img.shields.io/github/followers/KernelGhost-gif?label=Followers&style=social" alt="GitHub followers"></a>
  &nbsp;
  <a href="https://github.com/KernelGhost-gif?tab=repositories"><img src="https://img.shields.io/github/stars/KernelGhost-gif?affiliations=OWNER%2CCOLLABORATOR&style=social&label=Stars" alt="GitHub stars"></a>
</p>

---

## whoami

I build software close to the machine: Linux systems, minimal userspaces, programming-language runtimes, desktop environments, and tools that make complex systems observable and reproducible.

I like projects that can be inspected, built, tested, booted, and understood end to end. That means going beyond a working demo: build pipelines, initramfs images, CI validation, runtime behavior, and actual device integration all matter.

**Current interests:** kernel and boot engineering · Linux userspace · compilers and runtimes · observability · runtime security · distributed testing infrastructure.

## Featured work

<p align="center">
  <img src="assets/project-gallery.svg" alt="Selected projects: Tell Code, SZH Toybox Linux, BrainOS Desktop, and uDroid" width="100%">
</p>

<table>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/KernelGhost-gif/szh">01 / SZH — Toybox Linux</a></h3>
      A minimal Linux system bringing together the kernel, Toybox, musl userspace, startup configuration, and a Wayland foundation.
      <p><sub>Linux · C · musl · Toybox · Wayland</sub></p>
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/KernelGhost-gif/BrainOS">02 / BrainOS</a></h3>
      An experimental operating-system project focused on a coherent, bootable system and the engineering needed to validate it.
      <p><sub>Linux · Boot · Initramfs · QEMU · CI</sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/KernelGhost-gif/brainos-desktop">03 / BrainOS Desktop</a></h3>
      A Qt 6 and QML Wayland desktop shell with windows, a dock, system panels, utilities, and SZH integration.
      <p><sub>Qt 6 · QML · Wayland · C++</sub></p>
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/KernelGhost-gif/udroid-download">04 / uDroid Download</a></h3>
      Build tooling for ARM64 Ubuntu and Debian desktop environments designed to run through Termux:X11.
      <p><sub>Ubuntu · ARM64 · Termux:X11 · Shell</sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/KernelGhost-gif/Tell-Code">05 / Tell Code</a></h3>
      A sentence-shaped programming language with a standalone Go runtime, parser, CLI, tests, and compiler experiments.
      <p><sub>Go · Language design · Runtime · Compilers</sub></p>
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/KernelGhost-gif/lunaos">06 / LunaOS</a></h3>
      An operating-system engineering project exploring system architecture, boot flow, and low-level integration.
      <p><sub>Systems · Linux · Boot engineering</sub></p>
    </td>
  </tr>
</table>

### More things on the workbench

| Project | What it explores |
|---|---|
| [Boottrace](https://github.com/KernelGhost-gif/boottrace) | Linux boot-chain observation, diagnostics, and regression analysis |
| [Resource Autopsy](https://github.com/KernelGhost-gif/resource-autopsy) | Root-cause investigation for slow Linux systems |
| [Runtime Permission Observer](https://github.com/KernelGhost-gif/runtime-permission-observer) | Linux runtime behavior and permission intelligence |
| [Dependency Trust Engine](https://github.com/KernelGhost-gif/dependency-trust-engine) | Dependency and software supply-chain trust analysis |
| [Device Test Farm](https://github.com/KernelGhost-gif/device-test-farm) | Distributed testing across real computers and devices |
| [CarFramework](https://github.com/KernelGhost-gif/CarFramework) | Raspberry Pi camera streaming, AI tracking, and hardware integration |
| [Linux kernel fork](https://github.com/KernelGhost-gif/linux) | A personal kernel source tree tracked against upstream Linux |
| [uDroid Wiki](https://github.com/KernelGhost-gif/udroid-wiki) | Documentation for the uDroid ecosystem |

<p align="center">
  <img src="assets/project-map.svg" alt="Project map spanning language tooling, operating systems, Linux deployment, and edge systems" width="100%">
</p>

## Engineering proof ledger

I prefer evidence over vanity metrics. This automatically refreshed view tracks public engineering signals across selected repositories: recent CI outcomes, commit activity, releases, and source freshness.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="profile/engineering-pulse-light.svg?v=3df9e9239d41">
  <img src="profile/engineering-pulse-dark.svg?v=3df9e9239d41" alt="Engineering proof ledger showing CI outcomes, latest commits, releases, and source freshness across public projects" width="100%">
</picture>

<sub>PASS / FAIL / RUNNING describe the latest visible default-branch workflow run, not a code-quality score. NO SIGNAL means GitHub exposed no verifiable CI status. CACHED means the API was unavailable and the last successful observation is retained; UNKNOWN means no trustworthy observation exists. A missing release is shown as “NO RELEASE”, never inferred from tags.</sub>

The collector reads public repositories, retains the last good response when an endpoint fails, and refreshes on a six-hour schedule. Its SVG output is generated locally and contains no JavaScript or runtime API calls.

## Toolbox

<p align="center">
  <img src="https://skillicons.dev/icons?i=c,cpp,go,python,bash,linux,ubuntu,git,github,githubactions,docker,cmake,qt,raspberrypi,arduino&perline=8" alt="Technology icons: C, C++, Go, Python, Bash, Linux, Ubuntu, Git, GitHub, GitHub Actions, Docker, CMake, Qt, Raspberry Pi, Arduino">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Kernel-Linux-111827?style=flat-square&logo=linux&logoColor=white">
  <img src="https://img.shields.io/badge/Build-Reproducible-334155?style=flat-square&logo=checkmarx&logoColor=white">
  <img src="https://img.shields.io/badge/Automation-GitHub_Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white">
  <img src="https://img.shields.io/badge/Architecture-ARM64-0091BD?style=flat-square&logo=arm&logoColor=white">
  <img src="https://img.shields.io/badge/Virtualization-QEMU-FF6600?style=flat-square&logo=qemu&logoColor=white">
</p>

**Languages:** C · C++ · Go · Python · Bash · JavaScript · Kotlin  
**Systems:** Linux · musl · Toybox · QEMU · initramfs · UEFI · Wayland  
**Desktop & devices:** Qt 6 · QML · Termux:X11 · Raspberry Pi · Arduino  
**Workflow:** Git · GitHub Actions · CI · reproducible builds · testing

## GitHub activity

<p align="center">
  <a href="https://github.com/KernelGhost-gif">
    <img height="175" src="https://github-readme-stats.vercel.app/api?username=KernelGhost-gif&show_icons=true&hide_border=true&rank_icon=github&theme=github_dark&include_all_commits=true" alt="KernelGhost GitHub statistics">
  </a>
  <a href="https://github.com/KernelGhost-gif">
    <img height="175" src="https://github-readme-stats.vercel.app/api/top-langs/?username=KernelGhost-gif&layout=compact&hide_border=true&theme=github_dark&langs_count=8" alt="Most used programming languages">
  </a>
</p>

<p align="center">
  <img src="https://streak-stats.demolab.com?user=KernelGhost-gif&theme=github-dark-blue&hide_border=true" alt="GitHub contribution streak" width="70%">
</p>

<p align="center">
  <a href="https://github.com/KernelGhost-gif?tab=repositories">All repositories</a>
  ·
  <a href="https://github.com/KernelGhost-gif?tab=projects">Projects</a>
  ·
  <a href="https://github.com/KernelGhost-gif?tab=activity">Activity</a>
</p>

---

<p align="center">
  <b>Build it. Boot it. Break it. Understand it.</b><br>
  <sub>Engineering the layers most people never see.</sub>
</p>
