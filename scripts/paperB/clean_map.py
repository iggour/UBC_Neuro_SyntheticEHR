"""Clean wording for every yellow note when the preprint (tex) version is built."""
CLEAN = {
    "DRAFT v0.1, 3 December 2026, for the authors only. Yellow = decisions or checks for the authors.": "",
    "full name": "",
    "check spelling": "",
    "department to be confirmed": "",
    "department; confirm affiliations of all authors": "",
    "email and postal address": "",
    "website URL; cite the companion paper if it is published first": "https://iggour.github.io/UBC_Neuro_SyntheticEHR/",
    "reviewers per family to be confirmed": "",
    "review of the drafted rules pending": "and were not reviewed rule by rule by hand",
    "Wording to match the target journal's policy on generative AI.": "",
    "check name and affiliation": "",
    "To be confirmed.": "",
    "To be confirmed; for example, none declared.": "",
}

ABSTRACT_SHORT = (
    "Simulated patients played by large language models (LLMs) could let clinicians practise rare, high-stakes "
    "conversations, such as those in Huntington disease (HD), but models that play patients well need a server, and a "
    "good simulated patient must keep its secrets under pressure yet share them when asked well. We distilled a "
    "fact-anchored HD simulated patient (a Gemma 4 31B teacher; 15 fictional scenarios with 58 hidden items) into small "
    "students (Gemma 4 E4B and Qwen3-1.7B) by fine-tuning on rule-filtered teacher conversations, and evaluated 12 models "
    "on both sides: 586 replies to held-out adversarial probes (failures) and 232 replies to well-asked questions "
    "(disclosure when earned), scored by an LLM judge checked against 293 human-checked labels and a judge from another "
    "model family. The untrained E4B rarely failed (0.5%) but rarely disclosed (19.8%, teacher 48.7%), so a leak rate "
    "alone would have chosen it. The E4B student disclosed at the teacher's level (52.6%), also in families never used "
    "in training, but failed more often (4.8%); adding pressure-resistance data traded disclosure for secrecy (41.4%, "
    "1.2%). Shrinking to 1.7B parameters kept disclosure (43-47%) but raised failures to 9.4-16.0% across three seeds: "
    "keeping secrets broke first. More pressure data helped; preference optimisation with rule-labelled pairs and reply "
    "filtering did not."
)
CLEAN.update({
    "Confirm with the supervisor whether a statement that research ethics review was not required is needed, and its wording.": "",
})
CLEAN.update({
    "Decide: scenario files, role cards, probes, scripts and reference labels in the project repository (public at submission?); generated conversations and model outputs (about 100 MB) on request or in a data repository; trained adapters under the Apache 2.0 licence.":
        "Scenario files, probes, scripts, model outputs and reference labels are available from the corresponding author on reasonable request.",
})
