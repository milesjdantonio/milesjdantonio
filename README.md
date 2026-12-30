<h1 align="center">Hi, I'm Miles 👋</h1>

<p align="center">
  <b>Miles D'Antonio, CS @ Virginia Tech '29.</b> I build full-stack apps, games, and hardware in Java, TypeScript, Go, and C++.<br>
  Looking for <b>Summer 2027 internships</b>.
</p>

<p align="center">
  🏆 2nd Place and Best Use of Gemma at a Google Developer Group hackathon · 🎮 <a href="https://schmollcrossword.com">Schmoll Crossword</a> is live
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/miles-dantonio"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge" alt="LinkedIn"></a>
  <a href="mailto:milesjdantonio@gmail.com"><img src="https://img.shields.io/badge/Email-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Email"></a>
</p>

## Best Projects

### HeyVega

<img src="assets/in-progress.svg" alt="In progress. The repo goes public February 1, 2027." height="28">

<img src="assets/heyvega.svg" width="100%" alt="ASCII animation of six things to ask Vega for. Each time, a ball of teal light opens, swirls and outlines something real, and the scene grows out of it: a rainbow spiral on a tree that flies to a closed fist, a castle where two players fight as ice and fire, two-player Battleship on a pool table, Connect 4 on a garage door with buttons to press, a cardboard box that becomes a treasure chest, and lines that show where a pool shot will go.">

**Pick one to watch:**

<details name="vega">
<summary>🌈 Light spiral</summary>
<img src="assets/vega/tree.svg" width="100%" alt="ASCII animation: a rainbow spiral winds around a tree, then flies to a closed fist.">
</details>
<details name="vega">
<summary>🏰 Castle battle</summary>
<img src="assets/vega/castle.svg" width="100%" alt="ASCII animation: two players fight on a castle wall as ice and fire warriors that copy their moves.">
</details>
<details name="vega">
<summary>🚢 Battleship</summary>
<img src="assets/vega/battleship.svg" width="100%" alt="ASCII animation: a pool table becomes two boards with a divider, and players call out squares until a battleship sinks.">
</details>
<details name="vega">
<summary>🔴 Connect 4</summary>
<img src="assets/vega/connect4.svg" width="100%" alt="ASCII animation: a garage door becomes the board, with a button to press under each column.">
</details>
<details name="vega">
<summary>💰 Treasure chest</summary>
<img src="assets/vega/chest.svg" width="100%" alt="ASCII animation: a cardboard box becomes a treasure chest that opens when someone knocks.">
</details>
<details name="vega">
<summary>🎱 Pool shot</summary>
<img src="assets/vega/pool.svg" width="100%" alt="ASCII animation: lines show where a pool shot will go, Vega marks where to hit, and the ball drops.">
</details>

**The idea:** tell light how to behave. Point a projector and a depth camera at something real, then say what you want to see and how it should react to you: "Hey Vega, make a rainbow spiral around that tree. When I close my fist, bring it to my hand."

**Where it is:** I'm starting the real build from scratch this spring, with my own design. A proof of concept, Castle Battle, came first: a Kinect follows two people, and two armored warriors on the wall copy their moves and fight, ice against fire. The animation shows what I'm aiming for: six things to ask Vega for, one after another. The repo is private for now and goes public on February 1, 2027.

<sub>Proof of concept: C++ · WebGL · Kinect v2 · Projection mapping<br>Planned: Claude API · Voice control · Arduino</sub>

### [Schmoll Crossword](https://schmollcrossword.com)

<a href="https://schmollcrossword.com"><img src="assets/crossword.svg" width="100%" alt="ASCII animation: a five by five crossword solved one word at a time. Each finished word flies at a boss, and three bosses are knocked out."></a>

**Official release: January 5, 2027.** You can already play v0.9.6.

A free crossword game: five new puzzles a day, a puzzle builder, and a 15-world campaign where you race bosses to finish the grid. A solo project, from design to hosting, built with AI assistance.

**Hard part:** Generating fillable grids fast. A backtracking solver always fills the slot with the fewest candidate words next, and looks up patterns in a trie. Seeded generation means everyone gets the same daily.

**Links:** [Play it](https://schmollcrossword.com) · [Code](https://github.com/milesjdantonio/SchmollCrossword) · [How the puzzles are made](https://github.com/milesjdantonio/SchmollCrossword#how-the-puzzles-are-made) · [220+ JUnit tests](https://github.com/milesjdantonio/SchmollCrossword/tree/main/src/test/java/com/crossword) and 600+ front-end tests, [run on every push](https://github.com/milesjdantonio/SchmollCrossword/blob/main/.github/workflows/test.yml)

<sub>Java · Spring Boot · TypeScript · React · PixiJS · Claude API · Docker</sub>

### [TerraSim](https://terrasim.house)

<img src="assets/award-second.svg" alt="2nd Place, Google Developer Group hackathon" height="28"> <img src="assets/award-gemma.svg" alt="Best Use of Gemma, Google Developer Group hackathon" height="28">

<a href="https://terrasim.house"><img src="assets/terrasim.svg" width="100%" alt="ASCII animation: green hills, a lot outlined in gold, a floor plan, and a house that rises from it and turns in 3D."></a>

Outline a lot on a 3D map and get an AI floor plan, a furnished 3D walkthrough, and cost estimates. I was the lead developer: 69 of 86 commits, in one hackathon weekend.

**Hard part:** AI generation is slow and can fail partway through. The Go API records each job in Postgres and claims it with a renewable lease, so in the full-stack version a job keeps running if you close the tab, and the database stops it from being completed twice. The live demo is the simpler version, without accounts.

**Links:** [Live demo](https://terrasim.house) · [Code](https://github.com/milesjdantonio/TerraSim) · [Architecture](https://github.com/milesjdantonio/TerraSim#architecture)

<sub>Go · PostgreSQL/PostGIS · JavaScript · Three.js · MapLibre · Firebase Auth · Gemma</sub>

<details>
<summary>🔧 To do: turn on sign-in for the live demo</summary>
<br>

Sign-in works when you run the full version locally. The live demo only runs the website and the design service, so there's no login provider, account API, or database behind it yet.

1. Create a Firebase project, turn on email and password sign-in, and add `terrasim.house` to its authorized domains.
2. Create a hosted PostgreSQL database with PostGIS, and run the migrations from `storage-service` (`go run ./cmd/migrate`).
3. Deploy `storage-service` as a second Render service. Set `APP_ENV=production`, `DATABASE_URL`, `FIREBASE_PROJECT_ID`, Google application default credentials, and `ALLOWED_ORIGINS=https://terrasim.house`. Leave `FIREBASE_AUTH_EMULATOR_HOST` unset.
4. Set `GENERATION_URL` on the account API to the design service's address, and give both services the same `GENERATION_SERVICE_TOKEN` (at least 32 characters).
5. In `website/js/config.js`, set the live values of `storageBaseUrl` (the account API's address) and `auth.apiKey` (Firebase's public web key). Keep every private key out of that file.
6. Test it on the live site: sign up, save a building, reload, and sign in from another browser. Then remove the "Sign-in is not available" note from TerraSim's README, and this one.

</details>

## More Projects

### [Rhythm Architect](https://rhythmarchitect.online)

<a href="https://rhythmarchitect.online"><img src="assets/rhythm-architect.jpg" width="480" alt="Rhythm Architect in the middle of a song: notes falling down four neon lanes, two hits landing, and a 100-note combo"></a>

Turns a song from YouTube into a playable 4-lane rhythm game chart, with the analysis running in your browser. A team project; I wrote 131 of the 161 commits, across the frontend, backend, and mapping pipeline.

**Hard part:** We first planned to have Claude write the note charts, but that wasn't going to be accurate enough to play. Now the game listens to the recording itself: a Web Worker finds the beats and note attacks, and Ensomi R2, an open-source AI model that runs in the browser, writes the chart. That meant measuring tab-audio capture delay and lining it up with the YouTube player's timeline.

**Links:** [Play it](https://rhythmarchitect.online) (desktop Chrome or Edge) · [Code](https://github.com/milesjdantonio/RhythmArchitect) · [How mapping works](https://github.com/milesjdantonio/RhythmArchitect#how-mapping-works) · [Tests](https://github.com/milesjdantonio/RhythmArchitect#tests)

<sub>TypeScript · React · Three.js · Web Workers · Java · Spring Boot · Supabase</sub>

### [HokieBikeRack](https://hokiebikerack.onrender.com)

<a href="https://hokiebikerack.onrender.com"><img src="assets/hokiebikerack.jpg" width="480" alt="HokieBikeRack home screen"></a>

A smart bike rack prototype. NFC cards unlock a servo latch, shaking the rack sets off an alarm, and staff, police, and admins each get a live dashboard. A team project; I wrote the firmware, backend, and website.

**Hard part:** Making a lock that fails secure. The rack decides locally and denies everyone when it has no key or enrolled cards. Raw card IDs are never stored, only an HMAC reference, and tamper events never move the lock. The website's Rack Model page runs the real firmware on an emulated Uno, so you can try it without the hardware.

**Links:** [Live dashboard](https://hokiebikerack.onrender.com) · [Code](https://github.com/milesjdantonio/HokieBikeRack) · [Architecture](https://github.com/milesjdantonio/HokieBikeRack/blob/main/docs/ARCHITECTURE.md) · [Security model](https://github.com/milesjdantonio/HokieBikeRack/blob/main/docs/SECURITY.md) · [Test results](https://github.com/milesjdantonio/HokieBikeRack/blob/main/docs/PROJECT_STATUS.md)

<sub>C++ (Arduino) · Java · Spring Boot · PostgreSQL · Flyway</sub>

<sub>Known limits: it isn't a certified lock, cloned UID cards aren't blocked, and the public demo has no login. Some demos sleep when idle, so the first load can take up to a minute.</sub>

## Skills, and Where to See Them

| Skill | Where it's shown |
|---|---|
| **Java / Spring Boot** | Backends for Schmoll Crossword, Rhythm Architect, and HokieBikeRack |
| **TypeScript / React** | Schmoll Crossword and Rhythm Architect frontends |
| **Go + PostgreSQL** | TerraSim's account API: durable job leases, PostGIS |
| **Embedded C++** | HokieBikeRack firmware: NFC, servo, accelerometer, EEPROM, watchdog |
| **Testing** | JUnit, Vitest, Playwright, and Go race-detector tests |

I build with AI coding tools.

## Now

- 🔭 Building **HeyVega**, and getting **Schmoll Crossword** ready for more players
- 🎢 Before CS, I ran rides at Kings Dominion, including dispatching 32-rider trains on the Dominator coaster

<p align="center">
  <a href="https://www.linkedin.com/in/miles-dantonio">LinkedIn</a> · <a href="mailto:milesjdantonio@gmail.com">milesjdantonio@gmail.com</a>
</p>
