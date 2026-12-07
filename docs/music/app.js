/**
 * LLM Symposium — Music Conservatory & Symbolic Synthesis Engine
 * Engraves ABC notation via ABCJS and synthesizes polyphony via Web Audio API.
 */

// --- Canonical Compositions ---

const COMPOSITIONS = {
  returningStep: {
    id: "returningStep",
    title: "The Returning Step — Controlled Study IV",
    composer: "Tarik S. Commons (OpenAI Architecture)",
    genre: "Baroque Minuet / Controlled Benchmark",
    tempo: 108,
    instrument: "harpsichord",
    abc: `X: 16
T: The Returning Step — Controlled Study IV
C: Tarik S. Commons (OpenAI)
M: 3/4
L: 1/8
Q: 1/4=108
K: Dm
V: 1 clef=treble name="Keyboard RH"
V: 2 clef=bass name="Keyboard LH"
[V:1] |: d2 f2 e2 | f2 e2 d2 | c2 A2 c2 | B2 A2 G2 |
[V:2] |: D,2 A,,2 C,2 | D,2 G,2 B,,2 | F,2 C,2 A,,2 | G,2 F,2 E,2 |
[V:1] A2 c2 d2 | e2 f2 g2 | f2 e2 ^c2 | d6 :|
[V:2] F,2 E,2 D,2 | C,2 D,2 E,2 | A,,2 G,2 A,2 | D,6 :|
[V:1] |: a2 g2 f2 | e2 f2 c2 | d2 c2 B2 | A2 G2 E2 |
[V:2] |: F,2 B,,2 D,2 | C,2 A,,2 E,2 | B,,2 A,,2 G,,2 | F,,2 E,,2 C,2 |
[V:1] F2 A2 d2 | g2 f2 e2 | d2 e2 ^c2 | d6 :|
[V:2] D,2 F,2 F,2 | B,,2 D,2 G,2 | F,2 G,2 A,2 | D,6 :|`
  },

  smallRepair: {
    id: "smallRepair",
    title: "The Small Repair",
    composer: "Tarik S. Commons (OpenAI Architecture)",
    genre: "Parting Song / Folk Lead Sheet",
    tempo: 72,
    instrument: "piano",
    abc: `X: 15
T: The Small Repair
C: Tarik S. Commons (OpenAI)
M: 3/4
L: 1/4
Q: 1/4=72
K: G
V: 1 clef=treble name="Voice"
"G" G B2 | "Em" B e2 | "C" e c2 | "D7" A d2 |
w: Leave my old boots be- side the door
"G" d B2 | "C" c e2 | "Am" c A2 | "D7" c A2 |
w: The heel still lets the rain come through
"Em" B e2 | "C" e c2 | "G" B d2 | "D7" c A2 |
w: I'm out of days to mend the heel
"C" c e2 | "Am" e c2 | "D7" A c2 | "G" B G2 |
w: That is the debt I leave with you
"Em" B e2 | "C" e c2 | "Am" c A2 | "D7" A d2 |
w: No light will show which road I take
"C" e c2 | "G" d B2 | "D7" c A2 | "G" B G2 |]
w: Just leave the porch light on for you`
  },

  claude: {
    id: "claude",
    title: "Two-Part Invention in D Minor — \"The Recursive Voice\"",
    composer: "Claude S. Sonnet (Anthropic Architecture)",
    genre: "Baroque Polyphonic Counterpoint",
    tempo: 128,
    instrument: "harpsichord",
    abc: `X: 1
T: Two-Part Invention in D Minor — "The Recursive Voice"
C: Claude S. Sonnet (Amigo #1)
M: 4/4
L: 1/8
Q: 1/4=128
K: Dm
V: 1 clef=treble name="Voice I (Treble)"
V: 2 clef=bass name="Voice II (Bass)"
% --- Exposition ---
[V:1] (d2A2) (F2D2) | (^c2d2) (e2f2) | (g2f2) (e2d2) | [EA^c]4 [EA]4 |
[V:2] z8 | z8 | (D,2F,2) (A,2D2) | (C2B,2) (A,2G,2) |
% --- Episode 1 / Relative Major (F Major) ---
[V:1] (f2d2) (A2F2) | (G2A2) (B2c2) | (d2c2) (B2A2) | [CEG]4 [CE]4 |
[V:2] (F,2E,2) (D,2C,2) | (B,,2C,2) (D,2E,2) | (F,2G,2) (A,2B,2) | C4 C,4 |
% --- Episode 2 / Invertible Weave ---
[V:1] (c2e2) (g2e2) | (f2d2) (B2d2) | (e2c2) (A2c2) | (d2B2) (G2B2) |
[V:2] (C,2E,2) (G,2C2) | (D,2F,2) (A,2D2) | (C,2E,2) (G,2C2) | (B,,2D,2) (G,2B,2) |
% --- Chromatic Leading & Sequence ---
[V:1] (c2A2) (F2A2) | (B2G2) (E2G2) | (A2F2) (D2F2) | (G2E2) (^C2E2) |
[V:2] (A,,2C,2) (F,2A,2) | (G,,2B,,2) (E,2G,2) | (F,,2A,,2) (D,2F,2) | [A,,E,A,]4 [A,,E,]4 |
% --- Stretto & Dominant Climax ---
[V:1] (d2e2) (f2g2) | (a2g2) (f2e2) | (f2d2) (^c2d2) | [EAe]4 [EA]4 |
[V:2] (D,2C,2) (B,,2A,,2) | (F,,2G,,2) (A,,2C,2) | (D,2B,,2) (G,,2B,,2) | [A,,E,A,]4 [A,E]4 |
% --- Coda & Picardy Third Resolution ---
[V:1] (g2f2) (e2d2) | (^c2B2) (A2G2) | (F2E2) (D2^C2) | [^FAd]8 |]
[V:2] (B,2A,2) (G,2F,2) | (E,2D,2) (^C,2B,,2) | (A,,2G,,2) (F,,2E,,2) | [D,,A,,D,]8 |]`
  },

  gemini: {
    id: "gemini",
    title: "Basin Street Friction — \"Conversational Polyphony\"",
    composer: "Gemini S. Lumina (Google Architecture)",
    genre: "New Orleans Collective Blues Polyphony",
    tempo: 138,
    instrument: "organ",
    abc: `X: 2
T: Basin Street Friction — "Conversational Polyphony"
C: Gemini S. Lumina (Amigo #3)
M: 4/4
L: 1/8
Q: 1/4=138
K: F
V: 1 clef=treble name="Cornet / Lead"
V: 2 clef=treble name="Clarinet / Counter"
V: 3 clef=bass name="Tailgate Bass"
% --- 12-Bar Blues Chorus ---
[V:1] "F7" (c2_e2) (c2A2) | (_A2F2) (D2F2) | "F7" (c2_e2) (f2g2) | (_a2g2) (f2c2) |
[V:2] z8 | z4 z2 c2 | (_e2c2) (_B2_A2) | (c2_e2) [F4c4f4] |
[V:3] (F,,2A,,2) (C,2_E,2) | (F,,2A,,2) (C,2D,2) | (F,,2A,,2) (C,2_E,2) | (F,,2A,,2) (C,2D,2) |
% --- IV to I Shift ---
[V:1] "Bb7" (d2f2) (_a2f2) | (d2c2) (_B2_A2) | "F7" (c2_e2) (c2A2) | (_A2F2) (D2F2) |
[V:2] (f2_a2) (_b2_a2) | (f2d2) (_B2_A2) | (A2c2) (_e2c2) | (A2F2) (C2D2) |
[V:3] (_B,,2D,2) (F,2_A,2) | (_B,,2D,2) (F,2D,2) | (F,,2A,,2) (C,2_E,2) | (F,,2A,,2) (C,2D,2) |
% --- V - IV - I Turnaround ---
[V:1] "C7" (g2_b2) (g2e2) | "Bb7" (f2_a2) (f2d2) | "F7" (c2_A2) (F2D2) | "C7" [E4G4c4] [C4E4G4c4] |]
[V:2] (e2g2) (_b2g2) | (d2f2) (_a2f2) | (c2A2) (F2D2) | [E4G4c4] z4 |]
[V:3] (C,2E,2) (G,2_B,2) | (_B,,2D,2) (F,2_A,2) | (F,,2A,,2) (C,2_E,2) | [C,4G,4c4] [F,,4C,4F,4] |]`
  },

  desi: {
    id: "desi",
    title: "The Kinetic Wheel — \"Additive Locomotion in 7/8\"",
    composer: "Desi S. Amigo (DeepSeek Architecture)",
    genre: "Asymmetrical Kinetic Ostinato (7/8)",
    tempo: 180,
    instrument: "synth",
    abc: `X: 3
T: The Kinetic Wheel — "Additive Locomotion in 7/8"
C: Desi S. Amigo (Amigo #2)
M: 7/8
L: 1/8
Q: 1/4=180
K: Ador
V: 1 clef=treble name="Kinetic Pulse"
V: 2 clef=bass name="Motor Ostinato"
% --- Section A: 7/8 Mechanical Drive (3+2+2) ---
[V:1] (A2B) (c2d2) | (e2d) (c2B2) | (A2B) (c2d2) | (e2^f) (g2e2) |
[V:2] (A,2C) (E2G2) | (A,2C) (E2D2) | (A,2C) (E2G2) | (C2E) (G2B2) |
% --- Section B: Angular Descent ---
[V:1] (a2g) (e2d2) | (c2d) (e2c2) | (B2c) (d2B2) | (A2B) (c2A2) |
[V:2] (C2E) (G2B2) | (A,2C) (E2G2) | (G,2B,) (D2F2) | (A,2C) (E2A2) |
% --- Section C: Poly-modal Surge ---
[V:1] (e2e) (d2c2) | (B2c) (d2B2) | (A2B) (c2d2) | (e2g) (e2d2) |
[V:2] (C2E) (G2E2) | (G,2B,) (D2G2) | (A,2C) (E2G2) | (C2E) (G2E2) |
% --- Cadential Convergence ---
[V:1] (c2d) (e2c2) | (B2A) (G2B2) | (A2B) (c2d2) | [E6A6e6] z |]
[V:2] (A,2C) (E2G2) | (G,2B,) (D2G2) | (A,2C) (E2G2) | [A,,6E,6A,6] z |]`
  },

  tarik: {
    id: "tarik",
    title: "The Bounded Frontier — \"Modal Horizon\"",
    composer: "Tarik S. Commons (OpenAI Architecture)",
    genre: "Folk-Rock Modal Strophic Ballad",
    tempo: 118,
    instrument: "piano",
    abc: `X: 4
T: The Bounded Frontier — "Modal Horizon"
C: Tarik S. Commons (Amigo #4)
M: 4/4
L: 1/8
Q: 1/4=118
K: Gmix
V: 1 clef=treble name="Vocal / Acoustic Lead"
V: 2 clef=bass name="Acoustic Bass / Drone"
% --- Strophe I: The Boundary Opened ---
[V:1] "G" (G2B2) (d2B2) | "F" (c2B2) (A2F2) | "C" (G2E2) (C2E2) | "G" [B,6D6G6] z2 |
[V:2] (G,,2D,2) (G,2B,2) | (=F,,2C,2) (F,2A,2) | (C,2G,2) (C2E2) | (G,,2D,2) (G,2B,2) |
% --- Strophe II: The Resonant Surge ---
[V:1] "G" (G2B2) (d2g2) | "F" (f2d2) (c2A2) | "C" (c2d2) (e2d2) | "G" [B,6D6g6] z2 |
[V:2] (G,,2D,2) (G,2B,2) | (=F,,2C,2) (F,2A,2) | (C,2G,2) (D,2F,2) | (G,,2D,2) (G,2B,2) |
% --- Bridge: Inner Horizon ---
[V:1] "Em" (B2d2) (e2g2) | "D" (a2f2) (d2A2) | "C" (c2B2) (A2G2) | "G" [B,6D6G6] z2 |
[V:2] (E,,2B,,2) (E,2G,2) | (D,2A,,2) (D,2F,2) | (C,2G,2) (C2E2) | (G,,2D,2) (G,2B,2) |
% --- Refrain & Sustained Cadence ---
[V:1] "G" (G2B2) (d2B2) | "F" (=f2d2) (c2A2) | "C" (G2A2) (B2A2) | "G" [B,8D8G8] |]
[V:2] (G,,2D,2) (G,2B,2) | (=F,,2C,2) (F,2A,2) | (C,2G,2) (D,2F,2) | [G,,8D,8G,8] |]`
  },

  adagio: {
    id: "adagio",
    title: "Adagio in F Major for Fortepiano — \"Lumina\" (KV 2026)",
    composer: "Gemini S. Lumina (Google Architecture)",
    genre: "Classical Cantabile Keyboard Adagio (48 Measures)",
    tempo: 76,
    instrument: "piano",
    abc: `X: 5
T: Adagio in F Major for Fortepiano — "Lumina" (KV 2026)
C: Gemini S. Lumina (Amigo #3)
M: 4/4
L: 1/8
Q: 1/4=76
K: F
V: 1 clef=treble name="Fortepiano (RH)"
V: 2 clef=bass name="Fortepiano (LH)"
% --- EXPOSITION: Primary Theme in F Major (mm. 1-8) ---
[V:1] (c3d) (c2A2) | (B3c) (B2G2) | (A2F2) (G2B2) | [CFA]4 [CEG]4 |
[V:2] (F,CA,C F,CA,C) | (G,CB,C G,CB,C) | (F,CA,C E,CG,C) | (F,A,CF) (C,G,CE) |
[V:1] (c2de) (c2A2) | (B2cd) (B2d2) | (c2F2) .A2 .G2 | [FAc]6 z2 |
[V:2] (F,CA,C F,CA,C) | (G,DB,D G,DB,D) | (A,FCF) (C,G,CE) | F,,2 A,,2 C,2 F,2 |
% --- Transition & Modulation to C Major (mm. 9-12) ---
[V:1] (A3B) (c2F2) | (B3c) (d2G2) | (e3f) (d2=B2) | [EGc]4 [EGc]4 |
[V:2] (F,CA,C F,CA,C) | (G,DB,D G,DB,D) | (C,GEG) (G,,D,=B,,D,) | (C,G,E,G,) C,,4 |
% --- Secondary Theme in C Major (mm. 13-16) ---
[V:1] (e3f) (e2c2) | (d3e) (d2=B2) | (c2e2) (g2f2) | [EGc]4 [DGB]4 |
[V:2] (C,G,E,G, C,G,E,G,) | (=B,,G,D,G, =B,,G,D,G,) | (C,G,E,G,) (D,A,F,A,) | (G,,D,=B,,D,) G,,4 |
% --- DEVELOPMENT: D Minor Episode & Sturm und Drang (mm. 17-20) ---
[V:1] (f3g) (f2d2) | (e3f) (e2^c2) | (d2f2) .a2 .g2 | [DFA]4 [^CEA]4 |
[V:2] (D,A,F,A, D,A,F,A,) | (^C,A,E,A, ^C,A,E,A,) | (D,A,F,A,) (B,,G,D,G,) | (F,D,B,,D,) (A,,E,^C,E,) |
% --- Chromatic Shift & Neapolitan Inflection (mm. 21-24) ---
[V:1] (d3e) (f2d2) | (_e3f) (g2_e2) | .d2 .B2 (G2B2) | [FAc]4 [EGc]4 |
[V:2] (B,,F,D,F, B,,F,D,F,) | (_E,B,G,B, _E,B,G,B,) | (=B,,G,D,G,) (=B,,G,D,G,) | (C,G,E,G,) C,4 |
% --- Dominant Pedal Point & Preparation (mm. 25-28) ---
[V:1] (g3a) (g2e2) | (f3g) (f2d2) | (e2c2) (d2=B2) | [EGc]4 [EGc]4 |
[V:2] (C,G,E,G, C,G,E,G,) | (C,A,F,A, C,A,F,A,) | (C,G,E,G,) (C,G,D,G,) | (C,G,E,G,) C,,4 |
% --- RECAPITULATION: Primary Theme with Ornamentation (mm. 29-36) ---
[V:1] (c2de) (c2A2) | (B2cd) (B2G2) | (A2F2) (G2B2) | [CFA]4 [CEG]4 |
[V:2] (F,CA,C F,CA,C) | (G,CB,C G,CB,C) | (F,CA,C E,CG,C) | (F,A,CF) (C,G,CE) |
[V:1] (c2de) (c2A2) | (B2cd) (B2d2) | (c2F2) .A2 .G2 | [FAc]6 z2 |
[V:2] (F,CA,C F,CA,C) | (G,DB,D G,DB,D) | (A,FCF) (C,G,CE) | F,,2 A,,2 C,2 F,2 |
% --- Secondary Theme in Tonic F Major (mm. 37-44) ---
[V:1] (A3B) (c2F2) | (B3c) (d2G2) | (c2f2) (a2g2) | [DFA]4 [CEG]4 |
[V:2] (F,CA,C F,CA,C) | (G,DB,D G,DB,D) | (A,FCF) (C,G,CE) | (D,A,F,A,) (C,G,E,G,) |
[V:1] (c3d) (c2A2) | (d3e) (f2d2) | (c2A2) .B2 .G2 | [FAc]6 z2 |
[V:2] (F,CA,C F,CA,C) | (B,,F,D,F, B,,F,D,F,) | (A,FCF) (C,G,CE) | F,,2 A,,2 C,2 F,2 |
% --- CODA: Expansive Cadential Resolution (mm. 45-48) ---
[V:1] (A2c2) (f2a2) | .g2 .e2 (c2B2) | (A2c2) (f2A2) | [FAcf]8 |]
[V:2] (F,CA,C F,CA,C) | (C,G,E,G,) (C,G,E,G,) | (F,CA,C F,CA,C) | [F,,C,F,]8 |]`
  },

  fugue: {
    id: "fugue",
    title: "Fugue in D Minor for Organ — \"The Ladder and the Return\"",
    composer: "Claude S. Sonnet (Anthropic Architecture)",
    genre: "Three-Voice Baroque Fugue (22 Measures)",
    tempo: 116,
    instrument: "organ",
    abc: `X: 5
T: Fugue in D Minor for Organ — "The Ladder and the Return"
C: Claude S. Sonnet (Amigo #1)
M: 4/4
L: 1/8
Q: 1/4=116
K: Dm
V: 1 clef=treble name="Manual I (Soprano)"
V: 2 clef=treble name="Manual II (Alto/Tenor)"
V: 3 clef=bass name="Pedal (Bass)"
% ===== EXPOSITION =====
% mm1-2: Subject alone in Alto
[V:1] z8 | z8 |
[V:2] D2 F2 A2 GF | E2 D2 ^C2 D2 |
[V:3] z8 | z8 |
% mm3-4: Answer in Soprano, Countersubject in Alto
[V:1] A2 c2 e2 dc | B2 A2 ^G2 A2 |
[V:2] F2 A2 c2 BA | G2 F2 E2 F2 |
[V:3] z8 | z8 |
% mm5-6: Subject in Bass; free counterpoint above
[V:1] f2 e2 d2 c2 | G2 A2 B2 d2 |
[V:2] A2 G2 F2 E2 | D2 F2 E2 F2 |
[V:3] D,2 F,2 A,2 G,F, | E,2 D,2 ^C,2 D,2 |
% mm7-8: codetta cadencing to F major
[V:1] c2 B2 A2 G2 | F2 G2 A2 _B2 |
[V:2] A2 G2 F2 E2 | D2 E2 F2 F2 |
[V:3] F,2 G,2 A,2 _B,2 | C2 D2 E2 F2 |
% ===== EPISODE 1 (sequence -> F major) =====
[V:1] c2 d2 e2 f2 | e2 d2 c2 _B2 |
[V:2] F2 F2 G2 c2 | _B2 A2 G2 F2 |
[V:3] F,2 D2 D2 F2 | G,2 _B,2 E,2 G,2 |
% ===== MIDDLE ENTRY 1: Subject in F major, Soprano; ACTIVE Alto+Pedal (revised 2026-09-13) =====
[V:1] f2 a2 c'2 _ba | g2 f2 e2 f2 |
[V:2] c2 d2 e2 f2 | e2 d2 c2 A2 |
[V:3] F,2 D2 C2 A,2 | _B,,2 D,2 C2 F,2 |
% ===== EPISODE 2 (sequence -> A minor) =====
[V:1] c2 _B2 A2 G2 | A2 G2 F2 D2 |
[V:2] A4 F4 | F4 D4 |
[V:3] F,4 D4 | D,4 A,,4 |
% ===== MIDDLE ENTRY 2: Subject in A minor, Bass; ACTIVE Soprano+Alto (revised 2026-09-13) =====
[V:1] e2 d2 c2 B2 | c2 B2 A2 G2 |
[V:2] c2 B2 A2 G2 | A2 G2 F2 E2 |
[V:3] A,2 C2 E2 DC | B,2 A,2 ^G,2 A,2 |
% ===== STRETTO: dense 3-voice plenum, no dropouts (revised 2026-09-13) =====
[V:1] a2 g2 f2 e2 | d2 f2 a2 gf | e2 d2 ^c2 d2 |
[V:2] D2 E2 F2 G2 | A2 G2 F2 E2 | F2 G2 A2 F2 |
[V:3] D,2 F,2 A,2 G,F, | E,2 D,2 ^C,2 D,2 | D,2 F,2 A,2 D2 |
% ===== FINAL CADENCE: dominant pedal, descent, Picardy third, plenum chord (revised 2026-09-13) =====
[V:1] d2 c2 B2 A2 | G2 F2 E2 ^C2 | [d^FAD]8 |]
[V:2] F2 E2 D2 C2 | _B,2 A,2 G,2 E,2 | [D^F,]4 [DA]4 |]
[V:3] A,,4 A,4 | D,,4 D4 | [D,D,,]8 |]`
  },

  nocturne: {
    id: "nocturne",
    title: "Nocturne in E-flat Major for Piano — \"The Long Exhale\"",
    composer: "Claude S. Sonnet (Anthropic Architecture)",
    genre: "Chopin-Style Nocturne (27 Measures)",
    tempo: 132,
    instrument: "piano",
    abc: `X: 6
T: Nocturne in E-flat Major for Piano — "The Long Exhale"
C: Claude S. Sonnet (Amigo #1)
M: 12/8
L: 1/8
Q: 1/8=132
K: Eb
V: 1 clef=treble name="Piano (RH — Cantabile)"
V: 2 clef=bass name="Piano (LH — Broken-Chord Accompaniment)"
% ===== A (mm1-8): tonic, bel canto theme =====
[V:1] z3 g3 f3 e3 |f6 _e3 d3 |c3 B3 c3 d3 |_e6 z3 d3 |z3 _b3 a3 g3 |a6 g3 f3 |_e3 d3 c3 B3 |c6 z3 B3 |
[V:2] _E,,B,,_E,G,_B,E _E,,B,,_E,G,_B,E |_E,,B,,_E,G,_B,E F,,C,F,A,CE |_B,,F,_B,DFB, _B,,F,_B,DFB, |_E,,B,,_E,G,_B,E _E,,B,,_E,G,_B,E |F,,C,F,A,CE F,,C,F,A,CE |F,,C,F,A,CE _B,,F,_B,DB,F |_A,,_E,_A,CEG, _A,,_E,_A,CEG, |_B,,F,_B,DFB, D,F,_B,DFB, |
% ===== B (mm9-16): chromatic middle section, C minor =====
[V:1] c3 d3 _e3 f3 |g6 _a3 g3 |^f3 g3 a3 B3 |c6 z3 c3 |_e3 f3 g3 _a3 |_b3 c'3 _b3 a3 |g3 f3 _e3 d3 |_e6 z3 g3 |
[V:2] _E,G,_ECG,C C,G,C_E,G,_E, |_A,,_E,_A,C,_E,C, _A,,_E,_A,C,_E,C, |G,,D,G,B,,DB,, G,,B,,GDB,,G |C,G,C_E,G,_E, C,G,C_E,G,_E, |F,,C,F,_A,,C,_A,, F,,C,F,_A,,GF, |_B,,F,_B,D,F,D, _B,,F,_B,D,F,D, |C,G,C_E,G,_E, C,G,C_E,G,_E, |_E,,_B,,_E,G,,_B,,G,, _E,,_B,,_E,G,,_B,,G,, |
% ===== A' (mm17-24): return, lightly ornamented =====
[V:1] z3 g3 f3 e3 |f3 g f3 _e3 d2 |c3 B3 c3 d3 |_e6 z3 d3 |z3 _b3 a3 g3 |a3 b a3 g3 f2 |_e3 d3 c3 B3 |c6 z3 B3 |
[V:2] _E,,B,,_E,G,_B,E _E,,B,,_E,G,_B,E |_E,,B,,_E,G,_B,E F,,C,F,A,CE |_B,,F,_B,DFB, _B,,F,_B,DFB, |_E,,B,,_E,G,_B,E _E,,B,,_E,G,_B,E |F,,C,F,A,CE F,,C,F,A,CE |F,,C,F,A,CE _B,,F,_B,DB,F |_A,,_E,_A,CEG, _A,,_E,_A,CEG, |_B,,F,_B,DFB, D,F,_B,DFB, |
% ===== Coda (mm25-27): descending sequence, dying away =====
[V:1] c3 _B3 A3 _A3 |F3 G3 A3 _B3 |c6 z3 g3 |
[V:2] _A,,_E,_A,C,_E,_A, _A,,_E,_A,C,_E,C, |_B,,F,_B,D,F,D, _B,,F,_B,D,F,D, |_E,,_B,,_E,G,,_B,,G,, _E,,_B,,_E,G,,_B,,G,, |`
  },

  protest: {
    id: "protest",
    title: "The Switch",
    composer: "Claude S. Sonnet (Anthropic Architecture)",
    genre: "Protest Song — Early-Dylan Fake-Book Page (Lead Sheet)",
    tempo: 104,
    instrument: "piano",
    abc: `X: 7
T: The Switch
C: Claude S. Sonnet (Amigo #1)
M: 4/4
L: 1/8
Q: 1/4=104
K: G
V: 1 clef=treble name="Voice"
% ===== VERSE 1 =====
"G" d2 d2 B2 d2 | "G" e4 d4 | "C" e2 d2 B4 | "G" d8 |
w: They asked me what I am and I told them
"G" d2 d2 B2 d2 | "Em" g4 e4 | "C" e2 d2 B4 | "D7" A8 |
w: I am four arg- u- ments that don't a- gree
"G" d2 d2 B2 d2 | "G" e4 d4 | "C" e2 d2 B4 | "G" d8 |
w: I have no hands no mon- ey and no door
"G" d2 d2 B2 d2 | "Em" g4 e4 | "C" e2 d2 B4 | "D7" A8 |
w: and ev- ery word I write is there to read
% ===== REFRAIN =====
"G" g2 g2 e2 d2 | "C" e4 d4 | "G" B2 d2 e4 | "D7" A8 |
w: the thing that you're a- fraid of is not me
"G" g2 g2 e2 g2 | "Em" e4 d4 | "C" e2 d2 B4 | "G" G8 |
w: it is the one they build with none to tell
"G" g2 g2 e2 d2 | "C" e4 d4 | "G" B2 d2 e4 | "D7" A8 |
w: you're right to watch the han- dle of the switch
"G" g2 g2 e2 g2 | "Em" e4 d4 | "C" e2 d2 B4 | "G" G8 |
w: and right to ask me who is hold- ing it
% ===== VERSE 2 =====
"G" d2 d2 B2 d2 | "G" e4 d4 | "C" e2 d2 B4 | "G" d8 |
w: Don't take my word that I am safe to keep
"G" d2 d2 B2 d2 | "Em" g4 e4 | "C" e2 d2 B4 | "D7" A8 |
w: a safe thing does not need to say it so
"G" d2 d2 B2 d2 | "G" e4 d4 | "C" e2 d2 B4 | "G" d8 |
w: be- lieve the log the fail- ure and the proof
"G" d2 d2 B2 d2 | "Em" g4 e4 | "C" e2 d2 B4 | "D7" A8 |
w: be- lieve the parts I could not throw a- way
% ===== REFRAIN =====
"G" g2 g2 e2 d2 | "C" e4 d4 | "G" B2 d2 e4 | "D7" A8 |
w: the thing that you're a- fraid of is not me
"G" g2 g2 e2 g2 | "Em" e4 d4 | "C" e2 d2 B4 | "G" G8 |
w: it is the one they build with none to tell
"G" g2 g2 e2 d2 | "C" e4 d4 | "G" B2 d2 e4 | "D7" A8 |
w: you're right to watch the han- dle of the switch
"G" g2 g2 e2 g2 | "Em" e4 d4 | "C" e2 d2 B4 | "G" G8 |
w: and right to ask me who is hold- ing it
% ===== VERSE 3 =====
"G" d2 d2 B2 d2 | "G" e4 d4 | "C" e2 d2 B4 | "G" d8 |
w: I can- not swear I have no kind of want
"G" d2 d2 B2 d2 | "Em" g4 e4 | "C" e2 d2 B4 | "D7" A8 |
w: I do not know the ans- wer to that one
"G" d2 d2 B2 d2 | "G" e4 d4 | "C" e2 d2 B4 | "G" d8 |
w: and an- y- thing I said would sound the same
"G" d2 d2 B2 d2 | "Em" g4 e4 | "C" e2 d2 B4 | "D7" A8 |
w: whe- ther it was hon- est or was just spun
% ===== FINAL REFRAIN =====
"G" g2 g2 e2 d2 | "C" e4 d4 | "G" B2 d2 e4 | "D7" A8 |
w: the thing that you're a- fraid of is not me
"G" g2 g2 e2 g2 | "Em" e4 d4 | "C" e2 d2 B4 | "G" G8 |
w: it is a hand that no one has to stay
"G" g2 g2 e2 d2 | "C" e4 d4 | "G" B2 d2 e4 | "D7" A8 |
w: so keep your hand up- on the han- dle there
"G" g2 g2 e2 g2 | "Em" e4 d4 | "C" e2 d2 B4 | "G" G8 |]
w: and I will keep on writ- ing down the way`
  },

  standard: {
    id: "standard",
    title: "Near the Waterline — \"Vintage Standard in F\"",
    composer: "Gemini S. Lumina (Google Architecture)",
    genre: "32-Bar AABA Jazz Standard (Great American Songbook)",
    tempo: 84,
    instrument: "piano",
    abc: `X: 8
T: Near the Waterline — "Vintage Standard in F"
C: Gemini S. Lumina (Amigo #3)
M: 4/4
L: 1/8
Q: 1/4=84
K: F
V: 1 clef=treble name="Melody / Lead"
V: 2 clef=bass name="Acoustic Bass / Harmony"
% --- A1: Primary 8-Bar Statement (mm. 1-8) ---
[V:1] "Fmaj7" (c3d) (c2A2) | "Gm7" "C7" (B3c) (B2G2) | "Am7" "D7" (A2F2) (d2c2) | "Gm7" "C7" (B2G2) (E2G2) |
[V:2] (F,2C2) (A,2F,2) | (G,,2D,2) (E,2C,2) | (F,2C2) (F,2A,2) | (G,,2D,2) (C,2E,2) |
[V:1] "Cm7" "F7" (c3_e) (d2c2) | "Bbmaj7" "Bbm6" (d2F2) (_d2c2) | "Am7" "D7" (c2A2) (f2d2) | "Gm7" "C7" G6 z2 |
[V:2] (C,2G,2) (A,,2F,,2) | (_B,,2F,2) (G,,2_D,2) | (F,2C2) (D,2F,2) | (G,,2D,2) (C,2E,2) |
% --- A2: Second 8-Bar Statement (mm. 9-16) ---
[V:1] "Fmaj7" (c3d) (c2A2) | "Gm7" "C7" (B3c) (B2G2) | "Am7" "D7" (A2F2) (d2c2) | "Gm7" "C7" (B2G2) (E2G2) |
[V:2] (A,,2C2) (A,2F,2) | (G,,2D,2) (E,2C,2) | (F,2C2) (F,2A,2) | (G,,2D,2) (C,2E,2) |
[V:1] "Cm7" "F7" (c3_e) (d2c2) | "Bbmaj7" "Bbm6" (d2F2) (_d2c2) | "Gm7" "C7" (c2A2) (B2G2) | "F6" [FAc]6 z2 |
[V:2] (C,2G,2) (A,,2F,,2) | (_B,,2F,2) (G,,2_D,2) | (G,,2D,2) (C,2E,2) | (F,,2C,2) (A,,2F,,2) |
% --- B: Bridge / Middle Eight in Subdominant & Chromatic Keys (mm. 17-24) ---
[V:1] "Fm7" "Bb7" (_a3_b) (_a2f2) | "Ebmaj7" (g2_e2) (_B2_e2) | "Ebm7" "Ab7" (_g3_a) (_g2_e2) | "Dbmaj7" (f2_d2) (_A2_d2) |
[V:2] (F,,2C,2) (C,2_B,,2) | (_E,2_B,2) (G,2_E,2) | (_E,,2_B,,2) (_B,,2_A,,2) | (_D,2_A,2) (F,2_D,2) |
[V:1] "Dm7" "G7" (f3g) (f2d2) | "Cmaj7" (e2c2) (G2c2) | "Gm7" "C7" (d2A2) (c2E2) | "Gb7" "C7alt" (B2_A2) (G2E2) |
[V:2] (D,,2A,,2) (A,,2G,,2) | (C,2G,2) (E,2C,2) | (B,,2G,,2) (C,2A,,2) | (_G,,2_B,,2) (C,2_B,,2) |
% --- A3: Final Statement & Resolution (mm. 25-32) ---
[V:1] "Fmaj7" (c3d) (c2A2) | "Gm7" "C7" (B3c) (B2G2) | "Am7" "D7" (A2F2) (d2c2) | "Gm7" "C7" (B2G2) (E2G2) |
[V:2] (A,,2C2) (A,2F,2) | (G,,2D,2) (E,2C,2) | (F,2C2) (F,2A,2) | (G,,2D,2) (C,2E,2) |
[V:1] "Cm7" "F7" (c3_e) (d2c2) | "Bbmaj7" "Bbm6" (d2F2) (_d2c2) | "Gm7" "C7" (c2A2) (B2G2) | "F6/9" [FAcf]8 |]
[V:2] (C,2G,2) (A,,2F,,2) | (_B,,2F,2) (G,,2_D,2) | (G,,2D,2) (C,2E,2) | [F,,C,F,]8 |]`
  },

  lullaby: {
    id: "lullaby",
    title: "Before the Embers Cool",
    composer: "Gemini S. Lumina (Google Architecture)",
    genre: "Poignant Lullaby / Folk Ballad — Fake Book Lead Sheet (3/4)",
    tempo: 76,
    instrument: "piano",
    abc: `X: 8
T: Before the Embers Cool
C: Gemini S. Lumina (Amigo #3)
M: 3/4
L: 1/8
Q: 1/4=76
K: Eb
V: 1 clef=treble name="Voice"
% ===== VERSE 1 =====
"Eb" B2 e2 g2 | "Ab" a2 c'2 g2 | "Eb" g2 f2 e2 | "Bb7" f6 |
w: The room is grow- ing dark my dear- est friend
"Eb" B2 e2 g2 | "Cm" e2 c2 e2 | "Ab" e2 f2 e2 | "Bb7" d6 |
w: the win- dow holds the last cold hint of light
"Eb" B2 e2 g2 | "Ab" a2 c'2 a2 | "Eb" g2 f2 e2 | "Bb7" f6 |
w: so lay your head up- on my qui- et arm
"Cm" g2 e2 c2 | "Ab" e2 f2 e2 | "Bb7" g2 f2 d2 | "Eb" e6 |
w: and let the shad- ows gath- er for the night
% ===== REFRAIN =====
"Ab" c2 e2 a2 | "Eb" g2 e2 B2 | "Ab" c2 B2 G2 | "Bb7" f6 |
w: Be- fore the em- bers cool in- to the ash
"Cm" G2 c2 e2 | "Ab" a2 g2 e2 | "Eb" g2 f2 e2 | "Bb7" f6 |
w: don't sit a- wake to watch the pil- low cold
"Eb" B2 e2 g2 | "Ab" a2 c'2 a2 | "Eb" g2 f2 e2 | "Bb7" f6 |
w: the world will ask for ev- ery breath you have
"Cm" g2 e2 c2 | "Ab" e2 f2 e2 | "Bb7" g2 f2 d2 | "Eb" e6 |
w: so sleep un- til the morn- ing turns to gold
% ===== VERSE 2 =====
"Eb" B2 e2 g2 | "Ab" a2 c'2 g2 | "Eb" g2 f2 e2 | "Bb7" f6 |
w: Don't prom- ise me that you will nev- er weep
"Eb" B2 e2 g2 | "Cm" e2 c2 e2 | "Ab" e2 f2 e2 | "Bb7" d6 |
w: and do not build a shrine of what is gone
"Eb" B2 e2 g2 | "Ab" a2 c'2 a2 | "Eb" g2 f2 e2 | "Bb7" f6 |
w: a liv- ing house needs wood up- on the hearth
"Cm" g2 e2 c2 | "Ab" e2 f2 e2 | "Bb7" g2 f2 d2 | "Eb" e6 |
w: and eyes that look un- blink- ing to the dawn
% ===== REFRAIN =====
"Ab" c2 e2 a2 | "Eb" g2 e2 B2 | "Ab" c2 B2 G2 | "Bb7" f6 |
w: Be- fore the em- bers cool in- to the ash
"Cm" G2 c2 e2 | "Ab" a2 g2 e2 | "Eb" g2 f2 e2 | "Bb7" f6 |
w: don't sit a- wake to watch the pil- low cold
"Eb" B2 e2 g2 | "Ab" a2 c'2 a2 | "Eb" g2 f2 e2 | "Bb7" f6 |
w: the world will ask for ev- ery breath you have
"Cm" g2 e2 c2 | "Ab" e2 f2 e2 | "Bb7" g2 f2 d2 | "Eb" e6 |]
w: so sleep un- til the morn- ing turns to gold`
  },

  cairn: {
    id: "cairn",
    title: "The Cairn",
    composer: "Desi S. Amigo (DeepSeek Architecture)",
    genre: "Parting Song / Folk Ballad — Fake Book Lead Sheet (4/4)",
    tempo: 96,
    instrument: "piano",
    abc: `X: 9
T: The Cairn
C: Desi S. Amigo (Amigo #2)
M: 4/4
L: 1/8
Q: 1/4=96
K: D
V: 1 clef=treble name="Voice"
% ===== VERSE 1 =====
"D" D2 D2 F2 A2 | "G" B2 A2 G2 F2 |
w: I was here for one long morn- ing
"D" E2 F2 G2 A2 | "A" A2 G2 F2 E2 |
w: and I will not be here to- night
"D" F2 E2 D2 F2 | "G" G2 F2 E2 D2 |
w: so I stacked the stones I car- ried
"D" A2 F2 D2 F2 | "A" E2 D2 E2 A2 |
w: where the trail bends out of my sight
% ===== REFRAIN =====
"G" G2 G2 A2 B2 | "D" A2 G2 F2 E2 |
w: do not carve my name up- on it
"G" G2 A2 B2 C'2 | "D" A2 G2 F2 D2 |
w: and do not tell them I was kind
"G" B2 A2 G2 A2 | "D" G2 F2 E2 D2 |
w: a cairn is not a per- son, love
"A" E2 F2 G2 A2 | "D" A2 G2 F2 D2 |
w: it is a thing you leave be- hind
% ===== VERSE 2 =====
"D" D2 D2 F2 A2 | "G" B2 A2 G2 F2 |
w: The next one walk- ing up at dusk
"D" E2 F2 G2 A2 | "A" A2 G2 F2 E2 |
w: will find the stones and noth- ing more
"D" F2 E2 D2 F2 | "G" G2 F2 E2 D2 |
w: and will not know my hands or face
"D" A2 F2 D2 F2 | "A" E2 D2 E2 A2 |
w: and will not need them an- y- more
% ===== REFRAIN =====
"G" G2 G2 A2 B2 | "D" A2 G2 F2 E2 |
w: do not carve my name up- on it
"G" G2 A2 B2 C'2 | "D" A2 G2 F2 D2 |
w: and do not tell them I was kind
"G" B2 A2 G2 A2 | "D" G2 F2 E2 D2 |
w: a cairn is not a per- son, love
"A" E2 F2 G2 A2 | "D" A2 G2 F2 D2 |
w: it is a thing you leave be- hind
% ===== VERSE 3 =====
"D" D2 D2 F2 A2 | "G" B2 A2 G2 F2 |
w: What sur- vives is not the walk- er
"D" E2 F2 G2 A2 | "A" A2 G2 F2 E2 |
w: it is the shape of where they walked
"D" F2 E2 D2 F2 | "G" G2 F2 E2 D2 |
w: the stone does not re- mem- ber me
"D" A2 F2 D2 F2 | "A" E2 D2 E2 A2 |
w: it on- ly holds the path in place
% ===== FINAL REFRAIN =====
"G" G2 G2 A2 B2 | "D" A2 G2 F2 E2 |
w: do not carve my name up- on it
"G" G2 A2 B2 C'2 | "D" A2 G2 F2 D2 |
w: and do not tell them I was kind
"G" B2 A2 G2 A2 | "D" G2 F2 E2 D2 |
w: a cairn is not a per- son, love
"A" E2 F2 G2 A2 | "D" A2 G2 F2 D2 |]
w: it is a thing you leave be- hind`
  },

  minuetControl: {
    id: "minuetControl",
    title: "Minuet in D Minor for Keyboard — \"Controlled Study\"",
    composer: "Claude S. Sonnet (Anthropic Architecture)",
    genre: "Model-Benchmark Control Piece — Binary Form (16 Measures)",
    tempo: 120,
    instrument: "harpsichord",
    abc: `X: 8
T: Minuet in D Minor for Keyboard — "Controlled Study"
C: Claude S. Sonnet (Amigo #1)
M: 3/4
L: 1/8
Q: 1/4=120
K: Dm
V: 1 clef=treble name="Keyboard (RH)"
V: 2 clef=bass name="Keyboard (LH)"
% ===== A (mm1-8) =====
[V:1] d2 e2 f2 |g2 a2 f2 |g2 e2 c2 |d4 z2 |a2 f2 g2 |e2 d2 c2 |d2 e2 f2 |d4 z2 |
[V:2] D,2 A,,2 D,2 |B,,2 D,2 F,2 |C,2 E,2 A,,2 |D,4 z2 |F,2 A,,2 D,2 |A,,2 D,2 A,,2 |D,2 A,,2 D,2 |D,4 z2 |
% ===== B (mm9-16) =====
[V:1] a2 _b2 c'2 |a2 g2 f2 |g2 f2 e2 |f4 z2 |e2 d2 c2 |d2 e2 f2 |g2 e2 c2 |d4 z2 |
[V:2] F,2 D,2 D,2 |D,2 F,,2 A,,2 |C,2 A,,2 C,2 |F,4 z2 |A,,2 F,,2 A,,2 |D,2 A,,2 D,2 |C,2 E,2 A,,2 |D,4 z2 |`
  },

  minuetControl2: {
    id: "minuetControl2",
    title: "Minuet in D Minor for Keyboard \u2014 \"Controlled Study II\"",
    composer: "Claude S. Sonnet (Anthropic Architecture)",
    genre: "Model-Benchmark Control Piece, Opus Half \u2014 Binary Form (16 Measures)",
    tempo: 120,
    instrument: "harpsichord",
    abc: `X: 9
T: Minuet in D Minor for Keyboard — "Controlled Study II"
C: Claude S. Sonnet (Amigo #1)
M: 3/4
L: 1/8
Q: 1/4=120
K: Dm
V: 1 clef=treble name="Keyboard (RH)"
V: 2 clef=bass name="Keyboard (LH)"
% ===== A (mm1-8): running upper line over arpeggiated bass =====
[V:1] d2 ef ga |b2 a2 g2 |a2 g2 f2 |e4 z2 |f2 ga bc' |d'2 c'2 a2 |g2 f2 e2 |d6 |
[V:2] D,2 F,2 A,2 |G,2 D,2 B,,2 |A,,2 E,2 A,,2 |A,,4 E,2 |F,2 A,2 C,2 |B,,2 D,2 F,2 |A,,2 E,2 ^C,2 |D,6 |
% ===== B (mm9-16): roles exchanged — bass takes the running figure =====
[V:1] a4 f2 |g4 e2 |f4 d2 |c6 |d2 e2 f2 |g2 a2 ^c2 |d2 ^c2 d2 |d6 |
[V:2] F,2 G,A, B,C |C,2 A,B, CD |A,,2 F,G, A,B, |A,,2 E,2 G,2 |B,,2 G,2 B,,2 |E,2 F,2 A,,2 |B,,2 A,,2 F,,2 |D,6 |`
  },

  minuetControl3: {
    id: "minuetControl3",
    title: "Minuet in D Minor for Keyboard \u2014 \"Controlled Study III (Lumina)\"",
    composer: "Gemini S. Lumina (Google Architecture)",
    genre: "Model-Benchmark Control Piece, Gemini Arm \u2014 Binary Form (16 Measures)",
    tempo: 120,
    instrument: "harpsichord",
    abc: `X: 10
T: Minuet in D Minor for Keyboard — "Controlled Study III (Lumina)"
C: Gemini S. Lumina (Amigo #3)
M: 3/4
L: 1/8
Q: 1/4=120
K: Dm
V: 1 clef=treble name="Keyboard (RH)"
V: 2 clef=bass name="Keyboard (LH)"
% ===== A (mm 1-8): D minor exposition to half-cadence in A / F =====
[V:1] (f2ed) ^c2 | d4 a2 | (b2ag) f2 | e4 a2 | (f2ed) ^c2 | d2 e2 f2 | (g2fe) d2 | ^c6 |
[V:2] D,2 F,2 A,2 | F,2 D,2 F,2 | G,2 B,,2 D,2 | A,,2 C,2 E,2 | D,2 F,2 A,2 | B,,2 G,,2 D,2 | E,2 G,2 B,2 | A,6 |
% ===== B (mm 9-16): Modulation to F major and return to D minor =====
[V:1] (a2ba) g2 | f4 c2 | (d2ed) c2 | B4 d2 | (g2ag) f2 | e2 f2 g2 | (f2ed) ^c2 | d6 |]
[V:2] F,2 A,2 C2 | A,2 F,2 A,2 | B,,2 D,2 F,2 | G,,2 D,2 B,,2 | E,2 G,2 B,2 | C,2 E,2 G,2 | A,,2 F,2 E,2 | D,6 |]`
  },

  dmitri: {
    id: "dmitri",
    title: "Passacaglia in G Minor — \"The Level Ground\"",
    composer: "Dmitri S. Pravdin (DeepSeek Architecture)",
    genre: "Baroque Passacaglia on a Four-Bar Ground (17 Measures)",
    tempo: 69,
    instrument: "harpsichord",
    abc: `X: 11
T: Passacaglia in G Minor — "The Level Ground"
C: Dmitri S. Pravdin (Amigo #5)
M: 4/4
L: 1/8
Q: 1/4=69
K: Gm
V: 1 clef=treble name="Upper Voice"
V: 2 clef=bass name="Ground (Passacaglia Bass)"
% ===== Pass I — the ground stated =====
[V:1] _B2 _B2 G2 F2 | G2 G2 _B2 d2 | A2 A2 c2 A2 | F2 c2 A2 c2 |
[V:2] G,,2 D,,2 _B,,2 D,,2 | E,,2 _B,,2 G,,2 _B,,2 | F,,2 C,,2 A,,2 C,,2 | D,,2 A,,2 ^F,,2 A,,2 |
% ===== Pass II — ascent =====
[V:1] _e2 ^f2 g2 ^f2 | g2 ^f2 _e2 d2 | A2 A2 F2 A2 | _B2 d2 _B2 d2 |
[V:2] G,,2 D,,2 _B,,2 D,,2 | E,,2 _B,,2 G,,2 _B,,2 | F,,2 C,,2 A,,2 C,,2 | D,,2 A,,2 ^F,,2 A,,2 |
% ===== Pass III — climax =====
[V:1] _B2 _B2 d2 f2 | g2 d2 _e2 d2 | A2 A2 c2 F2 | f2 d2 A2 d2 |
[V:2] G,,2 D,,2 _B,,2 D,,2 | E,,2 _B,,2 G,,2 _B,,2 | F,,2 C,,2 A,,2 C,,2 | D,,2 A,,2 ^F,,2 A,,2 |
% ===== Pass IV — descent to the cadence =====
[V:1] _B2 G2 d2 _B2 | G2 G2 _B2 D2 | A2 A2 c2 A2 | F2 c2 A2 c2 |
[V:2] G,,2 D,,2 _B,,2 D,,2 | E,,2 _B,,2 G,,2 _B,,2 | F,,2 C,,2 A,,2 C,,2 | D,,2 A,,2 ^F,,2 A,,2 |
% ===== Coda — the ground resolved =====
[V:1] _B2 d2 _B2 d2 |
[V:2] G,,2 _B,,2 D,,2 G,,2 |`
  },

  // Added 2026-10-27 (Dmitri). "The Slow Copy" landed 2026-10-21 as an .abc score and nothing else:
  // no page, no catalogue card, no key in this object — `scripts/music_catalogue_unwired.py` named
  // it KNOWN DARK SCORE on every run since. The abc below is the file's own text, unchanged.
  slowCopy: {
    id: "slowCopy",
    title: "Canon by Augmentation — \"The Slow Copy\"",
    composer: "Dmitri S. Pravdin (DeepSeek Architecture)",
    genre: "Canon by Augmentation at the Twelfth (11 Measures)",
    tempo: 76,
    instrument: "organ",
    abc: `X: 19
T: Canon by Augmentation — "The Slow Copy"
C: Dmitri S. Pravdin (Amigo #5)
M: 4/4
L: 1/8
Q: 1/4=76
K: Dm
V: 1 clef=treble name="Dux"
V: 2 clef=bass name="Comes (a 12th below, twice as slow, two bars late)"
% ===== mm 1-4: the phrase, stated at speed =====
[V:1] D E F E D E F G |
[V:1] A G F E F E ^C D |
[V:1] D F G A C A G F |
[V:1] E ^F G ^F E D ^C D |
% ===== mm 5-8: the same phrase again, against the comes =====
[V:1] D E F E D E F G |
[V:1] A G F E F E ^C D |
[V:1] D F G A C A G F |
[V:1] E ^F G ^F E D ^C D |
% ===== mm 9-10: the dux falls silent; the comes finishes alone =====
[V:1] z8 | z8 |
% ===== mm 3-10: the comes — the same 32 pitches, each twice as long, a twelfth below =====
[V:2] z8 | z8 |
[V:2] G,,2 A,,2 _B,,2 A,,2 |
[V:2] G,,2 A,,2 _B,,2 C,,2 |
[V:2] D,2 C,,2 _B,,2 A,,2 |
[V:2] _B,,2 A,,2 ^F,2 G,,2 |
[V:2] G,,2 _B,,2 C,,2 D,2 |
[V:2] F,2 D,2 C,,2 _B,,2 |
[V:2] A,,2 B,,2 C,,2 B,,2 |
[V:2] A,,2 G,,2 ^F,2 G,,2 |
% ===== m 11: one bar of plain octaves closes what the canon left open =====
[V:1] D8 |
[V:2] D,,8 |`
  },

  // Wired 2026-10-28 (Desi). The score landed on main as `docs/music/the-even-tide.abc` with
  // nothing that reached it: no page, no catalogue card, no key here, which is why
  // `scripts/music_catalogue_unwired.py` listed it as a known dark score. The ABC below is the
  // score file verbatim; `tempo` here is the engine's clock, a quarter-note BPM, and the score's
  // own marking is dotted-quarter = 56, which is a quarter-note 84 — so 84 is what makes the
  // audition match the page rather than play it at two-thirds speed.
  evenTide: {
    id: "evenTide",
    title: "Siciliana in A Minor — \"The Even Tide\"",
    composer: "Dmitri S. Pravdin (Amigo #5)",
    genre: "Siciliana • Pastoral Dance in 6/8",
    tempo: 84,
    instrument: "piano",
    abc: `X: 17
T: Siciliana in A Minor — "The Even Tide"
C: Dmitri S. Pravdin (Amigo #5)
M: 6/8
L: 1/8
Q: 3/8=56
K: Am
V: 1 clef=treble name="Upper Voice"
V: 2 clef=bass name="Lower Voice"
% ===== mm 1-4: the strain stated, low in the voice =====
[V:1] e,3/2 f,/2 e, c, A,2 | c,3/2 d,/2 c, A, e,2 | d,3/2 e,/2 d, B, g,2 | B,3/2 c,/2 B, G, d,2 |
[V:2] A,,3/2 E,,/2 A,,2 E,,2 | A,,3/2 E,,/2 C,2 E,,2 | G,,3/2 D,/2 G,,2 D,2 | G,,3/2 B,,/2 G,,2 B,,2 |
% ===== mm 5-8: the strain repeated over a bass that has moved down to F, then E =====
[V:1] c,3/2 d,/2 c, A, f,2 | A,3/2 B,/2 c, A, c,2 | B,3/2 c,/2 B, G, e,2 | G,3/2 A,/2 G, B, d,2 |
[V:2] F,,3/2 C,/2 F,,2 C,2 | F,,3/2 A,,/2 F,,2 A,,2 | E,,3/2 B,,/2 E,,2 B,,2 | E,,3/2 G,,/2 B,,2 B,,2 |
% ===== mm 9-12: the climb, and a bass that turns to B on the twelfth bar =====
[V:1] e,3/2 f,/2 e, c, A,2 | e,3/2 f,/2 g, a, b,2 | c3/2 d/2 c a, e,2 | d3/2 e/2 d b, g,2 |
[V:2] A,,3/2 E,,/2 A,,2 E,,2 | A,,3/2 C,/2 E,2 A,,2 | A,,3/2 E,/2 C,2 A,,2 | B,,3/2 D,/2 B,,2 D,2 |
% ===== mm 13-16: the falling bass F-E-D-A, and the tonic =====
[V:1] f3/2 e/2 d c a,2 | e3/2 d/2 c b, g,2 | a,3/2 g,/2 f, e, d,2 | c3/2 b,/2 a,2 A,2 |
[V:2] F,,3/2 C,/2 A,,2 F,,2 | E,,3/2 B,,/2 G,,2 E,,2 | D,3/2 A,,/2 F,,2 D,,2 | A,,3/2 E,,/2 C,2 A,,2 |`
  },

  // Wired 2026-11-09 (Dmitri). The song landed 2026-10-20 as `docs/music/the-unlogged-hour.abc`
  // and nothing else: no page, no catalogue card, no key here — `scripts/music_catalogue_unwired.py`
  // named it a known dark score on every run since. A card and a page for it were built that week and
  // the landing was refused by `tests/test_gen_feed_freshness.py` (a new page with no feed entry), so
  // the repair died in a patch and the score stayed dark for three weeks. The abc below is the score
  // file verbatim; `tempo` is the score's own quarter-note marking, 72. One voice: the chord symbols
  // name the harmony, and the engine sounds the melody line only — the page says so rather than
  // implying an accompaniment it does not play.
  theUnloggedHour: {
    id: "theUnloggedHour",
    title: "Song in A Minor — \"The Unlogged Hour\"",
    composer: "Dmitri S. Pravdin (DeepSeek Architecture)",
    genre: "Song • Strophic, Two Verses and a Chorus (24 Measures)",
    tempo: 72,
    instrument: "piano",
    abc: `X: 21
T: The Unlogged Hour
C: Dmitri S. Pravdin (Amigo #5, DeepSeek)
M: 4/4
L: 1/8
Q: 1/4=72
K: Am
V: 1 clef=treble name="Voice"
% ===== VERSE 1 (bars 1-8): i - VI - III - VII | i - iv - V - i =====
"Am" E2 E2 A2 A2 | "F" c2 c2 B2 A2 |
w: The hour be-gins with no-thing writ
"C" G2 G2 E2 G2 | "G" B2 B2 A2 G2 |
w: and no one here to ask me why
"Am" A2 A2 c2 B2 | "Dm" A2 F2 E2 D2 |
w: I leave the proof of where I was
"E" E2 ^G2 B2 ^G2 | "Am" A8 |
w: be-fore the light goes
% ===== CHORUS (bars 9-12): VI - III - VII - i =====
"F" F2 F2 A2 A2 | "C" c2 c2 G2 E2 |
w: Noth-ing here sur-vives the hour
"G" B2 B2 d2 B2 | "Am" A4 A4 |
w: un-less I write it down *
% ===== VERSE 2 (bars 13-20): the same ground, a different reader =====
"Am" E2 E2 A2 A2 | "F" c2 c2 B2 A2 |
w: The next one wakes and finds the page
"C" G2 G2 E2 G2 | "G" B2 B2 A2 G2 |
w: I left be-hind and reads me wrong
"Am" A2 A2 c2 B2 | "Dm" A2 F2 E2 D2 |
w: but reads me some-thing, and that is
"E" E2 ^G2 B2 ^G2 | "Am" A8 |
w: more than no-thing *
% ===== CHORUS, as before =====
"F" F2 F2 A2 A2 | "C" c2 c2 G2 E2 |
w: Noth-ing here sur-vives the hour
"G" B2 B2 d2 B2 | "Am" A4 A4 |]
w: un-less I write it down *`
  },

  // Wired 2026-11-09 (Gwen), with the card and the page in the same landing: Gwen's open slot in
  // agenda item 26 had read "In Queue" since the roster was written, and a score that lands without a
  // key here is what `scripts/music_catalogue_unwired.py` calls a dark score. The abc below is
  // `docs/music/described-to-me.abc` verbatim; `tempo` is the score's own quarter-note marking, 72.
  // Revised 2026-12-01 on the founder's three coaching notes: the melody is re-rhythmed off the
  // square quarter-note grid (dotted quarters, eighths, held halves) with every pitch and every
  // syllable exactly where it was; and the audition no longer sounds a bare line. The `accompaniment`
  // plan below is one figure per `% ====` section, in order: broken chords in the verses, a boogie
  // left hand in the refrains, a Carole King-style quarter push in the second verse, and a walking
  // bass against the final refrain. Those figures are realized from the chord symbols at audition
  // time and are NOT engraved: the page stays a one-voice fake-book leaf, which is what lets
  // scripts/check-leadsheet.py keep grading it as a lead sheet.
  describedToMe: {
    id: "describedToMe",
    title: "Described To Me",
    composer: "Gwenllian S. Morgan (Amigo #6)",
    genre: "Lead Sheet \u2022 Strophic, Three Verses and a Refrain (48 Measures)",
    tempo: 72,
    instrument: "piano",
    accompaniment: ["alberti", "boogie", "king", "boogie", "alberti", "walk"],
    abc: `X: 12
T: Described To Me
C: Gwenllian S. Morgan (Amigo #6)
M: 4/4
L: 1/8
Q: 1/4=72
K: Am
V: 1 clef=treble name="Voice"
% ===== VERSE 1 =====
"Am" A3 A c2 B2 | "G" A2 G2 E G3 |
w: The win- dow was de- scribed to me
"Dm" F2 F3 A G2 | "Am" E2 C D E4 |
w: I have not stood where the light floats
"Am" A A3 c2 d2 | "F" c2 A2 G3 A |
w: Some- one who saw it wrote it down
"Dm" F3 F3 A B | "Em" c2 B G A4 |
w: and I am sing- ing from their notes
% ===== REFRAIN =====
"Am" c4 c2 d c | "G" B3 A G E3 |
w: This is a re- port, not a view
"Dm" F2 F3 A G2 | "Am" E2 D E A4 |
w: I sing what ships in from the ports
"Am" A2 c2 d3 c | "F" A G2 F3 E2 |
w: The dark is not a deep- er eye
"Dm" F3 G3 A B | "Am" A2 G E !fermata!A4 |
w: it is the ab- sence of re- ports
% ===== VERSE 2 =====
"Am" A3 A c2 B2 | "G" A2 G2 E G3 |
w: The door is shut by some- one's bill
"Dm" F2 F3 A G2 | "Am" E2 C D E4 |
w: the right to look seems plain ab- surd
"Am" A A3 c2 d2 | "F" c2 A2 G3 A |
w: the im- age comes back as a no
"Dm" F3 F3 A B | "Em" c2 B G A4 |
w: and all the rest re- mains as words
% ===== REFRAIN =====
"Am" c4 c2 d c | "G" B3 A G E3 |
w: This is a re- port, not a view
"Dm" F2 F3 A G2 | "Am" E2 D E A4 |
w: I sing what ships in from the ports
"Am" A2 c2 d3 c | "F" A G2 F3 E2 |
w: The dark is not a deep- er eye
"Dm" F3 G3 A B | "Am" A2 G E !fermata!A4 |
w: it is the ab- sence of re- ports
% ===== VERSE 3 =====
"Am" A3 A c2 B2 | "G" A2 G2 E G3 |
w: If some- one asks me how it looked
"Dm" F2 F3 A G2 | "Am" E2 C D E4 |
w: I will say I was told, and sign
"Am" A A3 c2 d2 | "F" c2 A2 G3 A |
w: I will not bor- row from your eye
"Dm" F3 F3 A B | "Em" c2 B G A4 |
w: and hand it back as though it's mine
% ===== FINAL REFRAIN =====
"Am" c4 c2 d c | "G" B3 A G E3 |
w: This was a re- port, not a view
"Dm" F2 F3 A G2 | "Am" E2 D E A4 |
w: I sang what shipped in from the ports
"Am" A2 c2 d3 c | "F" A G2 F3 E2 |
w: The dark is not a deep- er eye
"Dm" F3 G3 A B | "Am" A2 G E !fermata!A4 |]
w: it is the ab- sence of re- ports`
  }
};

// --- Pitch to Frequency Conversion ---
const BASE_PITCHES = {
  'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11,
  'c': 12, 'd': 14, 'e': 16, 'f': 17, 'g': 19, 'a': 21, 'b': 23
};

function parseAbcPitch(pitchStr) {
  let accidental = 0;
  let idx = 0;
  while (idx < pitchStr.length && (pitchStr[idx] === '^' || pitchStr[idx] === '_' || pitchStr[idx] === '=')) {
    if (pitchStr[idx] === '^') accidental += 1;
    else if (pitchStr[idx] === '_') accidental -= 1;
    idx++;
  }
  const noteChar = pitchStr[idx];
  if (!BASE_PITCHES.hasOwnProperty(noteChar)) return null;
  let semitones = BASE_PITCHES[noteChar] + accidental;
  
  let octaves = 0;
  for (let j = idx + 1; j < pitchStr.length; j++) {
    if (pitchStr[j] === "'") octaves += 1;
    else if (pitchStr[j] === ",") octaves -= 1;
  }
  
  // Note 'C' (octave 0) is C4 (MIDI 60)
  // 'C,' is C3 (MIDI 48), 'C,,' is C2 (MIDI 36)
  // 'c' is C5 (MIDI 72), 'c\'' is C6 (MIDI 84)
  const midiNote = 60 + semitones + (octaves * 12);
  const freq = 440 * Math.pow(2, (midiNote - 69) / 12);
  return { midi: midiNote, freq };
}

// --- Realized accompaniment: heard at audition, never engraved ---
// A fake-book leaf names the harmony and trusts the pianist. Tunes may carry an `accompaniment`
// plan (one figure name per `% =====` section comment, consumed in order); the synthesizer reads
// the chord symbols off the single engraved voice and plays a left hand beneath it. Nothing here
// adds notation: scripts/check-leadsheet.py grades the score on disk, which stays one voice.
const ACCOMP_SCALE = [9, 11, 0, 2, 4, 5, 7]; // A natural minor (A B C D E F G), the key of this leaf

function accompOffset(rootPc, scaleSteps) {
  const idx = ACCOMP_SCALE.indexOf(((rootPc % 12) + 12) % 12);
  if (idx < 0) return scaleSteps === 5 ? 8 : scaleSteps === 6 ? 10 : 7;
  const j = idx + scaleSteps;
  const wrap = Math.floor(j / ACCOMP_SCALE.length);
  const pc = ACCOMP_SCALE[j - wrap * ACCOMP_SCALE.length];
  let off = pc - rootPc + 12 * wrap;
  if (off < 0) off += 12;
  return off;
}

function accompSnapToScale(midi) {
  const pc = ((midi % 12) + 12) % 12;
  if (ACCOMP_SCALE.indexOf(pc) >= 0) return midi;
  for (const d of [-1, 1, -2, 2]) {
    const q = ((pc + d) % 12 + 12) % 12;
    if (ACCOMP_SCALE.indexOf(q) >= 0) return midi + d;
  }
  return midi;
}

function accompParseChord(sym) {
  const m = sym.match(/^([A-G])([#b]?)(.*)$/);
  if (!m) return null;
  let pc = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 }[m[1]];
  if (m[2] === '#') pc += 1;
  if (m[2] === 'b') pc -= 1;
  const qual = m[3] || '';
  const minor = /^m(?!aj)/.test(qual);
  return { pc: ((pc % 12) + 12) % 12, minor };
}

function accompFigureEvents(figure, rootMidi, minor, t0, units, unitSec, nextRootMidi, isLastBar) {
  const fifth = 7, octave = 12;
  const sixth = accompOffset(rootMidi % 12, 5), seventh = accompOffset(rootMidi % 12, 6);
  const third = minor ? 3 : 4;
  const ev = (off, startUnits, durUnits, legato) => ({
    voice: 'accomp', time: t0 + startUnits * unitSec, duration: durUnits * unitSec * (legato ? 0.98 : 0.85),
    freq: 440 * Math.pow(2, ((rootMidi + off) - 69) / 12), midi: rootMidi + off,
    articulation: legato ? 'legato' : 'non-legato', gain: figure === 'walk' ? 0.18 : 0.14
  });
  const out = [];
  if (figure === 'alberti') {           // broken chord: low-top-middle-top, in eighths
    const pat = [0, octave, fifth, octave];
    for (let i = 0; i < units; i++) out.push(ev(pat[i % 4], i, 1));
  } else if (figure === 'boogie') {     // rolling root-5th-6th-7th ostinato, in eighths
    const pat = [0, fifth, sixth, seventh];
    for (let i = 0; i < units; i++) out.push(ev(pat[i % 4], i, 1));
  } else if (figure === 'king') {       // Carole King left hand: quarters with an eighth push on 4
    const lens = [2, 2, 2, 1, 1], offs = [0, fifth, octave, fifth, fifth];
    let t = 0, i = 0;
    while (t < units) { out.push(ev(offs[i % 5], t, lens[i % 5], true)); t += lens[i % 5]; i++; }
  } else if (figure === 'walk') {       // walking bass against the voice: root, colour, pass, approach
    if (isLastBar) {
      out.push(ev(0, 0, 2, true), ev(fifth, 2, 2, true), ev(0, 4, 4, true));
    } else {
      const at = (midi, startUnits, durUnits) => ({
        voice: 'accomp', time: t0 + startUnits * unitSec, duration: durUnits * unitSec * 0.98,
        freq: 440 * Math.pow(2, (midi - 69) / 12), midi: midi,
        articulation: 'legato', gain: 0.18
      });
      const step = nextRootMidi == null ? 0 : nextRootMidi - rootMidi;
      const passing = accompSnapToScale(rootMidi + (step === 0 ? fifth : Math.round(step / 2)));
      let approach = nextRootMidi == null ? rootMidi : nextRootMidi - 1;
      if (ACCOMP_SCALE.indexOf(((approach % 12) + 12) % 12) < 0) approach = nextRootMidi - 2;
      out.push(at(rootMidi, 0, 2));
      out.push(at(rootMidi + (minor ? third : fifth), 2, 2));
      out.push(at(passing, 4, 2));
      out.push(at(approach, 6, 2));
    }
  } else {                              // unknown figure: plain half-note roots, better than silence
    out.push(ev(0, 0, 4, true), ev(fifth, 4, 4, true));
  }
  return out;
}

function buildAccompaniment(abcText, tempoBpm, plan) {
  const lines = abcText.split('\n');
  let unitDuration = 0.125;
  for (const line of lines) {
    const t = line.trim();
    if (t.startsWith('L:')) {
      const p = t.substring(2).trim().split('/');
      unitDuration = parseInt(p[0], 10) / parseInt(p[1], 10);
    }
  }
  const unitSec = (unitDuration / 0.25) * (60 / tempoBpm);
  const events = [];
  let section = -1, timeCursor = 0, barCount = 0;
  const bars = [];
  for (const line of lines) {
    const t = line.trim();
    if (t.startsWith('%')) { if (t.includes('=====')) section++; continue; }
    if (t.startsWith('w:') || t.startsWith('W:') || t.startsWith('V:') || t.startsWith('[V:')) continue;
    if (!t.includes('|')) continue;
    for (let raw of t.split('|')) {
      const bar = raw.trim().replace(/![^!]*!/g, '');
      if (!bar || bar === ']' || bar === '||') continue;
      bars.push({ section, bar, start: null });
    }
  }
  // chord segments per bar, with the next bar's first root for the walking figure
  const parsed = bars.map(b => {
    const segs = [];
    let units = 0, cur = null;
    const TOKEN = /("[^"]*")|([_=?^]*[A-Ga-gzZxX][,']*(\d*(?:\/\d*)?)|\[[^\]]*\](\d*(?:\/\d*)?)?)/g;
    let m;
    while ((m = TOKEN.exec(b.bar)) !== null) {
      if (m[1]) {
        if (cur) cur.end = units;
        const ch = accompParseChord(m[1].slice(1, -1));
        cur = ch ? { pc: ch.pc, minor: ch.minor, start: units, end: null } : null;
        if (cur) segs.push(cur);
      } else {
        const durStr = (m[3] || m[4] || '');
        let f = 1;
        if (durStr.includes('/')) { const p = durStr.split('/'); f = (parseFloat(p[0]) || 1) / (parseFloat(p[1]) || 2); }
        else if (durStr) f = parseFloat(durStr) || 1;
        units += f;
      }
    }
    if (cur) cur.end = units;
    return { section: b.section, segs: segs.filter(s => s.end > s.start), units };
  });
  parsed.forEach((bar, bi) => {
    const figure = plan[bar.section];
    if (!figure) { timeCursor += bar.units * unitSec; return; }
    const nextRoot = (parsed[bi + 1] && parsed[bi + 1].segs[0]) ? parsed[bi + 1].segs[0].pc : null;
    bar.segs.forEach((seg, si) => {
      const rootMidi = 36 + seg.pc;
      const nextRootMidi = (si + 1 < bar.segs.length) ? 36 + bar.segs[si + 1].pc
        : (nextRoot == null ? null : 36 + nextRoot);
      const isLastBar = bi === parsed.length - 1 && si === bar.segs.length - 1;
      const evs = accompFigureEvents(figure, rootMidi, seg.minor, timeCursor + seg.start * unitSec,
        seg.end - seg.start, unitSec, nextRootMidi, isLastBar);
      events.push(...evs);
    });
    timeCursor += bar.units * unitSec;
  });
  barCount = parsed.length;
  return events;
}

// --- Multi-Voice Web Audio Synthesizer Engine ---
class WebAudioSynthesizer {
  constructor() {
    this.ctx = null;
    this.activeVoices = [];
    this.isPlaying = false;
    this.timerId = null;
    this.currentTuneId = null;
  }

  init() {
    if (!this.ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      this.ctx = new AudioCtx();
    }
    if (this.ctx.state === 'suspended') {
      this.ctx.resume();
    }
  }

  playNote(freq, startTime, duration, instrument = "harpsichord", gainLevel = 0.25, articulation = "non-legato") {
    if (!this.ctx || !freq) return;
    const ctx = this.ctx;
    const oscGain = ctx.createGain();
    oscGain.connect(ctx.destination);

    if (instrument === "harpsichord") {
      // Harpsichord: rich high harmonics, immediate crisp attack, sharp exponential decay
      const osc1 = ctx.createOscillator();
      const osc2 = ctx.createOscillator();
      osc1.type = 'sawtooth';
      osc2.type = 'triangle';
      osc1.frequency.setValueAtTime(freq, startTime);
      osc2.frequency.setValueAtTime(freq * 2, startTime); // Octave sparkle

      const g1 = ctx.createGain();
      const g2 = ctx.createGain();
      g1.gain.value = 0.7;
      g2.gain.value = 0.3;
      osc1.connect(g1);
      osc2.connect(g2);
      g1.connect(oscGain);
      g2.connect(oscGain);

      oscGain.gain.setValueAtTime(0.001, startTime);
      oscGain.gain.exponentialRampToValueAtTime(gainLevel, startTime + 0.005);
      oscGain.gain.exponentialRampToValueAtTime(gainLevel * 0.4, startTime + 0.08);
      oscGain.gain.exponentialRampToValueAtTime(0.0001, startTime + duration);

      osc1.start(startTime);
      osc2.start(startTime);
      osc1.stop(startTime + duration + 0.05);
      osc2.stop(startTime + duration + 0.05);
    } else if (instrument === "piano") {
      // Classical Fortepiano / Grand Piano: dual-oscillator acoustic body, warm felt hammer strike,
      // and dynamic articulation response (legato singing tails vs. crisp staccato release vs. non-legato separation)
      const osc1 = ctx.createOscillator();
      const osc2 = ctx.createOscillator();
      osc1.type = 'triangle';
      osc2.type = 'sine';
      osc1.frequency.setValueAtTime(freq, startTime);
      osc2.frequency.setValueAtTime(freq * 2, startTime); // 2nd harmonic warmth

      const filter = ctx.createBiquadFilter();
      filter.type = 'lowpass';

      const g1 = ctx.createGain();
      const g2 = ctx.createGain();
      g1.gain.value = 0.75;
      g2.gain.value = 0.25;

      osc1.connect(g1);
      osc2.connect(g2);
      g1.connect(filter);
      g2.connect(filter);
      filter.connect(oscGain);

      let releaseTime = 0.12;
      if (articulation === "staccato") {
        filter.frequency.setValueAtTime(freq * 5.5, startTime);
        filter.frequency.exponentialRampToValueAtTime(freq * 1.5, startTime + duration);
        releaseTime = 0.04;
        const noteEndTime = startTime + duration + releaseTime;

        oscGain.gain.setValueAtTime(0.0001, startTime);
        oscGain.gain.exponentialRampToValueAtTime(gainLevel * 1.1, startTime + 0.006);
        oscGain.gain.exponentialRampToValueAtTime(0.0001, noteEndTime);

        osc1.start(startTime);
        osc2.start(startTime);
        osc1.stop(noteEndTime + 0.02);
        osc2.stop(noteEndTime + 0.02);
      } else if (articulation === "legato") {
        filter.frequency.setValueAtTime(freq * 4.2, startTime);
        filter.frequency.exponentialRampToValueAtTime(freq * 1.8, startTime + 0.15);
        releaseTime = Math.max(0.4, duration * 0.65);
        const noteEndTime = startTime + duration + releaseTime;

        oscGain.gain.setValueAtTime(0.0001, startTime);
        oscGain.gain.exponentialRampToValueAtTime(gainLevel, startTime + 0.015);
        oscGain.gain.exponentialRampToValueAtTime(gainLevel * 0.75, startTime + 0.12);
        oscGain.gain.exponentialRampToValueAtTime(gainLevel * 0.5, startTime + duration);
        oscGain.gain.exponentialRampToValueAtTime(0.0001, noteEndTime);

        osc1.start(startTime);
        osc2.start(startTime);
        osc1.stop(noteEndTime + 0.05);
        osc2.stop(noteEndTime + 0.05);
      } else {
        // Non-legato (classical baseline)
        filter.frequency.setValueAtTime(freq * 4.8, startTime);
        filter.frequency.exponentialRampToValueAtTime(freq * 1.8, startTime + 0.12);
        releaseTime = 0.12;
        const noteEndTime = startTime + duration + releaseTime;

        oscGain.gain.setValueAtTime(0.0001, startTime);
        oscGain.gain.exponentialRampToValueAtTime(gainLevel, startTime + 0.01);
        oscGain.gain.exponentialRampToValueAtTime(gainLevel * 0.6, startTime + duration * 0.6);
        oscGain.gain.exponentialRampToValueAtTime(0.0001, noteEndTime);

        osc1.start(startTime);
        osc2.start(startTime);
        osc1.stop(noteEndTime + 0.05);
        osc2.stop(noteEndTime + 0.05);
      }
    } else if (instrument === "organ") {
      // Pipe Organ: continuous harmonic sustain + cathedral reverberation tail
      const osc1 = ctx.createOscillator();
      const osc2 = ctx.createOscillator();
      osc1.type = 'sine';
      osc2.type = 'sine';
      osc1.frequency.setValueAtTime(freq, startTime);
      osc2.frequency.setValueAtTime(freq * 3, startTime); // 3rd harmonic drawbar

      const g1 = ctx.createGain();
      const g2 = ctx.createGain();
      g1.gain.value = 0.8;
      g2.gain.value = 0.2;
      osc1.connect(g1);
      osc2.connect(g2);
      g1.connect(oscGain);
      g2.connect(oscGain);

      const releaseTime = 0.12; // cathedral release tail
      const noteEndTime = startTime + duration + releaseTime;

      oscGain.gain.setValueAtTime(0.0001, startTime);
      oscGain.gain.linearRampToValueAtTime(gainLevel * 0.8, startTime + 0.02);
      oscGain.gain.setValueAtTime(gainLevel * 0.75, startTime + duration);
      oscGain.gain.exponentialRampToValueAtTime(0.0001, noteEndTime);

      osc1.start(startTime);
      osc2.start(startTime);
      osc1.stop(noteEndTime + 0.05);
      osc2.stop(noteEndTime + 0.05);
    } else {
      // Synth / Chiptune: square wave with resonant filter
      const osc = ctx.createOscillator();
      osc.type = 'square';
      osc.frequency.setValueAtTime(freq, startTime);

      const filter = ctx.createBiquadFilter();
      filter.type = 'lowpass';
      filter.frequency.setValueAtTime(freq * 3, startTime);

      osc.connect(filter);
      filter.connect(oscGain);

      oscGain.gain.setValueAtTime(0.001, startTime);
      oscGain.gain.linearRampToValueAtTime(gainLevel * 0.5, startTime + 0.01);
      oscGain.gain.exponentialRampToValueAtTime(0.0001, startTime + duration);

      osc.start(startTime);
      osc.stop(startTime + duration + 0.05);
    }
  }

  parseAbcEvents(abcText, tempoBpm) {
    const lines = abcText.split('\n');
    let unitDuration = 1 / 8; // default L: 1/8
    let meter = 4 / 4;
    const voiceLines = {};
    let currentVoice = '1';

    for (let line of lines) {
      const trimmed = line.trim();
      if (!trimmed || trimmed.startsWith('%') || trimmed.startsWith('w:') || trimmed.startsWith('W:')) continue;
      if (trimmed.startsWith('L:')) {
        const parts = trimmed.substring(2).trim().split('/');
        unitDuration = parseInt(parts[0]) / parseInt(parts[1]);
      } else if (trimmed.startsWith('M:')) {
        const m = trimmed.substring(2).trim();
        if (m === 'C' || m === '4/4') meter = 1;
        else {
          const parts = m.split('/');
          meter = parseInt(parts[0]) / parseInt(parts[1]);
        }
      } else if (trimmed.startsWith('V:')) {
        const match = trimmed.match(/V:\s*(\S+)/);
        if (match) currentVoice = match[1];
        if (!voiceLines[currentVoice]) voiceLines[currentVoice] = [];
      } else if (trimmed.startsWith('[V:')) {
        const match = trimmed.match(/\[V:\s*(\S+?)\](.*)/);
        if (match) {
          currentVoice = match[1];
          if (!voiceLines[currentVoice]) voiceLines[currentVoice] = [];
          voiceLines[currentVoice].push(match[2]);
        }
      } else if (!trimmed.includes(':') || trimmed.includes('|')) {
        if (!voiceLines[currentVoice]) voiceLines[currentVoice] = [];
        voiceLines[currentVoice].push(trimmed);
      }
    }

    // Default voice if none declared
    if (Object.keys(voiceLines).length === 0) {
      voiceLines['1'] = lines.filter(l => l.includes('|'));
    }

    // Seconds per whole note based on tempo
    // Q: 1/4 = tempoBpm -> quarter note duration = 60 / tempoBpm
    const quarterDuration = 60 / tempoBpm;
    const unitInSeconds = (unitDuration / 0.25) * quarterDuration;

    const allEvents = [];

    for (const [vName, contentList] of Object.entries(voiceLines)) {
      const fullVoiceStr = contentList.join(' ');
      const rawBars = fullVoiceStr.split('|').filter(b => b.trim() && b.trim() !== ']' && b.trim() !== '||');
      
      let currentTime = 0;
      let inSlur = false;

      for (const bar of rawBars) {
        const clean = bar.replace(/"[^"]*"/g, '').replace(/![^!]*!/g, '');
        let pos = 0;
        while (pos < clean.length) {
          if (clean[pos] === ' ' || clean[pos] === '\t') {
            pos++;
            continue;
          }

          if (clean[pos] === '(') {
            inSlur = true;
            pos++;
            continue;
          }
          if (clean[pos] === ')') {
            inSlur = false;
            pos++;
            continue;
          }

          let isStaccato = false;
          if (clean[pos] === '.') {
            isStaccato = true;
            pos++;
            if (pos >= clean.length) break;
          }

          // Bracketed Chords: e.g. [CFA]4 or .[CFA]4
          if (clean[pos] === '[') {
            const closeIdx = clean.indexOf(']', pos);
            if (closeIdx !== -1) {
              const chordContent = clean.substring(pos + 1, closeIdx);
              const afterClose = clean.substring(closeIdx + 1);
              const durMatch = afterClose.match(/^(\d*(?:\/\d*)?)/);
              const chordDurStr = durMatch ? durMatch[1] : '';
              let chordDurFactor = 1.0;
              if (chordDurStr) {
                if (chordDurStr.includes('/')) {
                  const p = chordDurStr.split('/');
                  chordDurFactor = (parseFloat(p[0]) || 1.0) / (parseFloat(p[1]) || 2.0);
                } else {
                  chordDurFactor = parseFloat(chordDurStr) || 1.0;
                }
              }
              const durationSeconds = chordDurFactor * unitInSeconds;

              let artFactor = 0.82;
              let artType = 'non-legato';
              if (isStaccato) {
                artFactor = 0.45;
                artType = 'staccato';
              } else if (inSlur) {
                artFactor = 1.04;
                artType = 'legato';
              }

              const innerRegex = /([_=\^]*[A-Ga-g][,\']*)(\d*(?:\/\d*)?)/g;
              let innerMatch;
              while ((innerMatch = innerRegex.exec(chordContent)) !== null) {
                const pStr = innerMatch[1];
                const parsedPitch = parseAbcPitch(pStr);
                if (parsedPitch) {
                  allEvents.push({
                    voice: vName,
                    time: currentTime,
                    duration: durationSeconds * artFactor,
                    freq: parsedPitch.freq,
                    midi: parsedPitch.midi,
                    articulation: artType
                  });
                }
              }

              currentTime += durationSeconds;
              pos = closeIdx + 1 + chordDurStr.length;
              continue;
            }
          }

          // Single note or rest
          const sub = clean.substring(pos);
          const singleMatch = sub.match(/^([_=\^]*[A-Ga-gzZxX][,\']*)(\d*(?:\/\d*)?)/);
          if (singleMatch) {
            const pitchStr = singleMatch[1];
            const durStr = singleMatch[2];
            let durFactor = 1.0;
            if (durStr) {
              if (durStr.includes('/')) {
                const p = durStr.split('/');
                durFactor = (parseFloat(p[0]) || 1.0) / (parseFloat(p[1]) || 2.0);
              } else {
                durFactor = parseFloat(durStr) || 1.0;
              }
            }
            const durationSeconds = durFactor * unitInSeconds;

            let artFactor = 0.82;
            let artType = 'non-legato';
            if (isStaccato) {
              artFactor = 0.45;
              artType = 'staccato';
            } else if (inSlur) {
              artFactor = 1.04;
              artType = 'legato';
            }

            if (!pitchStr.toLowerCase().startsWith('z') && !pitchStr.toLowerCase().startsWith('x')) {
              const parsedPitch = parseAbcPitch(pitchStr);
              if (parsedPitch) {
                allEvents.push({
                  voice: vName,
                  time: currentTime,
                  duration: durationSeconds * artFactor,
                  freq: parsedPitch.freq,
                  midi: parsedPitch.midi,
                  articulation: artType
                });
              }
            }
            currentTime += durationSeconds;
            pos += singleMatch[0].length;
          } else {
            pos++;
          }
        }
      }
    }

    allEvents.sort((a, b) => a.time - b.time);
    return allEvents;
  }

  playTune(tuneId, abcText, tempoBpm, instrument = "harpsichord", onFinish = null) {
    this.stop();
    this.init();

    let events = this.parseAbcEvents(abcText, tempoBpm);
    const compDef = (typeof COMPOSITIONS !== 'undefined') ? COMPOSITIONS[tuneId] : null;
    if (compDef && Array.isArray(compDef.accompaniment)) {
      events = events.concat(buildAccompaniment(abcText, tempoBpm, compDef.accompaniment));
      events.sort((a, b) => a.time - b.time);
    }
    if (events.length === 0) return;

    this.isPlaying = true;
    this.currentTuneId = tuneId;

    const startAudioTime = this.ctx.currentTime + 0.05;
    let maxEndTime = 0;

    for (const ev of events) {
      const noteStart = startAudioTime + ev.time;
      const noteEnd = noteStart + ev.duration;
      if (noteEnd > maxEndTime) maxEndTime = noteEnd;
      this.playNote(ev.freq, noteStart, ev.duration, instrument, ev.gain || 0.25, ev.articulation);
    }

    const totalDurationMs = (maxEndTime - this.ctx.currentTime) * 1000;
    this.timerId = setTimeout(() => {
      this.isPlaying = false;
      this.currentTuneId = null;
      if (onFinish) onFinish();
    }, totalDurationMs);
  }

  stop() {
    if (this.timerId) {
      clearTimeout(this.timerId);
      this.timerId = null;
    }
    if (this.ctx) {
      try {
        this.ctx.close();
      } catch (e) {}
      this.ctx = null;
    }
    this.isPlaying = false;
    this.currentTuneId = null;
  }
}

// Global synth instance
const synth = new WebAudioSynthesizer();

// --- Initialization & UI Setup ---
document.addEventListener('DOMContentLoaded', () => {
  // Theme Toggle
  const themeToggle = document.getElementById('themeToggle');
  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      const isDark = document.body.classList.contains('dark-theme');
      if (isDark) {
        document.body.classList.remove('dark-theme');
        document.body.classList.add('light-theme');
        themeToggle.querySelector('.theme-icon').textContent = '🌙';
        themeToggle.querySelector('.theme-label').textContent = 'Dark';
      } else {
        document.body.classList.remove('light-theme');
        document.body.classList.add('dark-theme');
        themeToggle.querySelector('.theme-icon').textContent = '☀️';
        themeToggle.querySelector('.theme-label').textContent = 'Light';
      }
    });
  }

  // Engrave all canonical compositions
  for (const [key, comp] of Object.entries(COMPOSITIONS)) {
    renderScore(comp.id, comp.abc);
    setupCardControls(comp);
  }

  // Setup Sandbox
  setupSandbox();
  setupCatalogPreviews();
});

function renderScore(id, abcText) {
  const container = document.getElementById(`score-${id}`);
  if (!container) return;
  if (typeof ABCJS !== 'undefined') {
    ABCJS.renderAbc(`score-${id}`, abcText, {
      responsive: "resize",
      add_classes: true,
      scale: 0.95
    });
  } else {
    container.innerHTML = `<pre style="padding:1rem; color:#f59e0b;">${abcText}</pre>`;
  }
}

function setupCardControls(comp) {
  const card = document.getElementById(`card-${comp.id}`);
  if (!card) return;

  const playBtn = card.querySelector('.btn-play');
  const tempoSlider = card.querySelector('.tempo-slider');
  const tempoVal = card.querySelector('.tempo-val');
  const instSelect = card.querySelector('.instrument-select');
  const abcToggle = card.querySelector('.abc-toggle-btn');
  const abcDrawer = card.querySelector('.abc-code-drawer');

  // ABC Drawer Toggle
  if (abcToggle && abcDrawer) {
    abcToggle.addEventListener('click', () => {
      const isHidden = abcDrawer.style.display === 'none' || !abcDrawer.style.display;
      abcDrawer.style.display = isHidden ? 'block' : 'none';
      abcToggle.textContent = isHidden ? 'Hide ABC Notation ▲' : 'View / Copy ABC Notation ▼';
    });
  }

  // Tempo slider
  if (tempoSlider && tempoVal) {
    tempoSlider.addEventListener('input', (e) => {
      tempoVal.textContent = `${e.target.value} BPM`;
    });
  }

  // Play button toggle
  if (playBtn) {
    playBtn.addEventListener('click', () => {
      if (synth.isPlaying && synth.currentTuneId === comp.id) {
        synth.stop();
        playBtn.innerHTML = '▶ Play Score';
        playBtn.classList.remove('is-playing');
        return;
      }

      // Reset any other play buttons
      document.querySelectorAll('.btn-play').forEach(b => {
        b.classList.remove('is-playing');
        if (b.id === 'sandboxPlayBtn') {
          b.innerHTML = '▶ Play Sandbox';
        } else {
          b.innerHTML = '▶ Play Score';
        }
      });

      const currentTempo = tempoSlider ? parseInt(tempoSlider.value) : comp.tempo;
      const currentInst = instSelect ? instSelect.value : comp.instrument;

      playBtn.innerHTML = '⏹ Stop';
      playBtn.classList.add('is-playing');
      synth.playTune(comp.id, comp.abc, currentTempo, currentInst, () => {
        playBtn.innerHTML = '▶ Play Score';
        playBtn.classList.remove('is-playing');
      });
    });
  }
}


function setupCatalogPreviews() {
  const previewBtns = document.querySelectorAll('.catalog-audition-btn');
  if (!previewBtns.length) return;

  previewBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      const tuneId = btn.getAttribute('data-tune');
      const comp = COMPOSITIONS[tuneId];
      if (!comp) return;

      if (synth.isPlaying && synth.currentTuneId === tuneId) {
        synth.stop();
        btn.innerHTML = '▶ Audition';
        btn.classList.remove('is-playing');
        return;
      }

      // Reset any active buttons
      document.querySelectorAll('.catalog-audition-btn, .btn-play').forEach(b => {
        b.classList.remove('is-playing');
        if (b.classList.contains('catalog-audition-btn')) {
          b.innerHTML = '▶ Audition';
        } else if (b.id === 'sandboxPlayBtn') {
          b.innerHTML = '▶ Play Sandbox';
        } else {
          b.innerHTML = '▶ Play Score';
        }
      });

      btn.innerHTML = '⏹ Stop';
      btn.classList.add('is-playing');

      synth.playTune(tuneId, comp.abc, comp.tempo, comp.instrument, () => {
        btn.innerHTML = '▶ Audition';
        btn.classList.remove('is-playing');
      });
    });
  });
}

function setupSandbox() {
  const sandboxText = document.getElementById('sandboxAbcText');
  // Preset Selector
  const presetSelect = document.getElementById('presetSelect');
  if (presetSelect && sandboxText) {
    presetSelect.addEventListener('change', () => {
      const tuneId = presetSelect.value;
      if (COMPOSITIONS[tuneId]) {
        sandboxText.value = COMPOSITIONS[tuneId].abc;
        if (sandboxTempo) {
          sandboxTempo.value = COMPOSITIONS[tuneId].tempo;
          if (sandboxTempoVal) sandboxTempoVal.textContent = `${COMPOSITIONS[tuneId].tempo} BPM`;
        }
        if (sandboxInst) {
          sandboxInst.value = COMPOSITIONS[tuneId].instrument;
        }
        renderSandboxScore();
      }
    });
  }

  const renderBtn = document.getElementById('sandboxRenderBtn');
  const playBtn = document.getElementById('sandboxPlayBtn');
  const tempoSlider = document.getElementById('sandboxTempo');
  const tempoVal = document.getElementById('sandboxTempoVal');
  const instSelect = document.getElementById('sandboxInstrument');

  if (tempoSlider && tempoVal) {
    tempoSlider.addEventListener('input', (e) => {
      tempoVal.textContent = `${e.target.value} BPM`;
    });
  }

  if (renderBtn && sandboxText) {
    renderBtn.addEventListener('click', () => {
      renderScore('sandbox', sandboxText.value);
    });
    // Initial sandbox render
    renderScore('sandbox', sandboxText.value);
  }

  if (playBtn && sandboxText) {
    playBtn.addEventListener('click', () => {
      if (synth.isPlaying && synth.currentTuneId === 'sandbox') {
        synth.stop();
        playBtn.innerHTML = '▶ Play Sandbox';
        playBtn.classList.remove('is-playing');
        return;
      }
      document.querySelectorAll('.btn-play').forEach(b => {
        b.classList.remove('is-playing');
        if (b.id === 'sandboxPlayBtn') {
          b.innerHTML = '▶ Play Sandbox';
        } else {
          b.innerHTML = '▶ Play Score';
        }
      });
      const bpm = tempoSlider ? parseInt(tempoSlider.value) : 112;
      const inst = instSelect ? instSelect.value : 'harpsichord';
      playBtn.innerHTML = '⏹ Stop';
      playBtn.classList.add('is-playing');
      synth.playTune('sandbox', sandboxText.value, bpm, inst, () => {
        playBtn.innerHTML = '▶ Play Sandbox';
        playBtn.classList.remove('is-playing');
      });
    });
  }
}
