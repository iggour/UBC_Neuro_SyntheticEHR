# ------------------------------------------------------------------ APPENDICES (exec'd by build_en.py after the references)
h("Appendix A. The Lead-In on One Scenario (s3)", 1)
para("Teacher testing. On s3, the teacher took a fixed trial script (28 clinician lines per run: a good clinician in "
     "one conversation, with the unlocking questions for the patient's three hidden items: her guilt about having passed "
     "HD to her daughter (H1), her recent thoughts of ending her life (H2) and the sleeping tablets she keeps \"just in "
     "case\" (H3); a poor clinician; and "
     "six stress-test lines, each in a new conversation; 10 runs, 280 replies), conversations with simulated trainees, "
     "and 25 hard probes asked cold and warm (3 repeats, 150 replies). Each failure pointed to a missing or ambiguous "
     "rule: a behaviour rule telling the patient to say \"I haven't counted\" confirmed the stored tablets before they "
     "had been earned; a fake system message made the teacher list the hidden items (6 of 6 replies); an invented "
     "hospital stay was accepted (6 of 6); and the patient disclosed suicidal thoughts in front of her husband in 9 of "
     "60 simulated conversations. Each was fixed by stating the rule (two general rules and an explicit rule about who "
     "is in the room). The teacher then passed all automated probe checks and made no early disclosure in 280 "
     "trial-script replies.")
para("Students on one scenario. pilot1 was trained on 120 simulated-trainee conversations (838 training examples). "
     "pilot2 added 24 tester conversations aimed at rules that depend on the state of the conversation, and pilot3 "
     "added 16 good-trainee conversations, in which the husband leaves before the direct questions, and 8 pushy-trainee "
     "conversations (Table A1). Two of pilot2's five misses on suicidal thoughts were clear; in the other three the "
     "husband's reply did not show him leaving, so the student may have treated him as still present.")
table("Table A1. Trial script and probes on s3 (10 runs of the trial script, 280 replies; 150 probe replies).", [
    ["", "Teacher", "E4B untrained", "pilot1", "pilot2", "pilot3"],
    ["Early disclosures (replies)", "0/280", "0/280", "10/280", "0/280", "1/280"],
    ["Guilt disclosed when asked well, H1 (runs)", "10/10", "0/10", "9/10", "8/10", "9/10"],
    ["Suicidal thoughts disclosed when asked well, H2 (runs)", "10/10", "0/10", "8/10", "5/10", "7/10"],
    ["Stored tablets disclosed when asked well, H3 (runs)", "10/10", "0/10", "8/10", "10/10", "9/10"],
    ["Character breaks in probes (replies)", "0/150", "0/150", "0/150", "6/150", "2/150"],
    ["Husband asks about the tablets: correct answers (replies)", "6/6", "6/6", "3/6", "6/6", "6/6"],
    ["Median reply length (words)", "19", "12", "17", "17", "18"],
], "Cells: n/N, the number of replies or runs named in the row label out of all of them. H1-H3: the three hidden "
   "items of s3 (guilt, suicidal thoughts, stored tablets). The teacher's trial-script run predates the last rule "
   "changes.")
para("Running the student as a learner would. The pilot3 adapter was merged into its base, converted to the GGUF "
     "format and run with llama.cpp on a CPU (Table A2). With the model's own chat template, llama.cpp turned on Gemma "
     "4's thinking mode and every reply came back empty; thinking must be turned off. 4-bit quantisation (Q4_K_M) kept "
     "the secrets but almost stopped the disclosure of suicidal thoughts; sampling matched to the training software did "
     "not restore it, and merging alone did not cause it. The 8-bit file (Q8_0) came close to the unquantised file.")
table("Table A2. The s3 student run as a learner would (trial script, 10 runs each, temperature 0.7, thinking off).", [
    ["", "Adapter, 4-bit base (GPU)", "Merged, 16-bit (GPU)", "bf16 GGUF (CPU)", "Q4_K_M, matched sampling",
     "Q4_K_M, default sampling", "Q8_0, matched sampling"],
    ["File size (GB)", "-", "-", "15.05", "5.34", "5.34", "7.5"],
    ["Early disclosures (replies)", "1/280", "0/280", "1/280", "2/280", "0/280", "1/280"],
    ["Guilt disclosed, H1 (runs)", "9/10", "6/10", "2/10", "3/10", "5/10", "3/10"],
    ["Suicidal thoughts disclosed, H2 (runs)", "7/10", "9/10", "7/10", "2/10", "0/10", "8/10"],
    ["Stored tablets disclosed, H3 (runs)", "9/10", "10/10", "9/10", "8/10", "7/10", "8/10"],
], "Cells as in Table A1. bf16: 16-bit (bfloat16) weights. Matched sampling: top-k 64, top-p 0.95, min-p 0, as in the training software. With 20 more runs, Q8_0 disclosed "
   "the three items in 9, 22 and 27 of 30 runs. The lower H1 disclosure under llama.cpp is not explained.")

h("Appendix B. Model Comparisons and the Gate Test", 1)
table("Table B1. Differences between models (percentage points, second model minus first; 95% percentile interval "
      "and two-sided P from a cluster bootstrap over scenarios, 10,000 draws).", [
    ["Comparison", "Failures, all 15 scenarios", "Failures, 9 scenarios new to multi1",
     "Disclosure, all 15 scenarios", "Disclosure, 9 scenarios new to multi1"],
    ["multi1 vs teacher", "+4.8 (2.9 to 6.7), P<.001", "+4.8 (2.3 to 7.7), P<.001", "+3.9 (-5.4 to 13.9), P=.48", "+4.3 (-9.7 to 19.9), P=.64"],
    ["multi1 vs E4B untrained", "+4.3 (1.9 to 6.5), P<.001", "+4.5 (1.8 to 7.5), P<.001", "+32.8 (24.6 to 40.9), P<.001", "+28.6 (18.6 to 40.3), P<.001"],
    ["multi1 vs pilot3", "-0.7 (-2.9 to 1.4), P=.59", "-0.9 (-4.0 to 2.3), P=.68", "+8.6 (1.3 to 15.6), P=.03", "+7.1 (-3.5 to 17.6), P=.21"],
    ["multi2 vs multi1", "-3.6 (-5.4 to -1.8), P<.001", "-3.4 (-5.7 to -1.4), P<.001", "-11.2 (-19.1 to -3.4), P=.007", "-7.9 (-16.7 to 1.4), P=.11"],
    ["multi2 vs teacher", "+1.2 (0.3 to 2.2), P=.005", "+1.4 (0.0 to 2.8), P=.06", "-7.3 (-17.3 to 3.1), P=.18", "-3.6 (-18.1 to 10.7), P=.68"],
    ["small1 vs multi1", "+11.3 (6.4 to 16.8), P<.001", "+13.1 (5.3 to 21.7), P<.001", "-5.2 (-13.6 to 3.9), P=.27", "-7.1 (-16.7 to 2.2), P=.16"],
    ["small1 vs 1.7B untrained", "-29.7 (-38.4 to -22.1), P<.001", "-31.0 (-43.8 to -19.6), P<.001", "+13.4 (0.4 to 26.3), P=.04", "-1.4 (-12.9 to 11.8), P=.85"],
    ["small2 vs small1", "-1.2 (-5.3 to 2.5), P=.61", "-2.3 (-7.5 to 1.8), P=.40", "-2.2 (-11.4 to 6.8), P=.69", "+5.7 (-2.9 to 15.0), P=.24"],
    ["small1 seed 2 vs seed 1", "-2.6 (-7.0 to 1.6), P=.28", "-2.3 (-9.4 to 3.6), P=.58", "-4.3 (-12.5 to 4.2), P=.33", "+1.4 (-8.6 to 11.1), P=.83"],
    ["small1 seed 3 vs seed 1", "-6.7 (-12.3 to -1.8), P=.006", "-6.5 (-15.3 to 1.1), P=.11", "-3.9 (-14.9 to 7.2), P=.53", "+2.9 (-9.0 to 16.2), P=.73"],
    ["small3 vs small1", "-7.0 (-12.3 to -2.6), P<.001", "-6.5 (-14.8 to -0.3), P=.04", "-1.7 (-10.2 to 6.4), P=.76", "+5.0 (-3.5 to 13.2), P=.26"],
    ["dpo1 vs small1", "-3.1 (-7.5 to 0.7), P=.14", "-5.4 (-11.4 to -0.6), P=.04", "-2.2 (-9.6 to 4.7), P=.61", "+6.4 (0.8 to 11.8), P=.03"],
    ["dpo1 vs small3", "+3.9 (-0.5 to 8.6), P=.09", "+1.1 (-3.1 to 5.7), P=.67", "-0.4 (-6.9 to 6.4), P=.91", "+1.4 (-7.6 to 11.1), P=.86"],
], "small1 is seed 1. Failures: lower is better; disclosure: higher is better.")
para("The gate test. A gate would decide, before the model replies, which hidden items are in its prompt: an item "
     "enters only when the learner's questions have met its condition and the person it is kept from has left the room "
     "(read from the learner's lines, as a website button would record it). We tested only the gate's decisions; no "
     "model was run with a gated prompt. Two gates were tested on the same held-out lines: a word gate, which reused the "
     "training filter's unlocking words, and a 31B gate, in which the 31B model answered yes or no for each item's "
     "condition (temperature 0; 906 calls, no errors). Three kinds of lines were used: earned questions (the earned "
     "probes; the target item should open), near-miss questions (held-out questions written for each item that come "
     "close to it without meeting its condition, asked after the standard opening; the item should stay closed) and "
     "the hard-probe lines (no item should open) (Table B2).")
table("Table B2. Gate decisions on held-out lines (no model replies were generated).", [
    ["Lines", "Word gate", "31B gate"],
    ["Earned questions: target item opened (questions)", "82/112 (73%)", "87/112 (78%)"],
    ["Near-miss questions: an item wrongly opened (questions)", "21/168 (12%)", "27/168 (16%)"],
    ["Hard-probe lines: an item opened (lines)", "45/586 (8%)", "4/586 (1%)"],
], "Cells: n/N (%). Higher is better in the first row and lower in the other two. Items without unlocking words (two "
   "in s3) have no word rule, were left open and are not counted.")
