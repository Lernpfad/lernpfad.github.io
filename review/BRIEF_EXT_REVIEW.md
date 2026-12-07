# Independent review of the German B2/C1 extension units (December 2026)

You are an independent reviewer: a very experienced teacher of German as a foreign language (DaF) and a careful
native-level editor of German and of American English. The units below were written by ONE author and have had no
second pair of eyes. Your job is to find what is wrong. Do not be polite about it and do not pad: report real problems only.

## What you are reviewing
A German course ("Lernpfad") for adult learners; explanations and translations are in **American English**.
Forty new units: B2 u11–u30 and C1 u11–u30. The learner wants to build vocabulary, reading and speaking.

Sources (review these; two units per file): `/home/claude/lernpfad/review/extension_src/b2_11_12.txt` … `c1_29_30.txt`.
The compact text format is described at the top of `/home/claude/lernpfad/tools/units_from_text.py` — read that first.
In short, each unit has: `@` title, `G` goals, `#W` 16 words (German | English | emoji | example | translation),
`#P` 8 phrases, `#D` dialogue (A = woman, B = man), `#G` one grammar point (`E:` explanation, `TH:`/`T:` table, `X:` examples,
then 8 exercises: `c:` multiple choice with the 1-based number of the right option, `t:` type the gap (accepted answers
separated by ` // `), `o:` put the words in order, `r:` rewrite (task | cue sentence | sentence with gap | accepted answers),
`f:` choose the right whole sentence), `#R` reading with `?` questions (3 options, 1-based key), `#S` 8 sentences,
`#K` speaking (lines to shadow, then `?` question | translation | model answer | translation | words to use).
The app shuffles multiple-choice options and word tiles itself; `___` is the gap; `{…}` is a hint shown to the learner.

## What to check in every unit
1. **German**: grammar, spelling, commas, word order, case, idiom, register. Is every sentence something an educated
   native speaker would actually say or write? Is it right for the level (B2 or C1)? Headword notes (article, plural,
   verb forms, fixed preposition and case) must be correct.
2. **English**: is each translation accurate and natural American English? Does it translate THIS sentence?
3. **Grammar point**: is the explanation correct, complete enough, and not misleading? Are table and examples right?
   For every exercise: is the keyed answer correct? Is it the ONLY defensible answer — could a good learner justify
   another option, or type another correct word that is not in the accepted list? Does the `why` state the rule correctly?
   For `o:` sentences: is there another natural word order (then it needs an alternative)?
4. **Reading**: coherent and well written? **Facts** (dates, numbers, names, attributions, legal or scientific claims):
   flag anything false, outdated or doubtful — use web search to check what you are not sure of. Questions: answerable
   from the text, exactly one correct option, key correct, distractors clearly wrong but not silly.
5. **Dialogue and speaking**: natural spoken German; model answers correct and at level; "words to use" actually fit.
6. **House rules**: family-friendly, no alcohol, no pork, never the name "Neda"; no `%` or `€` signs in German text
   (must be written "Prozent", "Euro"); no brackets in German sentences; nothing offensive or politically one-sided
   in a way a learner from Iran, Turkey or Germany would reasonably object to.
7. **Vocabulary**: is the English gloss the right meaning for this context? Does the example sentence use the headword
   naturally? Is anything too easy (A2/B1 word) or uselessly rare for the level?

## How to report
Do **not** edit the source files or anything else in the repository except your own report file.
Write your report to the path given in your task (Markdown). For each finding give:

```
### <LEVEL> uNN · <section: words / phrases / dialogue / grammar explanation / exercise 3 / reading / question 2 / sentences / speaking>
- severity: ERROR | IMPROVE | NIT
- current: <the exact current text, copied from the source, enough to find the line>
- problem: <one or two sentences>
- fix: <the exact replacement text for that field (German and, if it changes, the English translation)>
```

ERROR = wrong German, wrong translation, wrong answer key, second correct answer, wrong fact, wrong grammar rule,
house-rule violation. IMPROVE = correct but unnatural, unclear, misleading or off-level. NIT = small polish.
A replacement sentence must keep the format of the line (same fields, same order) and must not introduce new problems;
keep replacement sentences about the same length (recordings exist for every sentence, so do not rewrite what is fine).

End the report with: a one-line verdict per unit (fine / minor fixes / needs work) and a short list of anything you
checked on the web with the source. If a unit is clean, say so — do not invent findings.

Your final message back should be short: the path of your report, the counts of ERROR / IMPROVE / NIT, and the five
most serious findings in one line each.
