"""Render the TEX item list from build_en.py as a self-contained LaTeX preprint (pdflatex, arXiv-friendly)."""
import re

TITLE = ("Keeping Secrets and Opening Up: Two-Sided Evaluation of a Huntington Disease Simulated Patient "
         "Distilled Into Small Local Language Models")
AUTHORS = r"""\author[1]{Tongyang Zhang}
\author[2]{Akshaj}
\author[2]{Federico Bola\~nos}
\author[2]{Timothy Murphy\thanks{Corresponding author.}}
\affil[1]{Chongqing Medical University, Chongqing, China}
\affil[2]{Djavad Mowafaghian Centre for Brain Health, University of British Columbia, Vancouver, Canada}"""

PREAMBLE = r"""\documentclass[11pt]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\usepackage[margin=1in]{geometry}
\usepackage{microtype}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{array}
\usepackage[font=small,labelfont=bf]{caption}
\usepackage{authblk}
\usepackage[hidelinks]{hyperref}
\usepackage{url}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}
\renewcommand\Affilfont{\small}
\setlength{\parskip}{3pt}
"""

URL = re.compile(r"(https?://[^\s,;)]+[^\s,;).])")


def esc(s):
    s = s.replace("2x10^-4", "\x00A").replace("2x10^-5", "\x00B")
    parts = URL.split(s)
    out = []
    for i, p in enumerate(parts):
        if i % 2:
            out.append(r"\url{" + p + "}")
            continue
        p = p.replace("\\", r"\textbackslash{}")
        for a, b in (("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"), ("_", r"\_"),
                     ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")):
            p = p.replace(a, b)
        p = re.sub(r'"([^"]*)"', r"``\1''", p)          # straight double quotes -> TeX quotes
        p = p.replace(" - ", " -- ")
        out.append(p)
    s = "".join(out)
    return s.replace("\x00A", r"$2\times10^{-4}$").replace("\x00B", r"$2\times10^{-5}$")


def strip_label(text, word):
    return re.sub(rf"^{word} [A-Z]?\d+\.\s*", "", text)


def table_tex(title, rows, note):
    n = len(rows[0])
    size = r"\scriptsize" if n >= 6 else r"\small"
    first = [row[0] for row in rows if not (len(row) == 1 and row[0].startswith("§"))]
    body = [c for row in rows[1:] if not (len(row) == 1 and row[0].startswith("§")) for c in row[1:]]
    if max(len(c) for c in first) <= 26:
        spec = "l" + "Y" * (n - 1)                       # short labels: no wrapping
    elif body and max(len(c) for c in body) <= 8:        # long labels, short numbers: widen the label column
        w = 3.0 if n <= 6 else 2.0; o = (n - w) / (n - 1)
        spec = r">{\hsize=%.2f\hsize}Y" % w + (r">{\hsize=%.2f\hsize}Y" % o) * (n - 1)
    else:
        spec = "Y" * n
    lines = [r"\begin{table}[htbp]", r"\centering", size, r"\caption{" + esc(strip_label(title, "Table")) + "}",
             r"\begin{tabularx}{\linewidth}{" + spec + "}", r"\toprule"]
    for i, r in enumerate(rows):
        if len(r) == 1 and r[0].startswith("§"):            # panel heading across all columns
            if i > 1:
                lines.append(r"\addlinespace")
            lines.append(r"\multicolumn{%d}{p{\dimexpr\linewidth-2\tabcolsep}}{\textbf{%s}} \\" % (n, esc(r[0][1:])))
            continue
        cells = [esc(c) for c in r]
        if i == 0:
            cells = [r"\textbf{" + c + "}" if c else "" for c in cells]
        lines.append(" & ".join(cells) + r" \\")
        if i == 0:
            lines.append(r"\midrule")
    lines += [r"\bottomrule", r"\end{tabularx}"]
    if note:
        lines.append(r"\par\smallskip\parbox{\linewidth}{\footnotesize " + esc(note) + "}")
    lines.append(r"\end{table}")
    return "\n".join(lines)


def render(items):
    body = []
    in_appendix = False
    for it in items:
        k = it[0]
        if k == "abstract":
            body.append(r"\begin{abstract}" + "\n" + esc(it[1]) + "\n" + r"\end{abstract}")
        elif k == "keywords":
            body.append(r"\noindent\textbf{Keywords:} " + esc(it[1]) + "\n")
        elif k == "h":
            text, level = it[1], it[2]
            if text.startswith("Appendix") and not in_appendix:
                body.append(r"\appendix" + "\n" + r"\renewcommand{\thetable}{\Alph{section}\arabic{table}}")
                in_appendix = True
            if in_appendix and level == 1:
                title = re.sub(r"^Appendix [A-Z]\.\s*", "", text)
                body.append(r"\section{" + esc(title) + "}" + "\n" + r"\setcounter{table}{0}")
            else:
                cmd = r"\section" if level == 1 else r"\subsection*" if text in (
                    "Acknowledgments", "Data Availability") else r"\subsection"
                body.append(cmd + "{" + esc(text) + "}")
        elif k == "p":
            body.append(esc(it[1]) + "\n")
        elif k == "table":
            body.append(table_tex(it[1], it[2], it[3]))
        elif k == "fig":
            body.append("\n".join([r"\begin{figure}[htbp]", r"\centering",
                                   r"\includegraphics[width=0.92\linewidth]{" + it[1] + "}",
                                   r"\caption{" + esc(strip_label(it[2], "Figure")) + "}", r"\end{figure}"]))
        elif k == "refs":
            body.append(r"\begin{thebibliography}{99}\small")
            for n, r in enumerate(it[1], 1):
                body.append(r"\bibitem{r%d} " % n + esc(r))
            body.append(r"\end{thebibliography}")
    return (PREAMBLE + r"\title{" + TITLE + "}\n" + AUTHORS + "\n" + r"\date{}" + "\n" + r"\begin{document}" + "\n"
            + r"\maketitle" + "\n" + "\n\n".join(body) + "\n" + r"\end{document}" + "\n")
