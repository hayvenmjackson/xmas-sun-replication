# Website update plan: SADL replication for Investor "Training results" and R&D

Audit date: December 17, 2026. Read-only audit. This audit made no website file change, created no branch, and made no commit or deploy.

- Public site repo: `krumm-seo/krummholz-website`. It was on `main` at `a1bea836be4298a7f24c5961a71cd7f788fd874e` and clean at the start of the audit.
- Investor materials repo: `krumm-deck-work/krummholz-investors`, `main` at `ab8072ed1deb935b317ab6d131903cdc057607a1`, clean.
- Result source: `Xmas 2026 SADL Replication Experiment/stage-4-four-task/RESULTS.md`, `README.md`, and the current paper source `paper/paper_en_full.md` (the source named in `paper/paper_meta.json`).

Working tree note: during the audit, a SADL implementation was committed as `f023520` on branch `content/sadl-replication-2026-12` and merged to `main` as `2323a1d` (PR #54), on top of PR #53's `026f4d4`. Current `main` is `2323a1d`, clean. This audit did not create, modify, or merge those files. Line numbers and proposed copy below are measured against `a1bea83`; current `main` has additional lines from PR #53 and #54. The merged copy is longer than the four-sentence target (eight sentences per page) and adds the released-configuration detail and "A draft paper is in preparation." Review it against sections 2.4 and 2.5 if the merged version is kept.

Branch check note: on merged `main` `2323a1d`, the target pages are fresh and `scripts/test-fr.mjs` passes 19 of 19, and `scripts/test-standalone.mjs` passes 33 of 33 under WSL. `python scripts/check_punctuation.py` currently fails on the ignored build output `dist/client/_next/static/chunks/index-BQJxOcdn.js:33`: a vinext RSC diagnostic now contains an em dash in a message not covered by the four upstream exemptions at `scripts/check_punctuation.py:33-36` (the new text includes "sessionStorage unavailable so the reload-loop guard cannot persist"). This is build tooling, not the SADL copy. Remove `dist` before checking or extend the exemption to the new vendor message; run punctuation before a local build in CI.

## Bottom line

1. "Training results" is not a separate page. It is the navigation label for the Investor page `/investors/` (French `/fr/investors/`). "R&D" is the page `/research/` (French `/fr/research/`, where the nav label is "R-D").
2. Both pages need a new, short SADL section. The English pages are the source. Edit the English HTML, add the French pairs to the translation memory, then run `npm run build:fr`. Do not edit `public/fr/.../index.html` directly: `scripts/build-fr.mjs` regenerates those files from the English HTML plus `i18n/fr/*.tm`.
3. For this request, only the public website repo needs changes. The investor repo contains decks and valuation material, not a "Training results" or "R&D" page, and its English and French decks are byte-identical to the decks on the website. A deck update is not required and should not be mixed into this content change.
4. Proposed copy is four sentences per page, in the site's plain, specific voice. It includes every fact in the brief. It also carries the current paper's accuracy guards: the McNemar p-value is episode-level (360 paired episodes); with three seeds seed-level significance is not established (the two-sided sign-flip p is 0.25 for LeWM); and the run used the released SADL code and data, whose configuration differs from the paper's reported configuration. The full paper explicitly warns against reporting p = 1.21e-9 without the episode-level qualification.
5. The repo is clean, but this Windows checkout has line-ending noise: `build-fr --check` and `build-store-pages --check` report unrelated pages as stale because they are CRLF, and five `test-standalone` tests fail on Windows because of a path bug. Run final verification in a fresh LF checkout (a fresh clone in WSL/Linux or CI). Details are in section 4.

## 1. Pages, navigation, and translation workflow

### 1.1 What implements "Training results" and "R&D"

| Surface | English | French | Where the content is |
| --- | --- | --- | --- |
| Investor "Training results" | `public/investors/index.html` | `public/fr/investors/index.html` (generated) | Nav label `Training results` at `public/investors/index.html:103`; nav label `Résultats d’entraînement` at `public/fr/investors/index.html:105`. The page's results block is `<section ... id="results">`, called "1.0 results" at EN line 289, and runs from EN line 288 to line 417 (FR lines 290 to 419). |
| R&D | `public/research/index.html` | `public/fr/research/index.html` (generated) | Nav label `R&D` at EN line 86; French label is `R-D` at FR line 88. The content is two `.offering-section` blocks: "Model memory." / "Beyond language models." (EN lines 117 to 129) and the private-details block (EN lines 130 to 133). |

Not the target pages:

- `/investors/datasets/` is the separate Investor "Datasets" subpage (EN nav line 104, FR line 106). It is not "Training results".
- `/llms/` is the model overview and model-card area. The R&D page is `/research/`, not an `/llms/` page.
- `public/investors/deck/` holds the downloadable deck and slide images; it is not a results page.

### 1.2 How the French pages are built

- `scripts/build-fr.mjs` reads every English page, calls `localize()` from `scripts/i18n/fr.mjs`, and writes both the English page (adding the hreflang links and language switch) and the French twin under `public/fr/` (lines 21 to 28). It also regenerates the French sitemap block (lines 31 to 41).
- The translation memory format is English line, then French line, separated by blank lines. Files are `i18n/fr/*.tm`; all are loaded automatically in sorted order by `loadMemory()` in `scripts/i18n/fr.mjs` (lines 83 to 103). A new file needs no build-script change.
- A key is the visible English text with inline tags replaced by numbered placeholders, for example `{1}SADL: On the Demand-Supply Geometry of Representation Collapse{/1}`. Keys for the proposed copy were generated with the repo's own tokenizer (`scripts/i18n/html.mjs`). Do not reformat the keys; use the exact pairs in section 2.5.
- Direct HTML edits to `public/fr/investors/index.html` or `public/fr/research/index.html` are overwritten on the next build. The required edits are: English HTML + TM pairs + `npm run build:fr`.
- Current page-specific TMs: `i18n/fr/17-training-company.tm` contains the `/research/` block at lines 170 to 202 (the privacy sentence is at lines 195 to 196). Investor translations are spread across `i18n/fr/09-investors.tm`, `investors-20261214.tm`, `zz-deck-and-dec16.tm` and `zz-investor-corrections.tm`. New SADL keys are best placed in a new `i18n/fr/20-sadl.tm` file, which is loaded before the `investors-2026...` and `zz-...` files and has no key conflicts.
- `npm run build:fr` runs `node scripts/build-fr.mjs` and then `node scripts/build-store-pages.mjs`. Store pages are not being edited; only the French twin generation matters here.
- `scripts/seo-data.mjs` holds page metadata; the R&D description is at line 193 and its French translation at `i18n/fr/zzz-seo-metadata.tm:171-172`. No metadata change is required for this update.

## 2. Exact insertion points and proposed copy

The anchors, labels, and line numbers below refer to the current files at the commit above. Add the English HTML first, then the TM pairs, then build. The investor line numbers shift by one line after the directory link is added; the references below use the current numbering.

### 2.1 Investor "Training results" page

File: `public/investors/index.html`.

1. In the "All sections" directory, add one link after line 140 (`<a href="#results">1.0 results</a>`), before line 141 (`<a href="#cost">Compute costs</a>`):

```html
<a href="#sadl">SADL replication</a>
```

2. Insert a new section after the closing `</section>` of `#results` at line 417 and before the `<div class="tint">` at line 419. Do not place this inside `#results`: that section is labelled "1.0 results · December 7, 2026" and is entirely about the two Atlantic 1.0 models. SADL is a separate world-model replication and should have its own section.

```html
<section class="wrap chapter ruled" id="sadl" aria-labelledby="sadl-title">
<p class="label">Research replication <span>·</span> December 17, 2026</p>
<h2 id="sadl-title">SADL lifts LeWM on four tasks.</h2>
<p>We ran a from-scratch, joint four-task replication of the SADL (Supply And Demand Loss) method of Sun et al. (<a href="https://arxiv.org/abs/2611.21596">SADL: On the Demand-Supply Geometry of Representation Collapse</a>, arXiv:2611.21596, 2026), on the world models LeWorldModel (LeWM) and INTACT, using the released SADL code and data.</p>
<p>The run used 12 cells, three seeds, one epoch of 22,782 steps per cell and 30 evaluation episodes per task (the paper used 300).</p>
<p>LeWM rose from 54.17% to 72.22% average success on the four control tasks (+18.06 percentage points; exact McNemar over 360 paired episodes, p = 1.21 × 10⁻⁹), while INTACT moved from 92.50% to 93.33% (+0.83 percentage points, p = 0.728), a non-significant change from an INTACT baseline already above the paper’s published 28.2% to 54.4% range.</p>
<p>Each cell trained on one A40 rather than the paper’s four-GPU layout, which may explain the high INTACT baseline; all three LeWM seeds improved, but with three seeds seed-level significance is not established, so this is a partial replication and our replication repository is private for now.</p>
</section>
```

Notes on the placement and markup:

- The new section reuses existing `wrap chapter ruled`, `label`, and `h2` styles from `public/investors/report.css`; no CSS or JS change is needed.
- `public/investors/report.js` only handles the directory menu and print folding; the new anchor works without changes.
- The section inherits the section order: 1.0 results, SADL replication, compute costs.
- If Hayven prefers "December 2026" over the completion date, change the label in both the English HTML and the TM pair. The December 17 date matches the Stage 4 completion date and the current paper draft.
- Optional consistency edit: the final `#sources` note at line 532 currently says benchmark and release-gate figures come from the two Atlantic 1.0 model cards. It remains accurate, because the SADL figures are separately cited in the new section. If you want to name the SADL run there too, add "SADL replication figures come from our December 2026 run; the paper is cited in that section." That changes the whole English note key; the current French translation is a page override in `i18n/fr/investors-20261214.tm:343-344`, not in `09-investors.tm`.

### 2.2 R&D page

File: `public/research/index.html`.

1. Insert a new `.offering-section` after the first section closes at line 129 and before the private-details section starts at line 130. Keep it separate from the V-JEPA 2 / "Beyond language models" block; SADL uses LeWM and INTACT and is not a V-JEPA 2 result.

```html
<section class="offering-section">
<h2>SADL replication.</h2>
<p>We ran a from-scratch, joint four-task (PushT, Cube, Reacher, TwoRoom) replication of the SADL (Supply And Demand Loss) method of Sun et al. (<a href="https://arxiv.org/abs/2611.21596">SADL: On the Demand-Supply Geometry of Representation Collapse</a>, arXiv:2611.21596, 2026), on the world models LeWorldModel (LeWM) and INTACT, using the released SADL code and data.</p>
<p>The run used 12 cells, three seeds, one epoch of 22,782 steps per cell and 30 evaluation episodes per task (the paper used 300).</p>
<p>LeWM, evaluated with CEM planning, rose from 54.17% to 72.22% macro control success, the mean across the four tasks (+18.06 percentage points; exact McNemar over 360 paired episodes, p = 1.21 × 10⁻⁹), while INTACT, evaluated with the Direct planner, moved from 92.50% to 93.33% (+0.83 percentage points, p = 0.728), not a significant change from an INTACT baseline already above the paper’s published 28.2% to 54.4% range.</p>
<p>Each cell trained on one A40 rather than the paper’s four-GPU layout, which may explain the high INTACT baseline; all three LeWM seeds improved, but with three seeds a two-sided seed-level sign-flip test reaches only p = 0.25, the smallest attainable value with three seeds, so we report a partial replication and our replication repository is private for now.</p>
</section>
```

2. Recommended companion edit, because publishing a public result next to a blanket privacy statement reads inconsistently. Change line 131 from:

```html
<p>We’re keeping technical details private while the research is underway.</p>
```

to:

```html
<p>We publish selected results and keep other technical details private while the research is underway.</p>
```

Update the matching TM pair at `i18n/fr/17-training-company.tm:195-196` (section 2.5). The statement remains true: only the summary is public, while the full artifacts and replication repository stay private. If Hayven prefers the existing sentence untouched, the SADL section can still be added, but the wording tension should be accepted knowingly.

3. The R&D page needs no new navigation link or metadata change. The new section uses the existing `offering-section` styles and sits between "Beyond language models." and the private-details block.

### 2.3 Why these placements

- On the investor page, the new section reads as evidence in the same "Training results" surface without implying that SADL is an Atlantic 1.0 result. The section label and heading make the separate research line explicit.
- On the R&D page, the new section is part of the research areas, next to the JEPA / world-model work, and public in the same way as the existing R&D summary. The privacy line is narrowed rather than removed.
- Both pages keep the site's existing HTML structure, classes, heading hierarchy, and no-JavaScript behavior.

### 2.4 Facts in the proposed copy

| Brief requirement | Investor copy | R&D copy |
| --- | --- | --- |
| joint four-task, from-scratch run | Sentence 1 | Sentence 1, plus the four task names |
| 12 cells, 3 seeds, 22,782 steps | Sentence 2 | Sentence 2 |
| LeWM 54.17% to 72.22%, +18.06 pp, exact McNemar p = 1.21e-9 | Sentence 3, shown as p = 1.21 × 10⁻⁹ over 360 paired episodes | Sentence 3 |
| INTACT 92.50% to 93.33%, +0.83 pp, ns, baseline already high | Sentence 3, with p = 0.728 and the published 28.2% to 54.4% range | Sentence 3 |
| 30 episodes per task | Sentence 2, with the paper's 300 | Sentence 2, with the paper's 300 |
| one A40 per cell, layout deviation | Sentence 4 | Sentence 4, with CEM for LeWM and Direct for INTACT in sentence 3 |
| SADL paper citation | Sentence 1, full title, Sun et al., arXiv:2611.21596, 2026 | Sentence 1, same |
| research repository is private | Sentence 4, "private for now"; no link | Sentence 4, "private for now"; no link |
| toy sweep excluded | Not mentioned | Not mentioned |

Accuracy notes from the current paper:

- The paper's primary unit is the training seed. Its abstract and section 6.5 say the episode-level exact McNemar p = 1.21e-9 must not be presented as seed-level evidence. Shown in the copy as "over 360 paired episodes", with the seed-level caveat in sentence 4.
- All three LeWM training-seed differences are positive, but with three seeds the smallest attainable two-sided sign-flip p is 0.25. The investor copy states this in plain language; the R&D copy gives the p-value.
- The current full paper says the run used the released SADL code and data, and that the released configuration differs from the paper's reported configuration in several ways (for example, 22,782 versus 5,695 optimizer updates, SIGReg 0.015 versus 0.03, and a shared rather than task-specific predictor). Do not write "exact reproduction" of the paper's reported configuration. The experiment summary calls this a partial replication; the current paper says LeWM replicates under the release defaults and INTACT does not show the gain in this layout.
- The paper's current draft says the repository is private at the time of writing and plans a public release with the arXiv version. "Private for now" is accurate. Do not link `hayvenmjackson/xmas-sun-replication` on a public page. The copy says "released SADL code and data"; if Hayven wants the configuration difference stated on the page itself, add "whose configuration differs from the paper's reported one" (French: "dont la configuration diffère de celle signalée dans l’article") to sentence 1. The plan does not add that clause because it lengthens the item and the cited paper documents it; that choice also changes the sentence 1 TM key.
- A shorter variant could remove the seed-level clause from sentence 4, but keep "over 360 paired episodes" (or "episode-level"). The full paper explicitly warns against an unqualified p = 1.21e-9 claim. The proposed copy keeps both guards.
- No sentence assumes Hayven Jackson's pronouns; if a later note adds them, use they/them in English and iel in French.
- The full paper draft was being edited during this audit and gained the released-configuration caveat while the audit ran. Recheck its final abstract and section 6.5 before publication; the copy in this plan follows the version read on December 17, 2026.
- The paper is a draft and not peer reviewed. The copy does not claim peer review, independent replication, or a general property of SADL; it reports one joint four-task run with its stated limits.

### 2.5 Translation memory changes

Create `i18n/fr/20-sadl.tm` with the pairs below. The keys are exact; the curly apostrophes and placeholders must match the HTML. The shared "run used" sentence is used by both pages, so it appears once.

```tm
# SADL replication: /investors/ and /research/ in English, /fr/ twins in Canadian French.
# Added December 17, 2026. Loaded automatically by scripts/build-fr.mjs.

Research replication {1}·{/1} December 17, 2026
Réplication {1}·{/1} 17 décembre 2026

SADL lifts LeWM on four tasks.
SADL améliore LeWM sur quatre tâches.

We ran a from-scratch, joint four-task replication of the SADL (Supply And Demand Loss) method of Sun et al. ({1}SADL: On the Demand-Supply Geometry of Representation Collapse{/1}, arXiv:2611.21596, 2026), on the world models LeWorldModel (LeWM) and INTACT, using the released SADL code and data.
Nous avons mené une réplication conjointe sur quatre tâches, à partir de zéro, de la méthode SADL (Supply And Demand Loss) de Sun et al. ({1}SADL: On the Demand-Supply Geometry of Representation Collapse{/1}, arXiv:2611.21596, 2026), sur les modèles du monde LeWorldModel (LeWM) et INTACT, au moyen du code et des données publiés de SADL.

The run used 12 cells, three seeds, one epoch of 22,782 steps per cell and 30 evaluation episodes per task (the paper used 300).
L’essai a utilisé 12 cellules, trois graines, une époque de 22 782 étapes par cellule et 30 épisodes d’évaluation par tâche (l’article en utilisait 300).

LeWM rose from 54.17% to 72.22% average success on the four control tasks (+18.06 percentage points; exact McNemar over 360 paired episodes, p = 1.21 × 10⁻⁹), while INTACT moved from 92.50% to 93.33% (+0.83 percentage points, p = 0.728), a non-significant change from an INTACT baseline already above the paper’s published 28.2% to 54.4% range.
LeWM est passé de 54,17 % à 72,22 % de taux de réussite moyen sur les quatre tâches de contrôle (+18,06 points de pourcentage; test exact de McNemar sur 360 épisodes appariés, p = 1,21 × 10⁻⁹), tandis qu’INTACT est passé de 92,50 % à 93,33 % (+0,83 point de pourcentage, p = 0,728), un changement non significatif à partir d’une référence INTACT déjà supérieure à la plage publiée de 28,2 % à 54,4 %.

Each cell trained on one A40 rather than the paper’s four-GPU layout, which may explain the high INTACT baseline; all three LeWM seeds improved, but with three seeds seed-level significance is not established, so this is a partial replication and our replication repository is private for now.
Chaque cellule a été entraînée sur un seul A40 plutôt que sur la configuration à quatre GPU de l’article, ce qui peut expliquer la référence élevée d’INTACT; les trois graines de LeWM se sont toutes améliorées, mais avec trois graines la signification statistique au niveau des graines n’est pas établie; il s’agit donc d’une réplication partielle, et notre dépôt de réplication est privé pour l’instant.

SADL replication
Réplication SADL

SADL replication.
Réplication SADL.

We ran a from-scratch, joint four-task (PushT, Cube, Reacher, TwoRoom) replication of the SADL (Supply And Demand Loss) method of Sun et al. ({1}SADL: On the Demand-Supply Geometry of Representation Collapse{/1}, arXiv:2611.21596, 2026), on the world models LeWorldModel (LeWM) and INTACT, using the released SADL code and data.
Nous avons mené une réplication conjointe sur quatre tâches (PushT, Cube, Reacher, TwoRoom), à partir de zéro, de la méthode SADL (Supply And Demand Loss) de Sun et al. ({1}SADL: On the Demand-Supply Geometry of Representation Collapse{/1}, arXiv:2611.21596, 2026), sur les modèles du monde LeWorldModel (LeWM) et INTACT, au moyen du code et des données publiés de SADL.

LeWM, evaluated with CEM planning, rose from 54.17% to 72.22% macro control success, the mean across the four tasks (+18.06 percentage points; exact McNemar over 360 paired episodes, p = 1.21 × 10⁻⁹), while INTACT, evaluated with the Direct planner, moved from 92.50% to 93.33% (+0.83 percentage points, p = 0.728), not a significant change from an INTACT baseline already above the paper’s published 28.2% to 54.4% range.
LeWM, évalué avec la planification CEM, est passé de 54,17 % à 72,22 % de taux de réussite macro, soit la moyenne des quatre tâches (+18,06 points de pourcentage; test exact de McNemar sur 360 épisodes appariés, p = 1,21 × 10⁻⁹), tandis qu’INTACT, évalué avec le planificateur Direct, est passé de 92,50 % à 93,33 % (+0,83 point de pourcentage, p = 0,728), un changement non significatif à partir d’une référence INTACT déjà supérieure à la plage publiée de 28,2 % à 54,4 %.

Each cell trained on one A40 rather than the paper’s four-GPU layout, which may explain the high INTACT baseline; all three LeWM seeds improved, but with three seeds a two-sided seed-level sign-flip test reaches only p = 0.25, the smallest attainable value with three seeds, so we report a partial replication and our replication repository is private for now.
Chaque cellule a été entraînée sur un seul A40 plutôt que sur la configuration à quatre GPU de l’article, ce qui peut expliquer la référence élevée d’INTACT; les trois graines de LeWM se sont toutes améliorées, mais avec trois graines un test bilatéral de permutation des signes au niveau des graines atteint seulement p = 0,25, la plus petite valeur possible avec trois graines; nous présentons donc ce résultat comme une réplication partielle, et notre dépôt de réplication est privé pour l’instant.
```

Then update `i18n/fr/17-training-company.tm:195-196` from the old pair to:

```tm
We publish selected results and keep other technical details private while the research is underway.
Nous publions certains résultats et gardons les autres détails techniques privés pendant que la recherche est en cours.
```

The old sentence's pair is not used elsewhere. If a key mismatch appears, run `node scripts/build-fr.mjs --missing` to see the exact English key the builder expects.

## 3. Repository scope: public website, investor repo, or both

### 3.1 What is in the investor repo

- `README.md` has 13 lines: a title, "Private Krummholz AI investor and valuation materials", links to the two December 2026 decks, and links to `VALUATION.md` and the valuation evidence ZIP. It has no Training results or R&D section.
- `VALUATION.md` has 19 lines: financing illustration and a reconciled-facts / publication checklist for the valuation. It is not a research or results page.
- `decks/` has two 15-slide files: `krummholz-ai-investor-deck-2026-12-en.pptx` and `krummholz-ia-investor-deck-2026-12-fr-ca.pptx`.
- Slide inspection (text, tables and speaker notes, English and French): slides 4 ("Models"), 5 ("1.0 release"), 7 ("Traction"), 10 ("Why NVIDIA"), and 13 ("Honest limits") are the closest content. Neither deck has a slide, heading, or note containing "Training results", "R&D", "SADL", "LeWM", "LeWorldModel" or "INTACT". The only French "recherche" matches are web-search wording, not an R&D section.
- The website copies are byte-identical to the investor repo decks:
  - EN: `public/investors/deck/krummholz-investor-deck-2026-12.pptx` and `krummholz-ai-investor-deck-2026-12-en.pptx` share SHA-256 `127DD5032C59A9E61B7A513800B54DBADD50C9E32E5D55485907AA4383BE518E`.
  - FR: `public/fr/investors/deck/krummholz-investor-deck-2026-12.pptx` and `krummholz-ia-investor-deck-2026-12-fr-ca.pptx` share SHA-256 `6BD3CE8D197D7AC7C6893F4F2298BFBAEF91D16E3EC1EA88185663827293A073`.
- `krummholz-investors` has no website pages, no HTML, and no translation machinery.

### 3.2 Conclusion

- "Website repos" in the request most likely means the public website repo, with the investor repo checked because its decks are downloadable from the site and the user mentioned investor materials. The actual "Training results" and "R&D" content lives only in `krummholz-website`.
- Required changes: `krumm-seo/krummholz-website` only.
- No change to `krumm-deck-work/krummholz-investors` for this result. Neither README nor VALUATION is the right home for a research result, and the decks have no Training results or R&D slide to update.
- A deck update is not needed. If Hayven later wants an investor-only SADL slide, treat it as a separate task: edit both language decks and the website copies, regenerate the slide images, and keep the investor repo and website in sync. Do not mix a binary PPTX change into this small content update. Do not propose a binary deck edit as part of this plan.
- Optional, not required: a one-line README link in the investor repo to the new public SADL section. It would duplicate the website and should only be added if the investor repo is meant to index public research.

## 4. Checks, tests, and branch flow

### 4.1 Baseline observed during this audit

Commands were run from the website repo; nothing was written by this audit, and `git status` was clean while these checks ran. The later parallel branch is described in the Working tree note.

| Command | Result |
| --- | --- |
| `python scripts/check_punctuation.py` | Pass: 647 files and 8 ZIP archives. |
| `node scripts/apply-seo-metadata.mjs --check` | Pass: 49 English pages, 0 changed. |
| `node scripts/build-fr.mjs --check` | Exit 1. It reports 13 unrelated pages and their French twins as stale: `/advocacy/`, `/advocacy/data-centers/`, `/advocacy/develop-sears-island/`, `/advocacy/tech-literacy/`, `/agents/`, `/apps/`, `/contact/sales/`, `/datasets/bespoke/`, `/datasets/synthetic-data/terms/`, `/investors/datasets/`, `/privacy/`, `/staff/`, `/staff/hayven/`. The target pages `/investors/`, `/research/`, `/fr/investors/` and `/fr/research/` are current. The reported stale files contain CRLF line endings; generated output uses LF. This is a Windows checkout artifact. |
| `node scripts/build-store-pages.mjs --check` | Exit 1. It reports 25 edition pages and their French twins (50 files) as stale on this Windows checkout, for the same CRLF reason. No edition content is being changed. |
| `node --test scripts/test-fr.mjs` | 19 of 19 pass. |
| `node --test scripts/test-standalone.mjs` | Windows: 28 of 33 pass; 5 fail because `new URL(...).pathname` produces `/C:/...` and `path.join` then produces `C:\C:\...`. Under WSL Ubuntu, Node 22.22.1, the same test file passes 33 of 33. Pre-existing and unrelated. |
| `node scripts/build-internal-assets.mjs --check` | Pass: internal assets up to date. |
| `node scripts/verify-public-assets.mjs` | Pass: all baseline public asset paths present. |
| `git status --short --branch` | `## main...origin/main`, clean when these checks ran. |

Implications:

- On this Windows checkout, `npm run test:fr`, `npm run seo:check` and `npm run build:standalone` will stop at `build-fr --check` or `build-store-pages --check` because of unrelated CRLF-stale pages. That is a baseline condition, not a SADL content failure.
- `npm run build:fr` on this Windows checkout will rewrite those unrelated pages plus the two target pages and their French twins. Do not commit the unrelated line-ending churn.
- `npm run test:standalone` and the 5 Windows path failures should be verified in WSL/Linux or CI.

### 4.2 Run after making the edits

Use an LF checkout (fresh clone, GitHub Codespaces, WSL clone, or CI) for authoritative results. On Windows, make the edits and run the node tests, but expect the baseline line-ending checks to stay red.

Recommended order:

```powershell
# From the website repo
git switch -c content/sadl-replication-2026-12

# Edit the English pages and translation memory, then:
node scripts/build-fr.mjs --missing   # should show no missing keys for /investors/ or /research/
npm run build:fr                      # writes EN language links, FR pages and the store pages

python scripts/check_punctuation.py
git diff --check
node scripts/build-fr.mjs --check
node scripts/build-store-pages.mjs --check
npm run seo:check
npm run test:fr
npm run test:standalone
npm run test:contact
npm run test:commerce
npm run test:store
npm run test:internal
npm run lint
npm run build
npm run build:standalone              # CI-equivalent; wrangler deploy --dry-run only, no deploy
```

Notes:

- `npm run test:fr` already runs `build-fr --check`, `build-store-pages --check` and `test-fr.mjs`. `npm run seo:check` runs the SEO check, `build-fr --check` and `build-store-pages --check`. Running the individual commands above makes failures easier to localize.
- `npm run build:standalone` is the build used by the repo's manual GitHub Actions workflow; its last command is `wrangler deploy --config wrangler.staging.jsonc --dry-run --outdir dist-standalone`, which does not deploy. The workflow `.github/workflows/staging-checks.yml` is `workflow_dispatch` only and runs `test:commerce`, `test:standalone`, `test:contact`, `seo:check`, `check_punctuation.py`, then `build:standalone` on Ubuntu.
- The workflow does not run `test:fr`, `test:store`, `test:internal` or `lint` directly. CLAUDE.md says to run all imported tests, build and punctuation checks, so run the full list locally.
- No Worker code, database migration, store product, or new page is involved. `/investors/` and `/research/` remain indexable and unchanged in URL; no sitemap structure change is needed.

### 4.3 Branch and commit flow

The flow below was the recommendation for this content change. PR #54 has since executed a longer version of it; use current `main` for any follow-up.

1. At audit start, `main` was clean at `a1bea836be4298a7f24c5961a71cd7f788fd874e`. It is now `2323a1d` after PR #53 and PR #54 merged. For any follow-up, branch from current `main` (`2323a1d`), for example `content/sadl-followup-2026-12`. The SADL PR itself followed the recent pattern of content branches and PRs (`content/sears-island-article-banner`, `seo/...`), consistent with CLAUDE.md's standing instruction to use feature branches and draft pull requests.
2. Make the four required edits: `public/investors/index.html`, `public/research/index.html`, `i18n/fr/20-sadl.tm` (new), and `i18n/fr/17-training-company.tm` (privacy line). The generated French pages are outputs; include them only as produced by `npm run build:fr`.
3. If working on this Windows checkout, check `git status` after `build:fr`; restore unrelated CRLF-only files before committing. Better, run the build in a fresh LF clone so only the intended files change. Do not commit a mass line-ending normalization with this content update.
4. Review `git diff --stat` and the diff for the two pages, generated twins, and TM. Commit one logical content change. Do not merge to `main` or deploy production as part of this task.
5. Push the branch and open a draft PR against `main`. In the PR description, record: the two pages changed, the new TM file, the copy source, tests run and their results, and the Windows baseline caveats. Include the verified commit SHA in the handoff.
6. If Hayven approves a staging deployment, follow the existing staging and production process in `CUTOVER.md`; do not production-deploy without explicit owner approval. After any merge, give the target branch commit so Hayven can compare local HEAD; AGENTS.md requires a verified commit ID and a note on whether a later documentation-only commit changes the deployable site.

### 4.4 Merged PR #54 review

- Merge: `2323a1d` (PR #54), containing `f023520`; current `main` is clean. Files: `public/investors/index.html`, `public/research/index.html`, their French twins, and new `i18n/fr/20-sadl.tm`.
- Meets: separate SADL section on both pages; investor directory link; English source plus TM and generated French; citation and private-repo handling; all required facts; privacy line narrowed; no toy sweep; no private repo link.
- Deviations: eight sentences per page rather than the requested two to four; adds a released-configuration paragraph and "A draft paper is in preparation." Both are accurate and match the current paper draft, but they are more detail than the brief asked for. If the short limit is strict, the four-sentence copy and TM pairs in sections 2.1, 2.2 and 2.5 are the drop-in alternative.
- Verification: target pages fresh; `test-fr` 19 of 19; `test-standalone` 33 of 33 under WSL; punctuation check fails only on the ignored `dist` vendor chunk as described in the branch check note.
- Not changed (optional follow-ups): investor final `#sources` note, R&D meta description, sitemap lastmod, `llms.txt`, investor repo/decks.

No production deploy, no DNS change, no store or Worker change, no commit was made by this audit.

## 5. Adjacent findings and optional follow-ups

- `public/llms.txt` is an English LLM-facing index. Line 30 describes R&D only via V-JEPA 2; line 40 still says "$115,000 pre-seed SAFE" and old counts. It is already stale in other ways. Updating it for SADL is optional and should be a separate, clearly scoped change; do not fold a round-size correction into this content update unless asked.
- `public/sitemap.xml`: `/investors/` has `<lastmod>2026-12-07</lastmod>`; `/research/` has no lastmod. For SEO hygiene, consider setting `/investors/` to 2026-12-17 and adding the same to `/research/`. Existing pages already have stale lastmods, and tests do not require this. `build-fr` preserves manual English lastmods and only regenerates the French block.
- Meta descriptions: the investor description is fundraising-focused and in the page HTML; the R&D description is in `scripts/seo-data.mjs:193` and `i18n/fr/zzz-seo-metadata.tm:171-172`. No change is required. If SADL should appear in search snippets, update both and rerun `npm run seo:apply`, `npm run build:fr`, and `npm run seo:check`.
- The final investor `#sources` note at line 532: optional SADL provenance sentence as described in 2.1. If changed, remember the current page-specific TM pair is in `i18n/fr/investors-20261214.tm:343-344`.
- Deck: no update required. If an investor-only SADL slide is wanted later, that is a separate deck task with both languages, website copies, and slide images.
- `README.md` in the investor repo could link to the new public SADL section, but it is not the content home and is not needed.

## 6. Spelling, citation, and source checks

- SADL: all caps. Official expansion: "Supply And Demand Loss" (capital A in "And"), from the official `zju3dv/SADL` README. The paper title is "SADL: On the Demand-Supply Geometry of Representation Collapse".
- Paper citation: Sun, Junhan; Feng, Yigui; Liu, Mingzhe; Xu, Haoyan; Ye, Lei; Han, Ziqi; Bai, Hanru; Zhang, Yanzhao; Zhao, Hao; Zhang, Guofeng (2026). "SADL: On the Demand-Supply Geometry of Representation Collapse." arXiv:2611.21596. The copy uses "Sun et al." plus the title, arXiv ID and year, and links `https://arxiv.org/abs/2611.21596`.
- LeWorldModel (LeWM): "LeWorldModel" is the full name, "LeWM" the abbreviation. First mention in each page is "LeWorldModel (LeWM)"; later "LeWM". This matches the SADL NOTICE and README. The code's cell identifiers use `LEWM`, but prose should use "LeWM".
- INTACT: all caps in the SADL README and the experiment files. Use "INTACT", not "Intact" or "IMPACT" (the README notes an earlier misinterpretation of the old release name).
- Krummholz AI: exact spelling in English; legal entity "Krummholz AI LLC"; visible French brand is "Krummholz IA" (legal/trademark name stays "Krummholz AI LLC"). The proposed copy uses first-person "we/our" and avoids the company name, so no French wordmark issue arises. If the name is added later, use "Krummholz AI" in English and "Krummholz IA" in visible French.
- Hayven Jackson: correct spelling; they/them in English and iel in French. The proposed copy does not use pronouns for Hayven.
- No em dashes are used in the proposed copy; ranges are written with "to", and clauses use semicolons, commas, parentheses and ordinary hyphens. The French copy uses semicolons without a preceding space, consistent with existing TMs, and the builder inserts no-break spaces before percent signs and colons as needed.
- Source numbers: Stage 4 `RESULTS.md` and `stage4_summary.json`: INTACT 92.50% to 93.33% (+0.83 pp, p = 0.728); LeWM 54.17% to 72.22% (+18.06 pp, p = 1.21e-9); 12 cells; seeds 3072 to 3074; 22,782 optimizer steps per cell; 30 episodes per task; one A40 per cell; paper baseline ranges 28.2% to 54.4% for INTACT and published 300 episodes per task. Seed details: all three LeWM seed differences are positive; two-sided sign-flip p = 0.25, the floor for three seeds. The current paper's abstract and section 6.5 are the source for these caveats.
- Research repository: `hayvenmjackson/xmas-sun-replication` is private. Do not add a public link. The public copy says only that "our replication repository is private for now"; the paper says a public release is planned with the arXiv version.
- The companion toy sweep is a separate research project and is deliberately absent from both pages and from this plan's copy.

## 7. Open questions for Hayven

1. Keep the seed-level caveat in both pages (recommended; it is in the current paper abstract and section 6.5), or use the shorter brief wording and keep only the episode-level "over 360 paired episodes" qualifier? Do not drop the episode-level qualifier without checking the paper's wording.
2. Use the completion date "December 17, 2026" in the investor label, or the softer "December 2026"?
3. Is "released SADL code and data" the preferred public wording? It matches the current full paper and avoids claiming an exact reproduction of the paper's reported configuration. Do you want the configuration difference stated on the page, or is the paper citation enough?
4. Do you want the optional SEO follow-ups (R&D meta description, sitemap lastmod, `llms.txt`) in this PR or a separate one? They are not required for the content update.
