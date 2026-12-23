<!-- The images are drawn by film/render.py from data/. Do not edit the SVG files by hand. -->

<a href="https://rizkyagungn.netlify.app"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/negative/hero.svg"><img src="assets/print/hero.svg" alt="Rizky Agung Nurbaskoro. Software, applied AI, product. A rose with one petal for each recent day with contributions." width="100%"></picture></a>

<p align="center">
<a href="https://rizkyagungn.netlify.app"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/negative/link-portfolio.svg"><img src="assets/print/link-portfolio.svg" alt="Portfolio and CV" height="40"></picture></a>
<a href="https://linkedin.com/in/rizkyaan"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/negative/link-linkedin.svg"><img src="assets/print/link-linkedin.svg" alt="LinkedIn" height="40"></picture></a>
<a href="mailto:rizky.nurbaskoro@gmail.com"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/negative/link-email.svg"><img src="assets/print/link-email.svg" alt="Email" height="40"></picture></a>
</p>

I'm a Computer Science graduate who builds the platform, trains the model and works out what the product needs. The rose is my GitHub activity: every petal is a day I contributed, brighter when it was a busy one.

> [!IMPORTANT]
> I'm based in Indonesia and available from **4 January 2027**.

<a href="https://github.com/rizkyagungnurbaskoro?tab=overview"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/negative/camera.svg"><img src="assets/print/camera.svg" alt="A film camera showing my contributions, active days and merged pull requests. The lens has one blade for each weekday." width="100%"></picture></a>

<p align="center"><sub>Live from GitHub, redrawn every day. The seven blades are the days of the week: the longer the blade, the more I got done.</sub></p>

## Contact sheet

<a href="https://github.com/rizkyagungnurbaskoro/FYP-F1-PitStop-Optimization"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/negative/pitwall.svg"><img src="assets/print/pitwall.svg" alt="Frame 1: Pitwall" width="50%"></picture></a><a href="https://github.com/rizkyagungnurbaskoro/atlas"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/negative/atlas.svg"><img src="assets/print/atlas.svg" alt="Frame 2: Atlas" width="50%"></picture></a><a href="https://github.com/rizkyagungnurbaskoro/beanlog"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/negative/beanlog.svg"><img src="assets/print/beanlog.svg" alt="Frame 3: BeanLog" width="50%"></picture></a><a href="https://github.com/rizkyagungnurbaskoro/brew-bench"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/negative/brew-bench.svg"><img src="assets/print/brew-bench.svg" alt="Frame 4: Brew Bench" width="50%"></picture></a>

The date burned into each photo is its last commit.

1. **[Pitwall](https://github.com/rizkyagungnurbaskoro/FYP-F1-PitStop-Optimization)** helps decide when a Formula 1 car should pit, and shows why. Trained on 129,000+ laps from seven seasons, it improved F1-score by 15.6% over a telemetry-only baseline.[^1] **Silver Medal, iFYPX 2026.**<br>`XGBoost` `SHAP` `FastAPI` `Next.js`
2. **[Atlas](https://github.com/rizkyagungnurbaskoro/atlas)** is a self-hosted platform for running containers on one machine. If a new version never becomes ready, the previous one comes back by itself. [Get the latest release](https://github.com/rizkyagungnurbaskoro/atlas/releases/latest).<br>`Go` `Docker` `Nginx` `Next.js`
3. **[BeanLog](https://github.com/rizkyagungnurbaskoro/beanlog)** is a coffee journal for beans, versioned recipes, tastings and stock. Each account has a private workspace, and a retried request never deducts the same dose twice.<br>`FastAPI` `React` `TypeScript` `PostgreSQL`
4. **[Brew Bench](https://github.com/rizkyagungnurbaskoro/brew-bench)** is an iOS app with 24 V60, Hario Switch and espresso recipes that adjust to your dose, roast and ratio. It works offline and syncs between devices.<br>`SwiftUI` `SwiftData` `Vapor` `JavaScript`

Three of them are built to work together:

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#F4709B", "primaryTextColor": "#2B0817", "primaryBorderColor": "#A30D43", "lineColor": "#D42A66", "edgeLabelBackground": "#FFE9EF", "tertiaryTextColor": "#2B0817"}}}%%
flowchart LR
  brew["Brew Bench<br/>brew on the phone"] -->|"syncs brews"| bean["BeanLog<br/>keeps the journal"]
  atlas["Atlas<br/>deploys and routes"] -->|"planned beta host"| bean
```

## Loaded with

<a href="https://github.com/rizkyagungnurbaskoro?tab=repositories"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/negative/languages.svg"><img src="assets/print/languages.svg" alt="Languages by share of the program code in my public repositories" width="100%"></picture></a>

<p align="center"><sub>The more film is out, the more of my public code is in that language. Markup, templates, build files and notebooks are not counted.</sub></p>

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/negative/kit.svg"><img src="assets/print/kit.svg" alt="Tools I use: FastAPI, React, Next.js, SwiftUI, Vapor, PostgreSQL, Docker, Nginx, GitHub Actions, Git, Jira, Scrum, XGBoost, scikit-learn, pandas, SHAP, Power BI and Google Analytics" width="100%"></picture>

## Fresh from the darkroom

<!-- fresh:start -->
- `2026-12-22` **atlas** [build&#58; require Go 1.27.5 for the encoding/json security fix](https://github.com/rizkyagungnurbaskoro/atlas/pull/40)
- `2026-11-28` **atlas** [Released v0.2.1](https://github.com/rizkyagungnurbaskoro/atlas/releases/tag/v0.2.1)
- `2026-11-28` **atlas** [docs&#58; public README, dashboard screenshots and v0.2.1 release notes](https://github.com/rizkyagungnurbaskoro/atlas/pull/38)
- `2026-11-28` **atlas** [chore&#58; repository cleanup before publication](https://github.com/rizkyagungnurbaskoro/atlas/pull/39)
<!-- fresh:end -->

**Still in the developer tray**

- [x] Pitwall: Silver Medal at iFYPX 2026
- [x] Atlas: v0.2.1 released for Linux and macOS
- [ ] BeanLog: open the closed beta
- [ ] Brew Bench: first run on a real iPhone

## Experience

**Product Owner Intern, Maxis** · Hotlink mobile app · March to September 2026

- Analyzed 244,000+ customer feedback responses, which informed a roadmap recommendation approved by senior management.
- Built a five-view customer intelligence dashboard in React.
- Broke a revamp epic into 14 Jira stories with acceptance criteria, and ran 69 UAT test cases.

**Bachelor of Computer Science (Hons.)** · Universiti Putra Malaysia · 2026

<details>
<summary><b>Certifications, and the full tool list as text</b></summary>
<br>

| Area | What I use |
| :-- | :-- |
| Engineering | Go, Python, TypeScript, Java, SQL, Swift, FastAPI, React, Next.js, SwiftUI, Vapor, PostgreSQL, Docker, Nginx, Git, GitHub Actions |
| Data and AI | XGBoost, scikit-learn, pandas, SHAP, Power BI, Google Analytics |
| Product | Scrum, Jira, requirements, UAT, product analytics |

- [Professional Scrum Product Owner I](https://www.credly.com/badges/4e47b1ce-d088-4a12-952c-88ea68a8f78f), Scrum.org
- [AWS Academy Cloud Foundations](https://www.credly.com/badges/a92888b4-a8f4-4911-8e0b-287b9980b6f4)
- Google Foundations of Cybersecurity

</details>

<details>
<summary><b>How the rose grows</b></summary>
<br>

Petal $n$ of $N$ is one active day, the oldest in the heart and the newest outside. Each one turns by the golden angle, the same angle many real flowers use, so no two petals line up:

$$\theta_n = n \times 137.5^\circ \qquad r_n = R \left(0.17 + 0.83 \left(\tfrac{n}{N}\right)^{0.72}\right)$$

[A script](film/render.py) draws it as plain SVG, and [a workflow](.github/workflows/develop.yml) redraws it every day. In dark mode you see the negative, in light mode the print. There is also [a 3D rose you can turn around](assets/rose.stl).

</details>

## Leave a rose

<a href="https://github.com/rizkyagungnurbaskoro/rizkyagungnurbaskoro/issues/new?title=Leave+a+rose&body=Press+Create+and+your+rose+joins+the+guest+roll+in+about+a+minute."><picture><source media="(prefers-color-scheme: dark)" srcset="assets/negative/garden.svg"><img src="assets/print/garden.svg" alt="The guest roll: roses left by visitors" width="100%"></picture></a>

<p align="center">
<a href="https://github.com/rizkyagungnurbaskoro/rizkyagungnurbaskoro/issues/new?title=Leave+a+rose&body=Press+Create+and+your+rose+joins+the+guest+roll+in+about+a+minute."><picture><source media="(prefers-color-scheme: dark)" srcset="assets/negative/link-leave-a-rose.svg"><img src="assets/print/link-leave-a-rose.svg" alt="Leave a rose" height="40"></picture></a>
</p>

<p align="center"><sub>It opens a prefilled issue. Press Create, and a rose with your username appears here in about a minute. The roll shows the 18 newest.</sub></p>

[^1]: Tested on races the model had never seen, using race-wise GroupKFold.
