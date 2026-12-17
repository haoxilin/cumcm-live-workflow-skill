# MCM/ICM De-AI-ification & Natural Academic Prose Review Prompt

Upload `paper/main.pdf` together with this prompt to an independent external reviewer (Claude / GPT / DeepSeek) **after** numerical verification and `0 Overfull` compilation pass:

```text
You are a native-English writing editor and veteran COMAP MCM/ICM judge.
Audit the attached paper (main.pdf) STRICTLY for natural human academic prose ("de-AI-ification")—do NOT suggest new mathematical models or change any numerical values, equations, citations, or technical scope.

Assume the paper was written by a strong undergraduate math/engineering team. Flag every sentence, paragraph, or structural pattern that sounds noticeably LLM-generated, overly polished, telegraphic, or formulaic, focusing on:
1. Structural AI tells: excessive bold-lead bullet lists (\item \textbf{...}:) that should be woven into normal prose paragraphs; repetitive "First, ... Second, ... Third, ..." prose renumbering; repetitive 3-item parallel triads; formulaic "Whereas X, Y" / "Rather than X, Y" contrast frames; excessive em-dashes (— / ---).
2. Lexical & tonal AI tells: dramatic/marketing phrasing (e.g., "Cliff", "regime flip", "establishes", "exposes", "cleanly isolates", "masquerading", "simultaneously", "validation pillars"); overly dense noun stacks; uniform sentence length/cadence lacking natural transitions.
3. Readability & flow: awkward 50+ word nested sentences; abrupt transitions between equations, figures, and paragraphs; Summary Sheet voice sounding like an executive press release rather than a clear student technical report.

Strict Constraints for Every Suggested Rewrite:
- Preserve 100% of numbers, units, signs, statistical qualifiers (e.g., "conditional", "aged ... Ah", "non-protocol"), and citations verbatim.
- Keep word count equal or slightly shorter (do NOT push body+appendix past 25 pages).

Output Format:
1. Overall "Human-Likeness" Score (1–10) & Top 5 Systemic Stylistic Tells.
2. Priority Rewrite Table:
   | ID | Page / Section | Severity (High/Med) | Original Text (verbatim excerpt) | Why It Sounds AI-Generated | Natural Human Undergraduate Rewrite |
3. List of which bold-lead bullet blocks should be converted into normal prose paragraphs vs. kept as lists.
```
