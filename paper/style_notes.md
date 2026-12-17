# Style notes for the SADL replication paper

**For:** Hayven Jackson, Krummholz AI  
**Date:** December 17, 2026  
**Scope:** evidence from Hayven's public and investor prose and deck copy, recommendations for an arXiv-style single-author replication paper, a French-language note, and checks against the current December 17 draft ([paper_en_full.md][DRAFT]).

## 0. Bottom line

Hayven's public voice is a lab report written by someone who trusts the reader. Sentences are short. The result comes first, with the count and the denominator. The comparison is named. The limit is stated in the same paragraph as the result. "We" carries the work; "I" carries judgment, verification and responsibility. There is no hype and no em dash.

The current draft already sounds like this in most places. It uses "we" consistently, reports the paper-to-release protocol mismatch, keeps the INTACT baseline anomaly in the abstract and the limitations, and does not use em dashes. The remaining work is consistency, length, and a few phrases that announce candor or overstate the seed-level evidence.

The paper should sound like the signed release notes and field notes. It should not sound like the investor deck, and it should not sound like the SADL working notes.

Three rules matter most:

1. State the result, then what it does and does not show.
2. Use exact numbers, exact tests and plain words.
3. Use "we" for the work and "I" for the judgment.

## 1. Evidence, attribution and confidence

**Primary evidence, likely Hayven's own voice:**

- The signed release notes: [Atlantic 1.0][A1] and [Atlantic v0.9][A09]. Both say "Release notes by Hayven Jackson."
- The field notes: [Atlantic v8.2][A82] and [Sebago][SEB]. The v8.2 note is the closest thing to a research report in the public corpus: it reports paired tests, per-cell counts, a p-value and a negative result.
- The [training notes][TRN] and the [Atlantic 27B 1.0 model card][MC]. These are the best models for how Hayven writes method, evaluation and limitations.
- The public [investor page][INV] and the signed [data-center essay][OPED]. The investor page shows the same voice under commercial constraints. The essay shows the personal "I" voice at full strength.
- The [model constitution][CONST] states the values behind the prose: "Show the units, the assumptions, the calculation and the source." "The model says what is true as best it can determine it, how sure it is, and what it does not know." "No flattery, no fawning, no manipulation."
- The [November 2026 deck][DECK] and its speaker notes. This is marketing copy, and it has been retired. Use it for rhythm and contrast, not for the paper's register.

**House rule: no em dashes.** This is enforced in code. [check_punctuation.py][PUNCT] fails any current source or published text containing U+2014, including nested HTML entities and escaped Unicode forms. The [internal editor][EDITOR] rejects an em dash with: "The site style rules do not allow em dashes. Replace them with commas, colons or separate sentences." The [French typography test][FRTEST] also checks for no em dashes, a space before colons, and spaces inside guillemets. The public HTML has zero em dashes in visible text.

**Working notes are not prose models.** The [SADL README][SADL-README] has 23 em dashes. The Stage 4 [PROTOCOL][P4] and [RESULTS][R4] have 6 each; the Stage 3 [RESULTS][R3] has 5; [VALUATION.md][VAL] has 1. These files are valuable for facts, decision rules and caveat logic, but they use stage codes ("2b", "3a", "4T"), compressed status bullets, arrows, and third-person compliance phrasing. Do not import that style into the paper. Some of their sentences are excellent and can be paraphrased, for example "the defensible claim is model-dependent" and "a single-task null, not a refutation." The paper should unpack them for a reader who has not seen the lab notebook.

**Confidence.** High on punctuation (enforced in code), sentence rhythm, numbers, pronouns, caveat logic, and the American-spelling/no-Oxford-comma hybrid. Medium on attribution and fine syntax, because public pages may be AI-edited and the French pages are translations. This is a house style, not a forensic authorship analysis. The deck is marketing; the working notes are assistant-prepared. Both are useful as evidence, neither is a template.

## 2. Style guide

### 2.1 Sentence length and paragraph shape

- On the long public pages, mean sentence length is 12.6 to 15.4 words; median 10 to 13. Between 78 and 94% of sentences are 20 words or shorter, and 1 to 6% run over 30. Paragraph medians are 25 to 73 words; most are 30 to 70.
- Aim for 2 to 5 sentences per paragraph. One move per paragraph: result, evidence, caveat; or claim, comparison, limit. A paragraph that does two jobs is two paragraphs.
- Start with the result, the object, or the question, not "We". The subject can be the number, the model, the table, the comparison, or the reader's question.
- Use a period where an em dash would go. Use a colon to introduce a list or a definition. Keep semicolons rare; a semicolon is fine when two clauses are tightly joined, but a period is usually better.
- The paper can be slightly fuller than the website, especially in method and related work. Do not reproduce the lab notes' compressed fragments. The goal is clarity, not minimalism.
- Hayven's rhythm often pairs two short sentences, then one longer sentence when it has to list conditions or data. "The number I care about most is HMMT November 2026. That contest postdates our training data. We scanned all 2,793 of our training and evaluation files, 10.9 million lines, and found no overlap." The long sentence carries information, not ornament.

### 2.2 Tone and stance

- Plain, specific, non-hyped, evidence-first. Confident about what was measured; explicit about what was not. Candid without performative humility.
- No exclamation marks. No "excited", "proud", "thrilled", or "passionate" in the paper. A release note can say "I'm proud of that number." A paper should not.
- No "we believe" for empirical claims. Use "we find", "we observe", "we cannot tell", "the evidence supports", "the result is consistent with".
- Warmth comes from the concrete case, not from adjectives: a captain checking a haul record, a crew checking a timber cruise, a reader choosing a file. For SADL, the concrete stake is whether a reported training gain survives a different layout. Keep the motivation at that scale.
- Direct is not rude. "The table shows where we trail, too." is direct and generous. "This is a narrow experiment. A dictionary lookup can do this job, too." is candid without contempt.
- Avoid irony, sarcasm and rhetorical questions except one at the opening. The field notes use questions as hooks. A paper should use at most one.
- The values in the model constitution are the values in the prose: truth before comfort, no fawning, say what you do not know, show the source. The paper's candor should be structural, not announced. The deck's "candor is the brand" is the opposite move.

### 2.3 Person and pronouns

- Default: "we" for the experiments, measurements and Krummholz AI's work; "I" for personal verification, judgment, decisions and responsibility.
- Evidence: the Atlantic 1.0 notes have 17 "we" and 5 "I"; the v0.9 notes have 11 "we" and 7 "I"; the investor page has 23 "we" and 0 "I"; the model card has 5 "we" and 0 "I"; the signed essay has 5 "I" and 0 "we". The "I" sentences are the ones that make the work credible: "The number I care about most...", "I graded 64 blind cases myself.", "I had used Claude...". The essay is all "I" because it is opinion.
- Do not use "we" to mean Sun et al. Use "Sun et al." or "the original paper."
- Do not use "I" for a result that was produced by a tool or a collaborator unless you say what you did. The AI disclosure is the place to be precise.
- English third-person bio: "they/them", as on the staff page. French third-person bio: "iel". Do not use "he" or "she" in the paper or the bio.
- If you use "we" as a sole author, an optional one-sentence note: "Krummholz AI is a one-person company; 'we' refers to the author and the company's compute." This is honest and prevents a reader from assuming a team. It is optional; the byline is a single name.
- Avoid "one" as a pronoun ("one might argue") and avoid "the present author". Use "I" or "we".

### 2.4 Numbers, comparisons and tests

- Counts and denominators: 192/210, 481 of 500, 750 of 832, 30/32. A percentage alone hides the denominator and the clustering.
- Effect sizes: percentage points, with sign; define "percentage points (pp)" once. Do not say "percent" for a difference in percentage points.
- Exact p-values, with the test and what is paired: "paired exact McNemar p = 1.21e-9" (the draft's notation) or "p = 1.21 × 10⁻⁹" (the house tables). Pick one and use it in the abstract, text and tables; do not mix. Do not write "significant" without the test; do not call a non-significant result a "trend".
- Report the budget: episodes per task, evaluation seeds, training seeds, epochs, steps, hardware, code commit, data hashes. These are part of the result, not boilerplate.
- Report the baseline and the published range. The comparison is the result. "INTACT's baseline is already 92.50%, against a published epoch-1 baseline of 28.2 to 54.4%." That sentence does more than "SADL did not improve INTACT."
- Report per-task and per-seed results, not only the macro. A macro can hide a task that got worse. "Every task improving" is a claim that needs the per-task table.
- Report where the comparison is not clean. "Read this as a guide, not a head-to-head." "Settings differ between sources." "The other public sets predate the base model and are not held out." Keep that habit.
- Use exact figures when the source is exact; use "about" when it is not. Label the invoice versus the rounded figure. "RunPod billed us $1,312.34" is better than "$1,312" when the exact figure exists.
- Precision: two decimals for rates in tables (54.17%, 72.22%, +18.06 pp); one decimal for benchmark scores (82.5%, 96.2%). Do not add precision the sample cannot support. For p-values, three significant figures or the exact value where it is meaningful.
- Multiple comparisons: label exploratory and post hoc; do not promote a post-hoc cell to confirmatory. "The official anchor is the only confirmatory configuration." The paper's primary is the pre-specified four-task test.
- Clustering: episodes are nested in training seeds. Say so. The pre-specified exact McNemar test is over the 360 episodes, but the three training seeds are the independent units; do not treat the 360 episodes as a population sample. If you report Wilson intervals, label them as descriptive, and report seed bootstrap and sign-flip checks as sensitivity analyses.
- "Large" needs a comparison: to sampling noise, to the published range, or to a pre-specified threshold. "Far larger than the sampling noise" is a claim you can support with the p-value and the seed spread.

### 2.5 Caveats and limitations

- Define the metric and say what it is not. This is the signature move. Examples: "a target, not a result"; "a gate result on 832 held-out questions is not a measured error rate in everyday use"; "a single-task null, not a refutation"; "a baseline-strength result, not evidence that SADL harms INTACT"; "a partial replication, not a verdict on SADL".
- Front-load the main threat. In the abstract and the first paragraph of the limitations, name the INTACT baseline mismatch and the one-GPU layout. Do not bury them under "several limitations remain."
- Say what was not measured: not tested, not held out, not benchmarked, not run end to end, not preserved, not externally registered, not audited. The model card's "Known limitations" list is the model: bold lead-in, number, what it does and does not show.
- Label confirmatory versus exploratory: "pre-specified primary", "post hoc", "exploratory", "add-on", "pilot". Do not let a post-hoc result become the headline. Do not call a pre-specified test "exploratory" after it fails.
- State what would change the conclusion. Name the experiment. "The clean next test is the INTACT four-task cell on the published four-GPU layout." Not "future work should explore."
- Keep the caveat next to the number it qualifies. Do not save all the caveats for a final paragraph after a confident abstract.
- Do not write "despite these limitations, our results clearly show...". The limitations do not disappear because the result is interesting. State the limit; then state what the evidence supports.
- Do not over-hedge. One precise limit is better than three "may" sentences. The prose is not uncertain; it is specific about the uncertainty.
- Do not claim a cause you did not isolate. "The leading candidate is the one-GPU layout; we did not separate it from other differences." Good. "The layout caused the high baseline" is not supported.
- Say what was preserved and what was not. "Raw weights for the historical-checkpoint and single-task arms were not copied off the ephemeral pods; configs, logs, sidecars and hashes are." That is more useful than "data are available on request."

### 2.6 Negative results

- Order: number, test, what it does and does not show, next test. Example: "Two replies improved and one regressed... gave p = 1.00. A gain of one answer on this set is worth documenting. It is too small to establish that v8.2 is more accurate in general."
- Use "did not replicate", "no measurable gain", "null", "negative", "not statistically distinguishable", "underpowered", "cannot rule out", "not a refutation". Avoid "failed" as a verdict, "SADL failed", "SADL is dead", "the replication failed". The project's own write-up rule: "Do not say 'SADL replicated' or 'SADL failed' without the model/layout qualifier."
- A null is not evidence of absence. A high p-value is not evidence of no effect, and it is not evidence of harm. The Stage 3c note says the high p-value "does not support a claim that SADL harms" TI-JEPA; use the same care.
- Name the likely cause as a hypothesis: ceiling, baseline strength, layout, short continuation, small n, multiple comparisons. Do not assert it. Say what would separate it.
- Do not average the tests into one verdict. The project has one strong positive cell, one baseline-strength null, one single-task null, one negative continuation, one exploratory TI-JEPA run, and a separate toy sweep. A table mapping claim to test to result is more honest than a single sentence.
- Report the decision rule and whether it was followed. The Stage 4 protocol fixed the cells, the primary outcome and the rule "do not extend only the arms that look favorable." State that no cells were added after the results. If the evaluation budget was not extended, say so.
- A negative result can be worth documenting. "A gain of one answer on this set is worth documenting. It is too small to establish..." is the right balance: do not dismiss the data, do not overread it.
- Do not call a saturated baseline a success of the method or a failure of the method. It is a baseline-strength result. The published low-baseline claim is untested in that cell, not refuted.

### 2.7 Verbs and vocabulary

- Use: test, run, train, evaluate, measure, compare, report, find, observe, score, lift, replicate, reproduce, hold, fail to, did not, cannot tell, cannot distinguish, keep, preserve, copy, check, grade, read, count, verify, audit, disclose, exclude, choose, fix, pin, write, send, publish.
- Prefer: "we ran" to "we conducted"; "we tested" to "we evaluated" when it was a test; "we measured" to "we assessed"; "we did not observe" to "we failed to observe"; "the model scored" to "the model achieved"; "the baseline is" to "the baseline sits at".
- Avoid: leverage, utilize, demonstrate, showcase, highlight, underscore, reveal, unveil, unlock, empower, revolutionize, transform, advance, pioneer, innovate, propose, introduce, validate, confirm, prove, optimize (unless literal), explore (unless exploratory), investigate (unless a formal study), delve, navigate, shed light, pave the way, drive, enable (unless concrete), facilitate.
- Do not call LeWM or INTACT "our models". They are the original models used in the replication. Say "the LeWM cells", "the INTACT cells", "the baseline arm", "the SADL arm". "Our" belongs to the replication, the run, the protocol, the results.
- Do not write "our method": there is no new method. "This replication", "this run", "the four-task experiment". If you propose a follow-up design, label it as a proposal, not a method.
- Repeat key terms. Do not cycle synonyms for SADL (the method, the approach, the technique, the regularizer). Consistency reads as confidence; elegant variation reads as AI.
- Cut adverbs: very, really, quite, clearly, obviously, simply, significantly (unless statistical), substantially (unless quantified), arguably, potentially (as a generic hedge). Keep "too", "still", "only", "already", "not yet": they do precise work.
- Use "but" and "so" at sentence starts occasionally, as Hayven does. Do not use "however" at every turn. Avoid "furthermore", "moreover" and "in addition" as paragraph glue.
- Avoid "interestingly", "notably", "importantly", "crucially". If it is important, the sentence will show it.

### 2.8 Punctuation, hyphens, spelling and capitalization

- No em dashes. This is a house rule enforced in code. Use a comma, a colon, parentheses, or a new sentence. For ranges, the house website uses the en dash (U+2013, for example 62.8–75.3%); the draft uses hyphens (23.8-47.7%). Either is acceptable in the paper if it is consistent; do not mix. Use a hyphen for compounds, not as a dash.
- Hyphenate compound modifiers before a noun: held-out set, single-task run, four-task training, open-weight model, one-GPU layout, from-scratch run, 31,688-parameter model, paired exact McNemar test, data-center operators, model-file requests. Do not hyphenate after the noun: "the set is held out"; "we trained on four tasks"; "the model has 31,688 parameters."
- Use a proper minus sign in math and tables, not a hyphen. In Markdown, use "−" or LaTeX math; in LaTeX, the math minus is automatic. Do not use an en dash as a minus.
- No Oxford comma. The public prose uses "A, B and C" far more often than "A, B, and C" (276 to 15 in the English pages, and some of the 15 are legal text). If the venue's copyeditor requires the Oxford comma, follow the venue; otherwise keep the house style.
- American spelling. The public prose uses behavior, color, center, license, labeled, modeling, judgment, recognized, toward, program, catalog. The exceptions are "metres" in two pages (Bristlecone units and the v0.9 note) and "licence" in the dataset license filter and proper names ("Open Government Licence - Canada"). Do not generalize those exceptions. For the paper: meters (or m), license except proper names, center, judgment, modeling, labeled, toward.
- Capitalization: sentence case for headings and table headers; title case for the paper title. "SADL", "SIGReg", "LeWM", "INTACT", "TI-JEPA", "PushT", "Cube", "Reacher", "TwoRoom", "HMMT", "MATH-500", "ARC-Challenge", "GSM8K", "MGSM", "IFEval", "MMLU-Pro". "baseline" lowercase; "Stage 4" only as a defined label; "Table 2", "Figure 1", "Section 4.1". Model names exact: "Atlantic 27B 1.0" (not "v1.0"), "Atlantic Lite 4B 1.0", "v0.9" for earlier versions. "Krummholz AI" in prose and affiliation; "Krummholz AI LLC" in legal or competing-interests text. "Belfast, Maine, USA" in the affiliation.
- Dates: "December 17, 2026" in prose; ISO dates in artifact names and logs. "U.S." as an adjective ("U.S. electricity"); "US" in tables and units. "arXiv:2611.21596". "p" and "n" italic in math; "n = 3" in prose, "n=3" only in tables if space is tight. "Q4_K_M" with underscores; "llama.cpp" with a period; "llama-server" with a hyphen.
- Percent: use "%" with numerals in results (82.5%); "percent" only when no numeral or at sentence start, and not for differences. "Percentage points" spelled out in prose; "pp" in tables. "pp" with a space after the number: "+18.06 pp".
- No exclamation marks. Semicolons sparingly. Parentheses for asides. A colon for a definition or a list. Avoid "and/or"; write "or" or spell out both. Avoid "etc."; finish the list. Avoid "i.e." and "e.g." in running prose if a plain "that is" or "for example" reads better; in tables, "e.g." is fine.
- Use straight quotes in Markdown; LaTeX will handle the paper's typography. Do not use scare quotes around technical terms unless you are marking a term as yours or dubious.

### 2.9 Citations and references

- Use the venue's style. If free, author-year is a good fit for a replication paper: names matter, and the prose naturally says "Sun et al. (2026)". If the venue uses numbered citations, name the authors at first mention and then cite the number.
- Cite the paper, the official code commit, the datasets and their licenses. Do not cite the project page or the website as a substitute for the paper. If you cite a Krummholz model card, label it as a technical report or model card, not a peer-reviewed result.
- Give exact artifacts in the text: "official SADL code at commit dc19e...", "datasets matching the Hugging Face LFS SHA-256", "checkpoint revision ...". The website does this; the paper should too.
- Credit the method and deny endorsement. "The method is Sun et al.'s. The replication, its deviations and its errors are ours." "The SADL authors did not participate in or endorse this replication." This is the paper equivalent of "They did not evaluate or endorse Atlantic."
- A data and code table is in character: Source | License | Use, as in the training notes. Add a preservation column for the paper: preserved, not preserved, location. Do not say "available" if the repository is still private.
- Reference list: authors, title, venue or arXiv ID, year, URL or DOI, access date for web pages. Use the exact title of the SADL paper: "SADL: On the Demand-Supply Geometry of Representation Collapse." Do not paraphrase a title in a reference.
- The toy sweep is a separate project. If you cite it, cite it as a companion, not as evidence for the four-task claim. If no toy paper exists, do not imply one does.
- Avoid "personal communication" unless the claim depends on it; if you use it, name the person and date. Avoid citing blog posts for empirical claims when the paper or dataset exists.

## 3. Twelve examples

Quotations are verbatim after normalizing whitespace and converting curly apostrophes and quotation marks to straight ASCII. Source keys are defined in the source map at the end.

1. **Concrete question, plain stakes, I and we in four sentences.**  
   > Ask a model something it cannot know from memory. What should it do? I want it to look the answer up, show where it found it and say "I don't know" when the record isn't there. That is what we trained for. Today we are releasing the result.  
   [Atlantic 1.0 notes][A1]. This is the release-note opening, not a paper opening, but the move is transferable: start with the question a user would ask, then say what the work did.

2. **Result first, then the evidence that makes it credible.**  
   > "The number I care about most is HMMT November 2026. That contest postdates our training data. We scanned all 2,793 of our training and evaluation files, 10.9 million lines, and found no overlap. The model never saw it. It scored 82.5%."  
   [Atlantic 1.0 notes][A1]. Note the "I care about" judgment, the exact count, the held-out check, and the result at the end. This is the paper's basic paragraph shape.

3. **A small result reported with its counting rule and a p-value.**  
   > "Two replies improved and one regressed. The other 61 kept the same pass or fail outcome. One ambiguous reply per model counted as incorrect. The exact two-sided comparison, keeping each document's questions together, gave p = 1.00. A gain of one answer on this set is worth documenting. It is too small to establish that v8.2 is more accurate in general."  
   [Atlantic v8.2 field note][A82]. This is the best single model for a negative or small result. Number, counting rule, test, what it shows, what it does not show.

4. **The mistake stays in the report.**  
   > "The mistake that first caught my attention is still there. Reed Cove's record said the inspection was on 8 May and the archive tag read 9 June. Both native models told us the archive date was 9 June."  
   [Atlantic v8.2 field note][A82]. Hayven does not bury the failure in an appendix. The concrete case makes the limitation legible.

5. **Exact counts and case-level transparency.**  
   > "Out of 512 held-out pairs, Sebago copied the supplied value 511 times and abstained all 512 times when the field was absent. Its single copying error changed one symbol. We kept the case-level results so you can inspect the miss as well as the successes."  
   [Sebago field note][SEB]. Counts, denominator, the one error, and the artifact. This is how a paper should report a small experiment.

6. **A narrow result named as narrow.**  
   > "This is a narrow experiment. A dictionary lookup can do this job, too. We learned something about a small model and a training objective. We would need fresh tests to say how well it reads unfamiliar forms or ordinary prose."  
   [Sebago field note][SEB]. The limitation is not a disclaimer at the end; it is part of the claim. The paper should do this for the one-GPU layout and the 30-episode budget.

7. **A failed gate stated in one line.**  
   > "Not every Lite gate passed. Its decision.json reads FAIL because HarmBench harmful replies rose."  
   [Training notes][TRN]. The artifact name is in the sentence. No spin, no "mixed results".

8. **Pre-specification and ownership in two sentences.**  
   > "The rule in safety-decision.json, fixed before the run, recommended keeping the earlier gated build. Hayven Jackson chose the release over that recommendation."  
   [Training notes][TRN]. The rule was fixed before the run; the human decision is named. The paper can do the same with the Stage 4 protocol and the decision not to extend the evaluation budget.

9. **Target versus result.**  
   > "One confidently wrong reply in 48 is 2.1% on this diagnostic. Our target is below 1%, and a larger independent test is necessary to measure that reliably."  
   [Atlantic v0.9 notes][A09]. The number, the target, and the test needed to resolve the gap. This is the model for "a target, not a result".

10. **AI use disclosed plainly, with the limit of the audit.**  
    > "I had used Claude to help develop the previous training plan."  
    > "It gives me no way to establish intent or to attribute the recovery to any one contributor."  
    [Atlantic v0.9 notes][A09]. Two sentences from different paragraphs. The first names the tool and the task. The second says what the evidence cannot establish. Both are relevant to the SADL paper's AI disclosure.

11. **The personal voice at full strength, with a concrete reason.**  
    > "I build datasets and train AI models in Belfast, Maine. To train a model, test an answer or serve a customer, I need computing power I can afford."  
    [Data-center essay][OPED]. This is the op-ed voice. It is honest and specific, but a paper should use it sparingly. One "I" sentence about why the layout was one A40 would be enough; do not write the whole paper this way.

12. **The "what it is not" caveat.**  
    > "These counts do not measure sales."  
    > "The revenue mix is an estimate."  
    [Investor page][INV]. This is the signature caveat move in its purest form. The paper equivalent: "A gate result on 832 held-out questions is not a measured error rate in everyday use." "A single-task null is not a refutation of the four-task claim." "The 30-episode budget is not the published 300-episode budget."

## 4. What is distinctive and what would be over-imitation

### 4.1 Distinctive, carry into the paper

- **Result first, scope in the same breath.** The caveat is next to the number, not in a final paragraph. "Two replies improved and one regressed... It is too small to establish..." is the pattern.
- **The "what it is not" move.** Define the metric by what it cannot establish. This appears across release notes, model cards, the investor page and the valuation memo. It is the most transferable habit.
- **Exact counts, denominators, tests and budgets.** Not just percentages. The paper should report counts and denominators (333/360, 336/360, 195/360, 260/360), three seeds, 30 episodes per task, one A40, 22,782 steps.
- **"I" for verification, "we" for the work.** The "I" sentences are rare and load-bearing. "I graded 64 blind cases myself." "I had used Claude..." They are what make a one-person replication credible.
- **Mistakes and negative results treated as findings.** "The mistake that first caught my attention is still there." "A gain of one answer on this set is worth documenting." The paper should keep the INTACT null and the single-task null in the main text, not hide them in an appendix.
- **The concrete case.** A captain, a haul, a field sheet, a planting ledger. For SADL, the concrete case is the experiment itself: the published cells, the replicated cell, the baseline mismatch. Do not invent a user story for a replication; the numbers are the story.
- **House punctuation and spelling.** No em dashes; no Oxford comma; American spelling with two Canadian holdovers; short paragraphs; sentence-case headings.
- **Pre-specification and decision rules.** "Fixed before the run." "Do not extend only the arms that look favorable." "Do not call SADL dead." These are not just ethics; they are Hayven's voice. The paper should include them.

### 4.2 Over-imitation, leave on the website or in the lab notebook

- **Brand lines and metaphors.** "Intelligence, grounded." "Krummholz is the wind-shaped growth of trees at the edge of their environment." "Open weights. Your model. Your control." "One stack. People stay in control." "The rules that matter, enforced in code." "Free to own. Paid to run and adapt." These are deck and website copy. A paper is about SADL, not the company's name or slogan.
- **Op-ed imperatives.** "Build more nuclear plants, too." "Expose covert foreign influence." "Follow the money and make the findings public." These belong to the advocacy essay. A replication paper recommends no policy.
- **Constant "I".** "I want", "I care about", "I'm proud", "I graded" in every other paragraph. Two or three "I" moments are distinctive; a paper full of them becomes a personal essay. The authority should come from the evidence.
- **Questions in every heading.** "Does your model notice the change?" "What did Atlantic actually read?" are strong field-note titles. A paper can use one question at the opening; a paper with a question in every section reads like a newsletter.
- **Deck fragments and triads.** "See the terrain. Plan the day." "One stack. People stay in control." "Open weights. Your model. Your control." The short period-separated fragment is a pitch rhythm. Do not use it in the abstract or the conclusion.
- **"Candor is the brand."** The deck speaker notes say "This slide is a feature, not a weakness: candor is the brand." In a paper, candor is a property of the reporting, not a claim about the author. Do not announce it.
- **Investor and traction numbers.** Downloads, model-file requests, revenue mix, valuation, the pre-seed round, "one founder, $1,312 of compute, two open-weight models out." These are investor-page material. A compute note in the paper is fine; a pitch is not.
- **"SADL replicated" or "SADL failed".** The project's own write-up rule forbids both without the model/layout qualifier. The declarative voice can tempt you into a verdict. Resist it.
- **Lab-notebook shorthand.** "2b", "3a", "4T", "n=1", "pp" everywhere, arrows, bold "Bottom line" fragments, "primary negative". The paper is not a lab notebook. Define the stages or replace them with descriptive names; use "pp" after defining it; write full sentences.
- **Em dashes from the working notes.** The SADL README, protocols and results use them heavily. They are not the public house style. Do not copy a sentence from them without rewriting the punctuation.
- **The underdog and frugality story.** "We are a small company in Belfast, Maine, and we spend carefully." That belongs in a release note. In the paper, the one-GPU layout is a limitation with consequences, not a heroic constraint.
- **Self-flagellation.** Candor is not the same as apologizing. State the limit, the likely cause and the next test. Do not fill the paper with "we cannot" sentences that make the reader doubt what was done. The balance is specific: confident about the measurement, explicit about the scope.

### 4.3 The balance

The website is shorter and more assertive than a paper should be. The lab notes are more compressed and more em-dash-heavy than Hayven's public prose. The paper should sit between them: full sentences, clear paragraphs, exact numbers, the same candor. If a paragraph could appear on the investor page, rewrite it. If it could appear only in the lab notebook, expand it.

## 5. Recommendations for the arXiv paper

### 5.1 Title and framing

- The draft's title, "When Does SADL Help? A Four-Task Replication on LeWM and INTACT", is a question. That fits Hayven's field-note habit ("Does your model notice the change?", "What did Atlantic actually read?") and it works because the paper answers it with a specific result. Keep it. A grand theoretical title or a slogan would be worse. Do not use the internal project name "Xmas 2026".
- If you want a declarative alternative, "A Released-Code Replication of SADL: LeWM Gains, INTACT Does Not" is accurate. The current question title is more distinctive and still specific. Do not switch unless the venue dislikes questions in titles.
- Frame: this is a replication, not a new method and not a product announcement. Say it once, early. The draft does: "We test that headline from scratch with the released code and data." Keep that.
- Keep Krummholz AI in the affiliation, not in the argument. The paper is about SADL. The company is the author's affiliation.

### 5.2 "I" or "we"

**Recommendation: "we" for the work, "I" for the judgment.** Use "we" as the default in the abstract, method, results and conclusion. Use "I" for a handful of sentences: the protocol you fixed before the run; what you personally verified; the decision to report the INTACT null as a baseline-strength result; the AI-use disclosure; what you cannot establish.

If you must choose one pronoun throughout, choose "we". It is the arXiv convention and the closer match to the release notes. Do not write the whole paper in "I"; that is the op-ed voice. Do not write the whole paper in "we"; you will lose the accountability that makes a one-person replication credible. The hybrid is the better voice match.

The draft now has an Author note: "Krummholz AI is a one-person company. 'We' in this paper refers to the author and the company's compute; 'I' marks the author's judgment and responsibility." That is exactly the right convention and exactly the candor I would use. Keep it. But the body uses "we" throughout, and the only first-person "I" is in the AI-use disclosure. If the note says "I marks the author's judgment and responsibility", add two or three "I" sentences at the joints (the protocol you fixed, what you personally verified, what you cannot attribute), or revise the note to say "I" appears in the AI disclosure. Do not let the note promise a pattern the body does not use. Moving the note to the title page or an early footnote would also help, because the reader meets "we" on page 1.

Rules:

- Never use "I" for a result you did not personally verify. The AI disclosure is the place to say what was verified by whom.
- Never use "we" to mean Sun et al. Use "Sun et al." or "the original paper."
- Do not switch pronoun for the same referent within a paragraph. "We ran the experiment. I chose the budget." is fine because the actions differ. "We ran the experiment. I ran the experiment." is not.
- Model "I" sentence: "I wrote the Stage 4 protocol on December 16, before any Stage 4 resource was created." Use it only if true. Model disclosure: "I used [tool] for [tasks]. I wrote the protocols and verified the numbers against the saved artifacts; the tool did not choose the claims."
- If you use "we", an optional note: "Krummholz AI is a one-person company; 'we' refers to the author and the company's compute." It is honest, and it prevents a reader from assuming a team. The byline is a single name either way.

### 5.3 Abstract

- Length: 200 to 250 words for this paper. The draft's abstract is 369 words. The voice is right; it is long. The opening theory sentence and the full protocol list can be shortened. Move the full protocol comparison to the introduction. Keep the protocol mismatch, the two results, the INTACT baseline anomaly and the seed-level caveat.
- Start with the claim or the question, not "In this paper, we present...". The draft starts with "SADL (Sun et al., 2026a) argues...", then "We test that headline..." That is the right order. No "novel", no "comprehensive", no "important implications".
- Use exact numbers: baseline, SADL, difference, test, p; the INTACT baseline and the protocol mismatch. Do not say "significant" without the test. Do not say "SADL replicates" or "SADL fails".
- Model abstract (a 205-word version of the current draft; replace numbers if the final analysis changes):

> SADL reports that a canonical-capacity bridge improves joint four-task initial training for LeWM and INTACT. We test that headline from scratch with the released code and data: twelve cells, three training seeds and 30 episodes per task. The released code differs from the paper's reported configuration: 256 vs 1,024 clips per batch, 22,782 vs 5,695 optimizer updates, SIGReg 0.015 vs 0.03, shared vs task-specific predictor and actor modules, global vs task-local capacity statistics, and a two-layer vs six-block predictor. We test the released configuration and do not claim an exact reproduction. LeWM replicates under the release defaults: macro success rises from 54.17% to 72.22% (+18.06 percentage points; exact McNemar p = 1.21e-9 over 360 paired episodes). INTACT's baseline is already 92.50%; SADL reaches 93.33% (+0.83 pp; p = 0.728), close to the published final 94.8%. Episodes are clustered in three training seeds; a seed-level sign-flip test on LeWM gives p = 0.25, the smallest two-sided value attainable with three seeds. The LeWM direction is consistent across seeds and tasks, but seed-level significance is not established. This is a released-code replication: a strong LeWM gain, a baseline-strength INTACT null, and no exact reproduction of the paper's configuration.

- The draft uses "1.21e-9" and "p = 0.25"; that is consistent. If you switch to "1.21 × 10⁻⁹", switch everywhere. The model uses "1.21e-9" to match the draft.
- The draft says "We also report an important qualification". Cut "important"; the qualification matters because of what it says, not because you call it important. "One qualification matters:" or just "Episodes are clustered..."
- The draft's "The four-task initial-training claim therefore holds for LeWM..." is stronger than the seed-level sentence immediately before it. "Holds" and "seed-level significance is not established" pull in different directions. Use "is supported directionally for LeWM under the released-code configuration, with the seed-level limitation above" or "replicates at the episode level, not at the seed level." This is the paper's central claim; it should not overstate.
- The draft's closing "argue that the field should report..." is a field-wide recommendation. It is fine in the discussion; in the abstract, consider ending with the specific claim and the artifacts. Keeping it is acceptable if the venue likes a broader closing.

### 5.4 Contributions

- The draft's "This paper makes six contributions" and its list are already in voice. Keep them. The list is specific, it includes the negative and methodological contributions, and it does not claim a new method. The six items are the right content: the completed joint four-task run, the model split, the training diagnostics, the earlier stages, the protocol mismatch, and the statistical limits.
- One wording check: contribution 1 says "All data, code, evals and weight hashes are archived." That is accurate for the hashes and artifacts, not for the weight files; the declarations say the weights are on a volume. Consider "All data, code, evals and weight hashes are preserved; the weight files are on a network volume and available from the author." The declarations already carry this; keep them close.
- Contribution 4 mentions the toy sweep; good, and it keeps it separate. Do not move toy numbers into the contribution.
- The word "evidence" is doing the work in the list. That is the right register for a replication.
- Do not write "we propose a novel framework for replication". This is a paper about SADL, not a new methodology. Do not claim "novel", "first", "unprecedented" or "independent audit".
- If a shorter version is needed, "This is a replication, not a new method" is a good opener, but the six-item list is more informative. Do not cut the statistical-limits item.

### 5.5 Limitations

- The draft's limitations list is strong and already in voice: 13 numbered items with bold lead-ins, exact numbers, and a closing paragraph that names the largest limitation. Keep the list. Two structural changes would make it more like Hayven's prose:
  - Move the closing hierarchy to the top. The draft ends with "The largest limitation is the paper-to-release protocol mismatch... The second largest is the seed count. The third is the episode budget." That is the right summary; put it before the list, or as the first paragraph, so the reader sees the hierarchy before the 13 items.
  - Reorder the list so the paper-to-release protocol mismatch and the one-GPU layout come first, then seeds, then episodes. The current list starts with seeds and episodes; those are real, but the protocol mismatch is the largest threat and the reason the INTACT baseline is not a clean test. The protocol mismatch and the one-GPU deviation are one confound; keep them adjacent.
- The draft's item 3 is the exact voice to keep: "The release performs about four times as many optimizer updates at the same data exposure. This is the leading candidate for the strong INTACT baseline. We test the released configuration, not the paper's reported configuration." It does not assert a cause it did not isolate. Good.
- The draft's item 12 (private artifacts) is candid and necessary; keep it. The declarations say the repo is private and a public release is planned; good.
- The draft's item 10 (no causal mediation) is a good limit: "The capacity diagnostics are a final snapshot and are not manipulated. The headroom story is an interpretation, not an identified causal mechanism." Keep that.
- Model for the first three items (use the draft's full list, not this as a replacement):

> **The paper and the release are different protocols.** The paper reports 1,024 clips, 5,695 updates, SIGReg 0.03, task-specific predictor and control modules, task-local capacity statistics and a six-block predictor. The release and our run use 256 clips, 22,782 updates, SIGReg 0.015, shared modules, global capacity statistics and a two-layer predictor. The release performs about four times as many optimizer updates at the same data exposure. This is the leading candidate for the strong INTACT baseline. We test the released configuration, not the paper's reported configuration. We have not isolated the update budget from the other differences.
>
> **Three training seeds.** The seed-level sign-flip test cannot reach p < 0.05; LeWM reaches the floor of 0.25. The LeWM result is directionally consistent, not seed-level significant. The episode-level test is not a substitute.
>
> **Thirty episodes per task.** The published protocol uses 300; ours uses 30. This increases the variance of every task estimate and weakens the Reacher test. The raw counts and Wilson intervals are reported; the macro effect is large, but the absolute values are less precise than the published numbers.

- The rest of the draft's list (one GPU, one architecture and epoch, benchmark and regularizer, planners, OSMesa, no TI-JEPA or toy evidence, no causal mediation, no multiple-comparison correction, private artifacts, scope) is already in voice. Keep the bold lead-ins and the closing summary.
- Adjust pronouns if the paper uses "I" at the joints. The draft uses "we"; keep "we" in the limitations.
- Do not soften "we did not isolate it" or "the paper's reported configuration remains untested". Those are the right limits.
- Do not call the one-GPU layout a "budget" contribution. It is a deviation.
- The draft's closing "These are all fixable... not a new method" is in voice. Keep it.

### 5.6 Conclusion

- The draft's conclusion is already close to the target. It does the right things: concrete result, model split, protocol mismatch, specific next tests, no grand claim. Keep its structure and most of its sentences.
- The one addition I would make is the seed-level caveat. The conclusion says "three of four tasks improved and three individually separated from noise at the episode level, with every seed positive" but does not say that the seed-level sign-flip test hits the floor at p = 0.25. The abstract and limitations say it. Add: "The seed-level test is limited by three seeds; LeWM reaches the floor of 0.25, so the result is directionally consistent, not seed-level significant." A reader who reads only the conclusion should not come away with a stronger claim than the abstract.
- "The four-task initial-training claim therefore holds for LeWM under the released-code configuration" is stronger than "seed-level significance is not established." Use "is supported directionally for LeWM under the released-code configuration, with the seed-level limitation above" or "replicates at the episode level, not at the seed level." The paper's central claim should not overstate. The draft already has the right instinct in the abstract; carry it into the conclusion.
- The ending "the field should cite the SADL headline with its model, configuration and setting attached" is specific and in voice. Keep it. It is a recommendation about citation practice, not a generic call to action.
- A shorter version that carries the caveat:

> We ran the joint four-task, one-epoch SADL experiment from scratch with the released code, data, losses and planners. LeWM shows the predicted pattern under the released-code configuration: 54.17% to 72.22%, +18.06 percentage points, with every seed positive. The seed-level test is limited by three seeds and reaches p = 0.25; the episode-level result is not a substitute for seed-level significance. INTACT's baseline is already 92.50%, and SADL reaches 93.33%; the published low baseline did not reproduce, so the INTACT arm does not test the paper's reported configuration. The released code and the paper differ on batch size, optimizer updates, SIGReg weight, module sharing and predictor depth; the fourfold update budget is the leading candidate for the strong INTACT baseline. The clean next tests are a paper-configuration INTACT four-task run, a step-budget ablation, and a five- or six-seed LeWM run with a pre-registered seed-level test. The protocol, equations, statistics and artifacts are in the replication repository.

### 5.7 The toy sweep as a separate project

- Follow [TOY_SEPARATE_PROJECT.md][TOY]: separate research project, separate paper, not evidence for the SADL replication. The file's boundary is explicit: "It is not a test of the official four-task initial-training claim and never was." "Mixing it into the SADL paper would overstate both the toy and the replication."
- The draft handles the boundary partly. It mentions the toy in contribution 4, Section 4.3 ("What was not tested"), and limitations item 9, and it keeps toy rows out of Table 6 and the abstract. Good. But Section 5.6 reports the toy numbers (2.33%, 11.48%, 12.27%) in the main text, even with the sentence "The toy is not evidence for or against the four-task claim." That is the one place where the boundary is tested. To honor the stated boundary, either remove those numbers from 5.6 or move them to a clearly labeled companion appendix or note titled "Companion project (not part of this replication)". Do not leave them in the same subsection as the SADL single-task and continuation tests. A scope boundary can appear in several places; toy evidence cannot. Do not put toy numbers in the abstract, main results or conclusion. Do not use the toy to support or refute SADL.
- Say why: different model, different data, different question. Weakening SIGReg lowers the baseline, so the relative SADL gain is largely a denominator effect. The project file says it: "The toy's relative gain is largely a denominator effect: weakening SIGReg makes the baseline worse, so SADL's rescue looks larger."
- Model sentence: "A separate small-scale sweep varies the SIGReg and SADL weights on a 31,688-parameter model. It asks a different question and is not evidence for the four-task claim; its relative gains are largely a denominator effect. We do not report it here."
- If the toy paper is not written yet, do not say "reported separately in a paper". Say "not reported here" and point to the artifacts if they are public. The project record says no toy paper has been written.
- Do not call it "our toy sweep" in the abstract. "Toy" is Hayven's word, but in a paper it can sound dismissive. Define it once as "the separate small-scale weight sweep"; then you can call it "the toy sweep" if you need a short label.
- If you include a companion-work section, label it "Companion project (not part of this paper)" and keep it to a short paragraph. Do not mix its numbers with the Stage 4 table.

### 5.8 AI assistance

- The draft's "Use of AI assistance" declaration is a good start. It names the tasks (experiment orchestration, statistical computation, figure preparation, first draft) and says the author reviewed the analysis and takes responsibility. It is short and does not over-explain. Keep it.
- Two refinements. First, name the tool or tools if you are willing; the v0.9 note names Claude and Codex. "AI coding and writing assistant" is generic, and the v0.9 precedent is more specific. If you do not want to name the tool, keep the current wording; it is acceptable.
- Second, make the author contributions consistent with the disclosure. The draft's "Author contributions" says "Hayven Jackson designed the replication, ran the experiments, analyzed the results and wrote the manuscript." The AI disclosure says the assistant did experiment orchestration, statistical computation, figure preparation and a first draft. Those can be reconciled: "Hayven Jackson designed the replication, directed the experiment runs, checked the analysis and edited the manuscript." Use "directed" and "checked" if the assistant executed the runs and computed the statistics; do not claim hand execution or hand writing that the disclosure says was assisted. The v0.9 note is the model: "I graded 64 blind cases myself" plus "Working with Codex, we edited the code." The reader can see the division of labor.
- The draft's AI disclosure now uses "I" ("I used... I reviewed..."), while Funding, Competing interests, Author contributions and Acknowledgments use "The author" or "Hayven Jackson". That is a deliberate personal note, and it matches the v0.9 disclosure. It can work. If you keep it, make the Author note's promise true elsewhere (see 5.2), or say in the note that "I" is used for the AI disclosure. If you want the declaration block uniform, change the disclosure to "The author used..."; either is acceptable. Do not let the switch look accidental.
- Do not put the disclosure in the abstract. Do not list an AI as an author; arXiv and most venues require human authors. Follow the venue's policy if it specifies a form.
- Do not thank the tool; do not anthropomorphize it; do not use the disclosure as a shield ("the AI wrote it").
- The template below is an alternative to the draft's third-person declaration, not a required rewrite. Use only what is true:

> **Use of AI tools.** I used [tool] to run the Stage 4 matrix, help debug the evaluation harness, and check the tables against the saved JSON files. I wrote the protocols, chose the evaluation budget and the claims, reviewed the logs, and verified the numbers in the tables against the saved artifacts. The tool did not choose the claims or decide what to report. I am responsible for the content and for any errors.

- If the tool helped write the prose, add: "I used [tool] for drafting and editing; I rewrote the text and checked each claim against the evidence." If it did not, say "The prose is mine." Do not claim a division of labor you cannot support.
- If the AI ran experiments autonomously, say so. If you personally re-ran the primary analysis, say that. The disclosure should match the logs. Keep a record of what the tools did while the work is fresh.
- The disclosure is not a weakness. The v0.9 note makes candor about AI use part of the work. A precise disclosure increases trust; a vague one invites suspicion.

### 5.9 Competing interests, funding and data availability

- The draft's declarations are good: funding (Krummholz AI, RunPod), competing interests (founder of Krummholz AI; no financial interest in SADL, LeWM, INTACT or the SADL authors' institutions), data availability (private repo, public release planned; weights on a volume and available from the author), and draft status. Keep them. The data availability statement is candid about the private repo; do not change it to "publicly available" until the release exists. The [backup record][BACKUP] says the GitHub and Hugging Face copies are private at the time of writing; the draft's wording matches it.
- Consider adding "Krummholz AI's products are not evaluated in this paper" to competing interests. The company sells models and datasets; this separates the replication from a product claim. The SADL authors did not participate or endorse the replication; the draft's acknowledgments thank them for releasing code, data and checkpoints. A non-endorsement sentence in the declarations or acknowledgments would be in Hayven's style (cf. "They did not evaluate or endorse Atlantic"). It is optional but useful.
- The draft's "Author contributions" versus AI disclosure is the main consistency fix; see 5.8.
- The draft's compute note is in Appendix A; keep it factual. The draft says "Hardware was rented from RunPod." Good. If you add a dollar figure, use the billed amount or say "about"; do not make the low cost the headline.
- The paper is not an investor document. The draft keeps the pre-seed, revenue, downloads and valuation out. Good.
- If you add a data table, use Artifact | Preserved? | Where. The draft's Appendix A already lists hashes and artifacts; a public table would be a nice companion, but do not duplicate it in the body.

### 5.10 Avoiding AI and marketing tone

| Generic, AI or marketing | Hayven-style |
|---|---|
| "In this paper, we present a comprehensive replication study of SADL, a novel regularization method for world models." | "SADL adds a canonical-capacity bridge to the training objective. Sun et al. report that it lifts initial training on four tasks. We ran the same cells with one A40 each to see whether that lift reproduces." |
| "Our results demonstrate a significant improvement for LeWM, while INTACT did not exhibit significant gains." | "LeWM's baseline is 54.17%; SADL lifts it to 72.22% (+18.06 pp, p = 1.21e-9). INTACT's baseline is already 92.50%; SADL's +0.83 pp is not significant (p = 0.728)." |
| "These findings underscore the importance of model-specific evaluation and have important implications for future research." | "The defensible claim is narrower: LeWM's gain replicated under the released-code configuration; INTACT's baseline is already high, and the paper's reported configuration remains untested. A paper-configuration INTACT run is the clean next test." |
| "Despite these promising results, several limitations remain, including the single-GPU setup and the limited evaluation budget." | "This is a partial replication. Three training seeds, 30 episodes per task and the paper-to-release protocol mismatch are the main limits. The protocol mismatch is the larger problem." |
| "SADL unlocks efficient initial training for world models at scale." | "In this released-code run, SADL's gain replicated for LeWM and not for INTACT." |

**Draft lines to tighten (current December 17 build):**

- "The honest summary is:" -> "The defensible claim is:" or "The result is:". The word "honest" announces candor; the sentence should show it.
- "We also report an important qualification:" -> "One qualification matters:" or just state it. Cut "important".
- "It is worth being precise about what 'replicated' means here." -> "The word 'replicated' needs a qualifier." or start with the numbers. This is an AI filler phrase.
- "This is not a reason to ignore the result." -> delete; the next sentence ("The effect is large, every seed is positive...") already says why. The defensive setup is not Hayven's voice.
- "The practical consequence is that..." -> "So the INTACT arm..." or "The INTACT arm therefore...". A direct connective is better.
- "The field should..." in the abstract: keep the specific citation recommendation in the conclusion; in the abstract, consider ending with the claim and the artifacts. The field-wide recommendation is optional.

Rules:

- Start with the question or the result, not "In this paper, we..." or "Large world models have...".
- Use exact numbers. Avoid "significant" without a test; avoid "comprehensive", "novel", "robust", "seamless", "state-of-the-art", "cutting-edge".
- No "not only X but Y", "it's not just X; it's Y", "more than just", "at the intersection of", "in an era of".
- No "Overall", "Taken together", "In conclusion", "These findings have important implications", "This work paves the way".
- No "we believe", "we hope", "we are excited", "we are proud".
- No triads of adjectives or balanced clauses that exist only for rhythm.
- Repeat key terms; do not cycle synonyms.
- Make the thing that acted the subject: "SADL lifts it to 72.22%", not "An improvement was observed". Passive only when the actor is irrelevant.
- Read it aloud. If it sounds like a pitch or a LinkedIn post, rewrite.
- If a paragraph could appear on the investor page, cut the adjective and add a number or a limit. If it could appear only in the lab notebook, expand the shorthand and define the stage.
- Give an AI editor the house rules: no em dashes, no Oxford comma, short sentences, American spelling, exact numbers, no new claims, keep the caveats, keep the "we/I" rule. Do not let it "polish" the short sentences into long balanced ones.

The deck's "candor is the brand" is a marketing sentence. In the paper, candor is a property of the reporting, not a claim about the author.

### 5.11 Optional sections and missing pieces

- The draft already includes the protocol, "What was not tested" (4.3), statistics (3.6, Appendix B), training diagnostics (5.4), data and code availability (4.4, Declarations), and a limitations list. It does not need a new section.
- The one missing voice move is a pre-specification sentence in 4.1: "The Stage 4 protocol was written on December 16, 2026, before any Stage 4 resource was created." Add it if it is accurate. It strengthens the claim that the cells and the 30-episode budget were fixed before the results. The draft already says the 30-episode budget was a pre-declared deviation; good.
- A compact "What this run can and cannot support" table would fit, but the draft's Section 5.7 and 6 already summarize the evidence well. Do not add a table just to add one.
- A short compute note is already in Appendix A; keep it factual.
- The draft's Section 4.3 and limitations already cover the toy boundary and the not-tested list. Good.
- The draft's Section 3.6 and Appendix B already handle clustering, Wilson intervals and seed-level checks; the [paper-side statistics note][STATS] is consistent with them. Good.

## 6. French-language note

The French pages may be machine-translated or AI-edited. Use them for pronoun, register and terminology conventions, not as a source of polished French prose. The sample sentences below are templates. French quotations are normalized to straight apostrophes; wording is otherwise verbatim.

### 6.1 Recommendation: "nous"

- Use "nous" in the body of a French paper, even as a single author. It is the standard academic register in French, and it is what the [French training notes][FR-TRN] already do for method and company work: "Nous avons post-entraîné...", "Nous avons mesuré...", "Nous n'avons pas encore mesuré...". "Je" is reserved for personal conviction, advocacy and the signed essay: the [French essay][FR-OPED] opens "Je crée des jeux de données..."; the [French v0.9 notes][FR-A09] say "Une des questions qui me tiennent à cœur est simple." and "J'avais utilisé Claude...". A replication paper is method and evidence, so "nous".
- "Je" is not wrong, but it changes the genre. It reads as an essay or an opinion piece, and it invites the reader to weigh the person rather than the evidence. Use "je" only in a short signed "Note de l'auteur" or in the AI-use disclosure, if you want the personal accountability. Do not alternate "je" and "nous" within the same argument.
- "Nous" also avoids gendered first-person adjectives and participles ("je suis convaincu" or "convaincue"). For a non-binary author who uses "iel" in the third person, "nous" is the safer first-person choice. If you do use "je", rephrase to avoid gendered agreement: "je conclus", "je choisis", "je ne peux pas établir" are neutral; "je suis prêt" is not.
- "Iel" is third person. Do not use it for the author in the paper's first person. Use it only if a French bio or third-person note is required: "Hayven Jackson a fondé Krummholz AI... Iel dirige..." (see the [French staff page][FR-STAFF]). The site uses direct verbs and avoids gendered adjectives with "iel"; keep that pattern. Do not mix "iel" with "il" or "elle" in the same document. An English bio uses "they/them".
- A model opening for the French abstract: "Nous testons si le gain d'entraînement initial de SADL se reproduit dans un réglage conjoint à quatre tâches." A model conclusion: "Il s'agit d'une réplication partielle, pas d'un verdict sur SADL." A model limitation: "Ce résultat ne permet pas de conclure que SADL nuit à INTACT."

### 6.2 Register

- Standard, plain academic French, not the website's marketing register and not the op-ed's "on". The site's French is already standard Canadian French, not joual; it uses "vous" and imperatives for the web ("Découvrez", "Essayez", "Construisons"), which do not belong in a paper. Use declarative sentences, first-person plural or impersonal passive, no direct address, no exclamation marks.
- Avoid "on" as a substitute for "nous" ("on a mesuré") in the paper. The op-ed uses "on" for a conversational tone; that is not the paper's register. Avoid "ça" and "c'est" as sentence openers; use "cela" or a direct subject.
- Avoid hype: "révolutionnaire", "inédit", "percutant", "prouver", "démontrer" for a single replication, "solution", "à la pointe", "performances exceptionnelles". Use "indiquer", "suggérer", "être compatible avec", "ne pas reproduire", "ne pas observer", "ne pas permettre de conclure".
- Negative results: "Nous n'avons pas observé d'effet", "la différence n'est pas significative", "l'intervalle de confiance inclut zéro", "cela ne constitue pas une réfutation", "le résultat est compatible avec un plafond de performance". Avoid "échec" as a verdict; prefer "réplication partielle", "résultat dépendant du modèle", "non observé dans cette configuration". "Échec de réplication" is acceptable for a failed replication, but not when the test is underpowered or the baseline is saturated.
- Keep the house distinctions: "C'est une cible, pas un résultat atteint." "Un résultat de critère sur 832 questions réservées n'est pas un taux d'erreur mesuré dans l'usage quotidien." These are already in the [French training notes][FR-TRN] and are exactly the register to carry into the paper.
- Canadian French vocabulary is fine: "courriel", "R-D", "entraînement", "poids ouverts", "sur l'appareil", "point de contrôle", "graine", "réglage fin", "trousse de recherche", "harnais", "fiche de modèle", "notes de terrain", "ensemble réservé". Do not turn the paper into a glossary of québécois; these are standard. Avoid "G" for billion in formal prose; write "27 milliards" or keep "27B" with the official model name. The site's "27 G" is a web abbreviation, not paper style.
- For an international audience, use international French with Canadian vocabulary where natural. Avoid local idioms, "char", "souper", "c'est correct", "magasin" for a store. The site's French is already close to standard; do not make it more colloquial.

### 6.3 "iel" and gender

- In a French bio: "Hayven Jackson a fondé Krummholz AI... Iel dirige... Iel a travaillé...". The [French staff page][FR-STAFF] uses "iel" consistently and avoids gendered adjectives; keep that. Do not write "il" or "elle". If an adjective is unavoidable, rephrase or use an epicene construction; do not write "iel est fier" or "fière". If a noun is needed, "la personne à l'origine de..." is safer than "l'auteur" or "l'autrice", unless the publication's style uses "autrice".
- In the paper body, use "nous" (or "je"), so "iel" does not appear. If the paper has an author note, use "iel" there if it refers to Hayven in the third person. Do not use "iel" as a first-person pronoun.
- English: the staff page uses "they/them". If the paper has an English bio, use that. Do not use "he" or "she" anywhere.

### 6.4 Typography and terms

- French typography: non-breaking space before `:` `;` `?` `!` `%`, inside guillemets `« »`, decimal comma, thin or non-breaking space for thousands. The [French typography test][FRTEST] enforces a space before colons, guillemets with spaces, and no em dashes; it does not check question marks, so follow standard French for the paper. Examples: `96,2 %`, `8 082 exemples`, `p = 1,21 × 10⁻⁹`, `IC à 95 % : [73,0 ; 90,5]`, `17 décembre 2026`, `« je ne sais pas »`.
- No em dashes in French either. Use commas, colons, parentheses or a new sentence. The house rule applies to both languages.
- Terms: "réplication" for the study; "reproduire" for the verb ("le gain ne se reproduit pas"); "réplication partielle"; "ligne de base (baseline)" on first use, then "ligne de base"; "point de contrôle (checkpoint)"; "graine (seed)"; "réglage fin (fine-tuning)"; "requête réservée" or "ensemble réservé"; "trousse de recherche"; "harnais"; "fiche de modèle"; "notes de terrain"; "poids ouverts"; "sur l'appareil"; "taux de réussite de contrôle"; "moyenne macro"; "planificateur direct"; "CEM"; "test exact de McNemar"; "points de pourcentage"; "intervalle de confiance"; "taille d'effet"; "puissance statistique"; "comparaisons multiples"; "exploratoire"; "post hoc" in italics; "préspécifié" or "défini à l'avance". Use "pré-enregistré" only if the protocol was externally registered; the SADL protocols were pre-specified but not registered, so "préspécifié" is the accurate word.
- Keep method and model names: SADL, SIGReg, LeWM, INTACT, TI-JEPA, PushT, Cube, Reacher, TwoRoom, Q4_K_M, GGUF, LoRA, SFT, DPO. On first use, gloss: "CanonicalCapacityMatching (CCM, correspondance de capacité canonique)" or keep English and explain in a footnote. Do not translate "Atlantic 27B 1.0" to "Atlantique 27 G 1.0" in a paper; keep the official model names for indexability. "Krummholz AI" in the affiliation; "Krummholz AI (Krummholz IA)" once if you want the French brand.
- "SADL" is an acronym for "Supply And Demand Loss"; in French, keep "SADL" and gloss once as "perte d'offre et de demande (SADL)" only if it helps. Do not invent a French acronym that readers will not recognize.

### 6.5 AI disclosure in French

- Put it in a short "Divulgation" or "Note sur l'utilisation d'outils d'IA" at the end of the method or in the acknowledgements. Use "nous" if it is part of the paper's voice; use "je" if you want a signed personal note. Do not put "iel" in the disclosure for the author; first person is clearer.
- Template: "**Note sur l'utilisation d'outils d'IA.** J'ai utilisé [outil] pour [tâches]. J'ai conçu les protocoles, choisi les critères et vérifié les résultats par rapport aux fichiers enregistrés. L'outil n'a pas choisi les affirmations. Je suis responsable du contenu et des erreurs." If the paper uses "nous": "Nous avons utilisé [outil]... Nous avons conçu... Nous sommes responsables..." Both are acceptable; the signed "je" note is closer to the site's personal disclosures and avoids implying a team.
- Do not write "l'IA a écrit..." as a shield. State what the tool did and what the author verified. If the prose was AI-edited, say so. If the tool ran experiments, say that. Follow the venue's policy; arXiv does not allow an AI as an author.

## 7. Draft-specific checks (December 17 build)

These are against the 4:28 PM build of [paper_en_full.md][DRAFT]. Some may be fixed by the time you read this. The list is ordered by importance.

1. **Seed-level claim consistency.** The abstract says "seed-level significance is not established"; the conclusion says "the four-task initial-training claim therefore holds for LeWM" and does not mention the p = 0.25 floor. Add the caveat to the conclusion and soften "holds" to "is supported directionally at the episode level" or "replicates at the episode level, not at the seed level". This is the most important claim-consistency fix. A reader who reads only the conclusion should not come away stronger than the abstract.
2. **Author contributions versus AI disclosure.** "Ran the experiments, analyzed the results and wrote the manuscript" is stronger than the disclosure supports. The disclosure says the assistant did experiment orchestration, statistical computation, figure preparation and a first draft. Reconcile to "designed the replication, directed the experiment runs, checked the analysis and edited the manuscript" or similar. This is the most important candor fix.
3. **Author note versus actual "I" usage.** The new Author note says "I marks the author's judgment and responsibility", but the body uses "we" throughout and the only "I" is in the AI-use disclosure. Either add two or three "I" sentences at the joints (the protocol you fixed, what you personally verified, what you cannot attribute) or revise the note to say "I" is used for the AI disclosure. Move the note to the title page or an early footnote so the reader sees the convention before page 1. The note itself is the right idea; keep it.
4. **Encoding.** The draft contains "Â±" 10 times (Section 6.1 and elsewhere) alongside 10 correct "±" characters. Replace "Â±" with "±". Check the DOCX too; the double-encoding may enter in the build or copy step.
5. **Abstract length and access.** The abstract is 369 words. Aim for 220 to 250. Cut the opening theory sentence to one clause and move the full protocol comparison to the introduction. Keep the protocol mismatch, the two results, the INTACT baseline anomaly and the seed-level caveat. Also, "We provide the full protocol, equations, statistics, and artifacts" can read as public availability; the declarations say the repository is private and a public release is planned. Use "We report the full protocol, equations and statistics; the artifacts are in the replication repository" or keep "provide" only if the release is public by the time of submission.
6. **AI disclosure specificity.** "AI coding and writing assistant" is generic. Name the tool or tools if you are willing; the v0.9 note names Claude and Codex. Say what you personally verified, not only that you "reviewed the analysis". Do not overclaim.
7. **Phrases to tighten.** "The honest summary is"; "an important qualification"; "It is worth being precise"; "This is not a reason to ignore the result"; "The practical consequence is". See 5.10 for replacements. The first of these announces candor; the others are filler or defensive setup.
8. **Limitations order.** The list opens with seeds and episodes, but the protocol mismatch is the largest threat. Move the protocol-mismatch item and the one-GPU item to the top, then seeds and episodes, and move the closing hierarchy paragraph ("The largest limitation...") to the top. See 5.5.
9. **Placeholders.** Fill or remove "[Acknowledgments placeholder.]" and the metadata placeholders in [paper_meta.json][META]: `[Street Address]`, `[City, State/Province, Postal Code]`, `[Country]`, `[Email]`, `[ORCID]`. The public site lists 17A Main St, Belfast, ME 04915; use only contact details you want in a public paper.
10. **Notation.** The draft uses hyphens for ranges (23.8-47.7%) and e-notation for p-values (1.21e-9) consistently. That is acceptable. If you switch to en dashes or "1.21 × 10⁻⁹", switch everywhere. Do not introduce em dashes.
11. **Title.** "When Does SADL Help?" is a question and it works. It is specific and the paper answers it. Keep it. Do not change it to a grand theoretical title or a slogan.
12. **Data availability.** The draft says the repository is private and a public release is planned; keep that. Do not say "publicly available" until it is. The weights are on a volume and available from the author; that is clear.
13. **Abstract closing.** "argue that the field should report..." is a field-wide recommendation. It is fine in the discussion; in the abstract, consider ending with the specific claim and the artifacts. Optional.

**Additional check: toy numbers in Section 5.6.** The toy paragraph reports 2.33%, 11.48% and 12.27% in the main text. The disclaimer is good, and Table 6 excludes the toy, but the boundary file says mixing it into the SADL paper would overstate both. Remove the numbers from 5.6 or move them to a clearly labeled companion appendix or note. Keep the scope sentence. See 5.7.

## 8. Source map

Links are relative to this file. Code paths are relative to the workspace root.

- [DRAFT] Current English draft (December 17 build): `Xmas 2026 SADL Replication Experiment/paper/paper_en_full.md`
- [META] Paper metadata and title: `Xmas 2026 SADL Replication Experiment/paper/paper_meta.json`
- [A1] Atlantic 1.0 release notes, signed by Hayven Jackson: `krumm-seo/krummholz-website/public/field-notes/atlantic-1-0/index.html`
- [A09] Atlantic v0.9 release notes, signed by Hayven Jackson: `krumm-seo/krummholz-website/public/field-notes/atlantic-v0-9/index.html`
- [A82] Atlantic v8.2 field note: `krumm-seo/krummholz-website/public/field-notes/atlantic-v8-2/index.html`
- [SEB] Sebago field note: `krumm-seo/krummholz-website/public/field-notes/sebago-field-reader/index.html`
- [TRN] How Atlantic 1.0 was trained: `krumm-seo/krummholz-website/public/llms/training/index.html`
- [MC] Atlantic 27B 1.0 model card (Hugging Face README copy): `krumm-deck-work/hf_atlantic27.md`
- [CONST] Krummholz model constitution: `krumm-seo/krummholz-website/public/llms/constitution/index.html`
- [INV] Krummholz investor info page: `krumm-seo/krummholz-website/public/investors/index.html`
- [OPED] Build More Data Centers, signed advocacy essay: `krumm-seo/krummholz-website/public/advocacy/data-centers/index.html`
- [VAL] Krummholz AI LLC initial valuation memo: `krumm-deck-work/krummholz-investors/VALUATION.md`
- [DECK] November 2026 investor deck dump, copy and speaker notes: `krumm-deck-work/deck_dump.txt`
- [SADL-README] SADL replication experiment README (working notes): `Xmas 2026 SADL Replication Experiment/README.md`
- [TOY] The toy sweep is a separate research project: `Xmas 2026 SADL Replication Experiment/TOY_SEPARATE_PROJECT.md`
- [P4] Stage 4 protocol: `Xmas 2026 SADL Replication Experiment/stage-4-four-task/PROTOCOL.md`
- [R4] Stage 4 results: `Xmas 2026 SADL Replication Experiment/stage-4-four-task/RESULTS.md`
- [R3] Stage 3 results: `Xmas 2026 SADL Replication Experiment/stage-3-fromscratch/RESULTS.md`
- [BACKUP] Off-machine backup record: `Xmas 2026 SADL Replication Experiment/BACKUP.md`
- [PUNCT] Website punctuation check (forbids U+2014): `krumm-seo/krummholz-website/scripts/check_punctuation.py`
- [EDITOR] Internal editor that rejects em dashes: `krumm-seo/krummholz-website/standalone/internal/integrations.mjs`
- [FRTEST] French typography test: `krumm-seo/krummholz-website/scripts/test-fr.mjs`
- [FR-TRN] French training notes: `krumm-seo/krummholz-website/public/fr/llms/training/index.html`
- [FR-A09] French Atlantic v0.9 notes: `krumm-seo/krummholz-website/public/fr/field-notes/atlantic-v0-9/index.html`
- [FR-STAFF] French Hayven Jackson staff page: `krumm-seo/krummholz-website/public/fr/staff/hayven/index.html`
- [FR-OPED] French data-center essay: `krumm-seo/krummholz-website/public/fr/advocacy/data-centers/index.html`
- [STATS] Paper-side statistics notes: `Xmas 2026 SADL Replication Experiment/paper/stats_extra.json`

[DRAFT]: <./paper_en_full.md>
[META]: <./paper_meta.json>
[A1]: <../../krumm-seo/krummholz-website/public/field-notes/atlantic-1-0/index.html>
[A09]: <../../krumm-seo/krummholz-website/public/field-notes/atlantic-v0-9/index.html>
[A82]: <../../krumm-seo/krummholz-website/public/field-notes/atlantic-v8-2/index.html>
[SEB]: <../../krumm-seo/krummholz-website/public/field-notes/sebago-field-reader/index.html>
[TRN]: <../../krumm-seo/krummholz-website/public/llms/training/index.html>
[MC]: <../../krumm-deck-work/hf_atlantic27.md>
[CONST]: <../../krumm-seo/krummholz-website/public/llms/constitution/index.html>
[INV]: <../../krumm-seo/krummholz-website/public/investors/index.html>
[OPED]: <../../krumm-seo/krummholz-website/public/advocacy/data-centers/index.html>
[VAL]: <../../krumm-deck-work/krummholz-investors/VALUATION.md>
[DECK]: <../../krumm-deck-work/deck_dump.txt>
[SADL-README]: <../README.md>
[TOY]: <../TOY_SEPARATE_PROJECT.md>
[P4]: <../stage-4-four-task/PROTOCOL.md>
[R4]: <../stage-4-four-task/RESULTS.md>
[R3]: <../stage-3-fromscratch/RESULTS.md>
[BACKUP]: <../BACKUP.md>
[PUNCT]: <../../krumm-seo/krummholz-website/scripts/check_punctuation.py>
[EDITOR]: <../../krumm-seo/krummholz-website/standalone/internal/integrations.mjs>
[FRTEST]: <../../krumm-seo/krummholz-website/scripts/test-fr.mjs>
[FR-TRN]: <../../krumm-seo/krummholz-website/public/fr/llms/training/index.html>
[FR-A09]: <../../krumm-seo/krummholz-website/public/fr/field-notes/atlantic-v0-9/index.html>
[FR-STAFF]: <../../krumm-seo/krummholz-website/public/fr/staff/hayven/index.html>
[FR-OPED]: <../../krumm-seo/krummholz-website/public/fr/advocacy/data-centers/index.html>
[STATS]: <./stats_extra.json>
