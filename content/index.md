---
layout: "home"
title: ".dotfiles: one signed configuration for every shell"
description: "Dotfiles for macOS, Linux, WSL and PowerShell: one configuration across bash, zsh, fish and nushell, a dot command, and releases you can verify."
headline: "One configuration for every shell"
lead: "The same aliases, prompt and tools in bash, zsh, fish and nushell, on macOS, Linux, WSL and PowerShell. One dot command runs it, and you can verify every release."
hero_download_label: "Install .dotfiles"
hero_download_href: "#install"
repo_cta_label: "View the source"
install_caption: "Or get the dot command with Homebrew, on macOS or Linux"
install_command: "brew install sebastienrousseau/tap/dot"
install_more_label: "The checked installer, Windows and other ways"
install_more_href: "/doc.dotfiles.io/manual/02-tutorials/07-install-methods/"
licence_name: "Apache-2.0 OR MIT"
hero_badge_3_key: "Shells"
hero_badge_3_value: "bash, zsh, fish, nushell"
hero_badge_4_key: "Runs on"
hero_badge_4_value: "macOS, Linux, WSL, Windows"
jobs_title: "Set it up, keep it healthy, trust it"
jobs_lead: "Three things you do with the dot command, on every computer you own."
job_1_verb: "Set up"
job_1_title: "Describe a computer once"
job_1_text: "Pick the laptop, minimal or server profile, then turn single features on or off. The same repository suits a workstation and a headless box."
job_1_code: "dot config diff"
job_1_href: "/doc.dotfiles.io/reference/PROFILES/"
job_1_link: "How profiles work"
example_file: "Your settings"
example_code: "[data]\nprofile = \"laptop\"\ntheme = \"tahoe-dark\"\ndefault_shell = \"fish\""
job_2_verb: "Check"
job_2_title: "See what is wrong, then repair it"
job_2_text: "The doctor looks at your shells, your tools and your setup, and names each problem. A second command repairs what it can."
job_2_code: "dot doctor fix"
job_2_href: "/doc.dotfiles.io/guides/TROUBLESHOOTING/"
job_2_link: "How to fix a problem"
demo_command: "dot doctor"
demo_output: "Dotfiles Core\n✓ Chezmoi installed          OK\n✓ Git user configured        OK\n\nShell Environment\n✓ Active shell               OK\n✓ Starship prompt            OK"
demo_caption: "From the report on a healthy computer."
job_3_verb: "Trust"
job_3_title: "Install only what was released"
job_3_text: "Every release has checksums, Sigstore signatures and a list of its parts. An update never overwrites changes you have not committed, and you can roll back."
job_3_code: "dot doctor rollback"
job_3_href: "/doc.dotfiles.io/security/VERIFY_RELEASE/"
job_3_link: "How to verify a release"
platforms_title: "Download"
platforms_lead: "One command and one configuration on each system."
platform_1_name: "macOS"
platform_1_detail: "macOS 14 or later, on Apple Silicon and Intel. The same installer runs on Linux."
platform_1_install: "dotfiles-install-0.2.582.sh"
platform_2_name: "Linux and WSL"
platform_2_detail: "The dot command as a package for Debian and Ubuntu. There is an .rpm too."
platform_2_install: "dotfiles-cli_0.2.582_all.deb"
platform_3_name: "Windows"
platform_3_detail: "PowerShell 7.5 or later has its own dot command and aliases. WSL2 gives you everything."
platform_3_install: "dot-0.2.582.zip"
platforms_note: "Each file has a Sigstore bundle beside it, and ALL_SHA256SUMS lists every checksum."
release_date: "2026-12-31"
release_date_label: "31 December 2026"
release_1: "Security: update if you use the dot ai screen of 0.2.581, where a misled agent could leave its sandbox."
release_2: "Added: AI agents go on when the window closes or an SSH connection breaks off."
release_3: "Changed: SSH is post-quantum only, and refuses a server that is not."
docs_title: "Documentation"
docs_lead: "Follow a guide, look a command up, or read the manual from the start."
doc_1_kind: "Guide"
doc_1_title: "Install"
doc_1_text: "Set up macOS, Linux or WSL, with the installer checked first."
doc_1_href: "/doc.dotfiles.io/guides/INSTALL/"
doc_2_kind: "Reference"
doc_2_title: "Commands"
doc_2_text: "Every dot command and its options."
doc_2_href: "/doc.dotfiles.io/reference/UTILS/"
doc_3_kind: "Guide"
doc_3_title: "AI tools"
doc_3_text: "Run your coding agents side by side. All of it is opt-in."
doc_3_href: "/doc.dotfiles.io/AI/"
doc_4_kind: "Manual"
doc_4_title: "The manual"
doc_4_text: "Concepts, tutorials, reference and recipes, on the web, as PDF and as EPUB."
doc_4_href: "/doc.dotfiles.io/manual/"
community_title: "Built in the open"
community_lead: "Bug reports, corrections and code are welcome."
community_1_label: "Read the contributing guide"
community_1_href: "/github.com/sebastienrousseau/dotfiles/blob/main/CONTRIBUTING.md"
community_2_label: "Report a problem"
community_2_href: "/github.com/sebastienrousseau/dotfiles/issues"
community_3_label: "Read the release notes"
community_3_href: "/github.com/sebastienrousseau/dotfiles/releases"
closing_title: "One command away."
closing_lead: "Free and open source, under Apache-2.0 or MIT."
---

<section class="os-band" id="install" aria-labelledby="install-h">
<div class="container">
<header class="os-head"><h2 id="install-h">Install, with every step checked</h2><p class="lead">Download the installer for the latest release, check it against its SHA-256, then run it. You need <code>git</code> and <code>curl</code>; on Linux without <code>shasum</code>, use <code>sha256sum -c -</code> for the check.</p></header>
<figure class="os-panel os-panel-term">
<figcaption class="os-panel-bar"><span class="os-dots" aria-hidden="true"><span></span><span></span><span></span></span> Install v0.2.582</figcaption>
<pre tabindex="0"><code>r=https://github.com/sebastienrousseau/dotfiles/releases/download
curl -fsSL -o install.sh "$r/v0.2.582/dotfiles-install-0.2.582.sh"
sum=907b2b2b721b2483b9f57d6e944e2eeb9b8a7dd88034dcb98205be3e65c2d435
echo "$sum  install.sh" | shasum -a 256 -c - &amp;&amp; bash install.sh
dot doctor    &#35; then check the machine</code></pre>
</figure>
<div class="prose"><p>The installer fetches a checksum-verified chezmoi, clones the release to <code>~/.dotfiles</code>, applies it and puts <code>dot</code> on your <code>PATH</code>. Homebrew, Scoop, AUR, npm and Nix routes are in the <a href="https://doc.dotfiles.io/guides/INSTALL/">install guide</a>.</p></div>
</div>
</section>

<section class="os-band os-band-soft" id="platforms" aria-labelledby="platforms-h">
<div class="container prose">
<h2 id="platforms-h">Where it runs</h2>
<p>From the <a href="https://doc.dotfiles.io/reference/SUPPORT_MATRIX/">support matrix</a>.</p>
<h3>Operating systems</h3>
      <div class="table-wrap" tabindex="0" role="group" aria-label="Operating systems">
        <table>
          <thead><tr><th scope="col">System</th><th scope="col">Version</th><th scope="col">Architecture</th><th scope="col">Status</th></tr></thead>
          <tbody>
            <tr><td>macOS</td><td>14 (Sonoma) or later</td><td>Apple Silicon and Intel</td><td>Supported, CI tested on Apple Silicon</td></tr>
            <tr><td>Ubuntu</td><td>22.04 or later</td><td>x86_64 and aarch64</td><td>Supported, CI tested on 24.04 x86_64</td></tr>
            <tr><td>Debian</td><td>12 or later</td><td>x86_64</td><td>Supported</td></tr>
            <tr><td>WSL2</td><td>Ubuntu 22.04 or later</td><td>x86_64</td><td>Supported, with a clipboard bridge</td></tr>
            <tr><td>NixOS</td><td>23.11 or later</td><td>x86_64 and aarch64</td><td>Supported, via the Nix flake</td></tr>
            <tr><td>Windows</td><td>10 or 11</td><td>x86_64</td><td>PowerShell 7.5 or later, CI tested</td></tr>
            <tr><td>Fedora, Arch Linux</td><td>41 or later, rolling</td><td>x86_64</td><td>Community, not CI tested</td></tr>
          </tbody>
        </table>
      </div>
      <h3>Shells</h3>
      <div class="table-wrap" tabindex="0" role="group" aria-label="Shells">
        <table>
          <thead><tr><th scope="col">Shell</th><th scope="col">Minimum</th><th scope="col">Coverage</th></tr></thead>
          <tbody>
            <tr><td>zsh</td><td>5.8</td><td>Full</td></tr>
            <tr><td>bash</td><td>5.0 (3.2 for the dot CLI)</td><td>Full</td></tr>
            <tr><td>fish (default)</td><td>4.0</td><td>Core CLI and aliases</td></tr>
            <tr><td>nushell</td><td>0.98</td><td>Core CLI and aliases</td></tr>
            <tr><td>PowerShell</td><td>7.5</td><td>Core CLI and aliases</td></tr>
          </tbody>
        </table>
      </div>
</div>
</section>

<section class="faq band" id="questions" aria-labelledby="questions-heading">
<div class="container">
<h2 id="questions-heading" class="faq-title">Questions</h2>
<div class="faq-list">
<details class="faq-item"><summary>Where is the documentation?</summary><div class="faq-answer"><p>At <a href="https://doc.dotfiles.io/">doc.dotfiles.io</a>: guides, the <code>dot</code> command reference, architecture and security, and <a href="https://doc.dotfiles.io/manual/">the manual</a>.</p></div></details>
<details class="faq-item"><summary>Which shell do I get?</summary><div class="faq-answer"><p>Fish is the default login shell. Set <code>default_shell</code> to <code>zsh</code>, <code>fish</code> or <code>nu</code>; bash is configured either way.</p></div></details>
<details class="faq-item"><summary>Does it work on Windows?</summary><div class="faq-answer"><p>Through WSL2, and natively in PowerShell 7.5 or later, which has its own <code>dot</code> and aliases. It is also packaged for Scoop.</p></div></details>
<details class="faq-item"><summary>Who makes it, and how?</summary><div class="faq-answer"><p><a href="https://sebastienrousseau.com/about/" rel="author">Sebastien Rousseau</a> writes, signs and releases it, and is its only <a href="https://doc.dotfiles.io/MAINTAINERS/">maintainer</a>. AI tools help to draft the code and these pages; a commit made that way says so, and automated checks run on every change before he merges it.</p></div></details>
<details class="faq-item"><summary>Where do secrets go?</summary><div class="faq-answer"><p>Outside the repository. <code>dot secret</code> keeps them in the macOS Keychain, <code>pass</code>, or an age-encrypted local store.</p></div></details>
<details class="faq-item"><summary>Does it collect data?</summary><div class="faq-answer"><p>No. Telemetry is disabled by default, and this website loads nothing from a third party.</p></div></details>
<details class="faq-item"><summary>How do I remove it?</summary><div class="faq-answer"><p><code>dot config uninstall</code> removes what it installed, after asking you to confirm.</p></div></details>
<details class="faq-item"><summary>What licence is it under?</summary><div class="faq-answer"><p>Apache-2.0 or MIT, at your choice.</p></div></details>
</div>
</div>
</section>
