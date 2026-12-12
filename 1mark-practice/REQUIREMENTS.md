# CBSE 10 — 1-Mark Practice: Requirements Spec

Owner: Arun · Student: CBSE Class 10 · Subjects: Mathematics (Standard, 041) and Science (086)
Status: pilot in progress · Spec date: 2026-12-12

## 1. Goal
A bank of 1,000 one-mark questions per subject (2,000 total), plus a standalone touch-friendly test app that uses the bank. No Claude tokens are used while the student is testing.

## 2. Question bank
- **Size:** 1,000 per subject, Maths Standard and Science.
- **Mark value:** every question carries 1 mark.
- **Formats:** MCQ, Assertion-Reason (A-R), and typed word/numeric answers. Prefer MCQ; typed answers only where options would give the answer away.
- **Source priority:** (1) genuine previous board questions (PYQ); (2) official CBSE sample papers / CBSE question bank; (3) NCERT textbook and Exemplar; (4) CBSE-style questions written fresh.
- **Honest labelling:** each question has a source tag: `PYQ`, `Sample paper`, `NCERT`, or `CBSE-style`. A question is called a PYQ only with year, paper code and question number. The tag shows in the app and in the PDFs.
- **Provenance level:** official CBSE PDFs were not reachable from the build environment, so PYQ wording is taken from third-party copies of board papers and lightly normalised. Marked `conf: "sec"` (secondary source) or `"low"` (paper code not confirmed).
- **Copyright:** no word-for-word copying from coaching sites or paid question banks. Ideas may be used; questions are rewritten.
- **Syllabus:** current CBSE syllabus only; deleted topics are dropped.
- **Per-question fields:** id, subject, chapter, type, question, options, answer, one hint, short explanation, difficulty (easy/medium/hard, estimated), estimated seconds, source tag and reference, optional SVG diagram, optional calculation flag.
- **Diagrams:** drawn as inline SVG; questions needing a figure that cannot be drawn are skipped.
- **Answer checks:** Maths answers verified by computation; Science answers checked against NCERT / marking schemes.
- **Typed answers:** accepted within a per-question tolerance (usually ±1% or stated decimals); word answers match a list of accepted forms.

## 3. Difficulty rubric (estimated, not official)
- Easy: direct recall or one formula, one step.
- Medium: two steps, or a concept applied to a simple situation.
- Hard: several concepts combined, or a common trap (sign error, unit conversion).
The report flags questions whose real accuracy disagrees with the tag.

## 4. Default time per test
Per question: base MCQ 60 s, typed/numeric 90 s, A-R 120 s.
Multiplier: easy x0.8, medium x1.0, hard x1.3. Add 20 s for a diagram/table; add 30 s for a long calculation.
Test total = sum of picked questions, rounded up to the next whole minute. Shown before the test; the student can override (stepper plus presets such as Relaxed x1.25, Exam pace x0.9).

## 5. Test app (standalone, no server needed)
- One HTML file with the bank embedded; runs in Safari on iPad, also on phone and desktop. Hosted from the repo via GitHub Pages; can be added to the Home Screen.
- **Start inputs:** subject; chapter-wise (one or several chapters) or mixed; number of questions; time (default calculated, overridable); show hint on/off.
- **During test:** full-screen, one question at a time, large touch targets, on-screen number pad for typed answers. One hint per question; it never reveals the answer. Two timers always visible: overall test timer (counts down, turns red and goes negative after time-up) and a per-question timer (counts up, turns amber past the estimate). No cutoff: the student may finish after time-up.
- **Results:** score, time used vs limit, a clear "Time limit exceeded by mm:ss" note when over, time per question.
- **Review:** one question at a time with correct answer, student's answer, correct / wrong / correct-with-hint badge, explanation, source tag.
- **Assessment screen:** per-chapter strong/weak labels, overall history, pending questions, and a rule-based coaching note (what to revise this week). No Claude call needed.

## 6. No-repeat and gap rules
- A question appears in one test; afterwards it stays out unless the student answered it wrong, skipped it, or used the hint.
- Correct with no hint: retired for good.
- Wrong, skipped, or correct-with-hint: returns after a gap of tests. The gap grows 2, then 4, then 8 tests while the student keeps missing or hinting it. A clean correct answer on return retires it.
- Correct-with-hint counts as correct in the score but still returns after the gap.
- Questions still inside their gap are never served; if fewer questions are eligible than requested, the test is shorter and says so.
- Returning (due) questions are picked first, then unseen ones.

## 7. Chapter labels (Assessment)
Per chapter, from clean-correct answers (correct, no hint):
- Strong: 9 or more out of 10 (90%+), at least 5 attempts.
- Developing: 70-89%.
- Weak: below 70%.
- Not enough data: fewer than 5 attempts.

## 8. Progress storage
- Saved in the browser (local storage) on the device. Works on iPad Safari. Safari can clear site data after about 7 days of non-use, or if history is cleared or Private Browsing is used; installing to the Home Screen reduces this risk.
- Backup tab offers: Download progress file, Copy progress as text, optional Share, and a manual-copy text box. Restore works from a chosen file or pasted text. No dependence on the share sheet or hidden file inputs, because those can hang on iPad Safari and in embedded previews. Import merges by timestamp per question (newest record wins), never overwriting newer results with older ones.
- The home screen shows "last backed up" and prompts to save after a test.
- Online sync (Supabase / Google Sheets) is a possible later step, not in scope now.
- Student is identified by a simple code only; no personal details are stored.

## 9. Skill (Claude)
The skill is a one-time / occasional builder, kept short to save tokens:
- Build and extend the question bank in chapter batches across sessions, tracked in `STATUS.md`.
- Run scripts to validate, estimate times, generate `.md` and PDFs, and rebuild the app.
- The student never needs Claude to take a test, see the assessment, or start a test.

## 10. Repo layout (`arunilan/cbse10`, folder `1mark-practice/`)
- `app/` — `template.html` and the built `index.html` (bank embedded)
- `bank/maths/`, `bank/science/` — one JSON file per chapter
- `md/` — token-friendly Markdown copies of the bank
- `pdf/` — question papers and answer papers
- `tools/` — validate/build scripts
- `STATUS.md` — build progress and PYQ vs other counts per chapter
- `REQUIREMENTS.md` — this file

## 11. Build plan
1. Pilot: about 30 questions per subject, app, scripts, PDFs.
2. Chapter batches until 1,000 per subject; each batch validated, built and pushed.
3. After each batch, report the real PYQ share per subject.
