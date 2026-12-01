<h1 align="center">Hi, I'm Miles 👋</h1>

<p align="center">
  <b>CS @ Virginia Tech '29 · I build and ship full-stack apps, games, and hardware, with tests and docs you can check.</b><br>
  <sub>Open to <b>Summer 2027 internships</b></sub>
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/miles-dantonio"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge" alt="LinkedIn"></a>
  <a href="mailto:milesjdantonio@gmail.com"><img src="https://img.shields.io/badge/Email-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Email"></a>
</p>

### The short version

| Claim | Proof |
|---|---|
| I ship things people use | 4 live apps below, plus a [public beta of Schmoll Crossword](https://schmollcrossword.com) with 10 testers |
| I deliver on a deadline | **2nd Place + Best Use of Gemma** at a Google Developer Group hackathon as lead dev of [TerraSim](https://github.com/milesjdantonio/TerraSim) (69 of its 86 commits) |
| I test my work | 117 JUnit + 240+ Vitest/Playwright tests in [Rhythm Architect](https://github.com/milesjdantonio/RhythmArchitect#tests), 118 JUnit tests in [Schmoll Crossword](https://github.com/milesjdantonio/SchmollCrossword/tree/main/src/test/java/com/crossword), [CI with a PostGIS test database](https://github.com/milesjdantonio/TerraSim/blob/main/.github/workflows/ci.yml) in TerraSim |
| I explain my decisions | [Architecture](https://github.com/milesjdantonio/HokieBikeRack/blob/main/docs/ARCHITECTURE.md), [security](https://github.com/milesjdantonio/HokieBikeRack/blob/main/docs/SECURITY.md), and [hardware decision](https://github.com/milesjdantonio/HokieBikeRack/blob/main/docs/HARDWARE_DECISIONS.md) docs, and a [written reflection](https://github.com/milesjdantonio/RhythmArchitect/blob/main/Deliverable5_IndividualWriteups/Miles_WriteUp.md) on what I'd design differently |

---

### Projects, with receipts

<table>
<tr>
<td width="38%" valign="top">
<a href="https://rhythmarchitect-frontend.onrender.com"><img src="assets/rhythm-architect.jpg" alt="Rhythm Architect main menu"></a>
</td>
<td valign="top">

#### [Rhythm Architect](https://rhythmarchitect-frontend.onrender.com)

Turns any song into a playable 4-lane rhythm game chart, with the analysis running in your browser.

**Hard part:** We first planned to have an LLM write the note charts, but they weren't accurate enough to play. I switched to signal processing: SuperFlux onset detection in a Web Worker, plus a trained charting model. That meant measuring tab-audio capture delay and lining it up with the YouTube player's timeline.

**My role:** Team of 4. I wrote about 120 of the 147 commits across the frontend, backend, and mapping pipeline.

**Proof:** [Live demo](https://rhythmarchitect-frontend.onrender.com) · [How mapping works](https://github.com/milesjdantonio/RhythmArchitect#how-mapping-works) · [Test suite (JUnit, Vitest, Playwright)](https://github.com/milesjdantonio/RhythmArchitect#tests) · [API docs](https://github.com/milesjdantonio/RhythmArchitect/blob/main/docs/api.md)

<sub>TypeScript · React · Three.js · Web Workers · Java · Spring Boot · Supabase</sub>
</td>
</tr>

<tr>
<td width="38%" valign="top">
<a href="https://terrasim.house"><img src="assets/terrasim.jpg" alt="TerraSim showing an AI-designed house on a lot in Blacksburg, Virginia"></a>
</td>
<td valign="top">

#### [TerraSim](https://terrasim.house) 🏆

Outline a lot on a 3D map and get an AI floor plan, a furnished 3D walkthrough, and cost estimates. **2nd Place + Best Use of Gemma.**

**Hard part:** AI generation is slow and can fail partway through. The Go account API records each job in Postgres and claims it with a renewable lease. Jobs keep running if you close the tab, interrupted jobs can be picked up again, and the database stops a job from being completed twice.

**My role:** Lead developer on the team (69 of 86 commits, built in one hackathon weekend).

**Proof:** [Live demo](https://terrasim.house) · [Architecture](https://github.com/milesjdantonio/TerraSim#architecture) · [CI: go vet, race-detector tests, PostGIS integration](https://github.com/milesjdantonio/TerraSim/blob/main/.github/workflows/ci.yml) · [Responsible AI notes](https://github.com/milesjdantonio/TerraSim#responsible-ai-and-development)

<sub>Go · PostgreSQL/PostGIS · JavaScript · Three.js · MapLibre · Firebase Auth · Gemma</sub>
</td>
</tr>

<tr>
<td width="38%" valign="top">
<a href="https://schmollcrossword.com"><img src="assets/schmoll-crossword.jpg" alt="Schmoll Crossword home screen"></a>
</td>
<td valign="top">

#### [Schmoll Crossword](https://schmollcrossword.com)

A free crossword game with daily puzzles, unlimited puzzles, and a 15-world campaign. Solo project, live on its own domain.

**Hard part:** Generating fillable grids fast. A backtracking solver always fills the slot with the fewest candidate words next, and looks up patterns in a letter tree. Seeded generation means everyone gets the same daily. Claude writes the clues and a second pass reviews them. Each daily is generated once and cached, so most of the game makes no API calls.

**My role:** Everything: design, backend, frontend, hosting, and a 10-person public beta.

**Proof:** [Play it](https://schmollcrossword.com) · [How the puzzles are made](https://github.com/milesjdantonio/SchmollCrossword#how-the-puzzles-are-made) · [118 JUnit tests, including a solver speed test](https://github.com/milesjdantonio/SchmollCrossword/tree/main/src/test/java/com/crossword)

<sub>Java · Spring Boot · JavaScript · Claude API · Docker</sub>
</td>
</tr>

<tr>
<td width="38%" valign="top">
<a href="https://hokiebikerack.onrender.com"><img src="assets/hokiebikerack.jpg" alt="HokieBikeRack home screen"></a>
</td>
<td valign="top">

#### [HokieBikeRack](https://hokiebikerack.onrender.com)

A smart bike rack prototype. NFC cards unlock a servo latch, shaking the rack sets off an alarm, and staff, police, and admins each get a live dashboard.

**Hard part:** Making a lock that fails safe. The rack decides locally and denies everyone when it has no key or enrolled cards. Raw card IDs are never stored, only an HMAC reference, and tamper events never move the lock. Midway through, we moved from an ESP32 to an Arduino Uno. The website's Rack Model page runs the real firmware on an emulated Uno, so you can try it without the hardware.

**My role:** Team build. All 117 commits (firmware, backend, website) are mine.

**Proof:** [Live dashboard](https://hokiebikerack.onrender.com) · [Architecture](https://github.com/milesjdantonio/HokieBikeRack/blob/main/docs/ARCHITECTURE.md) · [Security model](https://github.com/milesjdantonio/HokieBikeRack/blob/main/docs/SECURITY.md) · [Status and test results](https://github.com/milesjdantonio/HokieBikeRack/blob/main/docs/PROJECT_STATUS.md) (45 firmware, 53 model, 23 backend integration tests)

<sub>C++ (Arduino) · Java · Spring Boot · PostgreSQL · Flyway</sub>

<sub>Known limits: not a certified lock; cloned UID cards aren't blocked. Clone-resistant cards are on the roadmap.</sub>
</td>
</tr>
</table>

<sub>The Render-hosted demos sleep when idle, so the first load can take up to a minute.</sub>

---

### Skills, and where to see them

| Skill | Where it's shown |
|---|---|
| **Java / Spring Boot** | REST backends in [Rhythm Architect](https://github.com/milesjdantonio/RhythmArchitect), [Schmoll Crossword](https://github.com/milesjdantonio/SchmollCrossword), and [HokieBikeRack](https://github.com/milesjdantonio/HokieBikeRack) |
| **TypeScript / React** | [Rhythm Architect](https://github.com/milesjdantonio/RhythmArchitect) frontend, Web Worker audio pipeline, Three.js visuals |
| **Go + PostgreSQL** | [TerraSim](https://github.com/milesjdantonio/TerraSim) account API and design service, durable job leases, PostGIS |
| **Algorithms** | [Crossword grid solver](https://github.com/milesjdantonio/SchmollCrossword#how-the-puzzles-are-made) (backtracking, fewest-candidates heuristic, trie) |
| **Embedded (C++)** | [HokieBikeRack firmware](https://github.com/milesjdantonio/HokieBikeRack): NFC, servo, accelerometer, EEPROM, watchdog |
| **AI integration** | Gemma in [TerraSim](https://github.com/milesjdantonio/TerraSim), Claude in [Schmoll Crossword](https://github.com/milesjdantonio/SchmollCrossword), and choosing not to use an LLM in [Rhythm Architect](https://github.com/milesjdantonio/RhythmArchitect#how-mapping-works) |
| **Testing & CI** | JUnit, Vitest, Playwright, Go race-detector tests, [GitHub Actions](https://github.com/milesjdantonio/TerraSim/blob/main/.github/workflows/ci.yml) |

---

### Now

- 🔭 Building a big update to **Schmoll Crossword** and polishing **Rhythm Architect**
- 🎢 Before CS, I ran rides at Kings Dominion, including dispatching 32-rider trains on the Dominator coaster.

<p align="center">
  <a href="https://www.linkedin.com/in/miles-dantonio">LinkedIn</a> · <a href="mailto:milesjdantonio@gmail.com">milesjdantonio@gmail.com</a>
</p>
