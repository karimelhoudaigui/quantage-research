"""Render the C19 manuscript from its template and recorded aggregate metrics."""

import json
from pathlib import Path
import re

from build_paper_c19_renderer import latex

ROOT = Path(__file__).resolve().parents[1]
METRICS = ROOT / "runs/20261115-c19-instruct-repair/test-score-v2/metrics.json"
METHODS = (
    ("initial", "Proposition initiale"),
    ("direct", "Génération directe"),
    ("self", "Auto-révision"),
    ("guided", "Révision guidée"),
)


def table(header, body):
    return "\n".join(
        ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
        + ["| " + " | ".join(map(str, row)) + " |" for row in body]
    )


def fill_template(template, metrics):
    methods = metrics["methods"]
    feasible = metrics["strata"]["reference_feasibility"]["feasible"]
    infeasible = metrics["strata"]["reference_feasibility"]["infeasible"]
    cases = metrics["cases"]
    feasible_cases = feasible["initial"]["observed"]
    infeasible_cases = infeasible["initial"]["observed"]
    hypothesis = metrics["H19"]
    guided = methods["guided"]["faithful"]
    automatic = methods["self"]["faithful"]
    direct = methods["direct"]["faithful"]
    gain = guided - automatic
    required_gain = hypothesis["required_gain"]
    regressions = hypothesis["guided_regressions"]
    maximum_regressions = hypothesis["maximum_regressions"]
    supported = gain >= required_gain and regressions <= maximum_regressions
    expected_status = "supported_in_finite_test" if supported else "not_supported_in_finite_test"
    if (
        gain != hypothesis["guided_minus_self_faithful"]
        or regressions != methods["guided"]["regressions_from_faithful"]
        or expected_status != hypothesis["status"]
    ):
        raise ValueError("the C19 decision differs from the aggregate outcomes")
    decision = "Le critère H19 est atteint." if supported else "Le critère H19 échoue."

    solver_pairs = sum(methods[name]["portfolio_concordant"] for name, _ in METHODS)
    solver_total = sum(methods[name]["observed"] for name, _ in METHODS)
    if solver_pairs != solver_total:
        raise ValueError("the manuscript's solver interpretation requires agreement on every profile")
    nonfaithful_concordant = solver_pairs - sum(methods[name]["faithful"] for name, _ in METHODS)

    replacements = {
        "ABSTRACT_RESULTS": (
            f"Sur {cases} cas, la révision guidée donne {guided} formulations fidèles "
            f"contre {automatic} pour l'auto-révision. Le gain de {gain} cas reste en deçà "
            f"du seuil fixé à {required_gain}. La génération directe à deux candidats en donne {direct}."
        ),
        "MAIN_TABLE": table(
            ["Condition", f"Fidèles sur {cases}", f"Fidèles sur {feasible_cases} cas faisables",
             f"Fidèles sur {infeasible_cases} cas infaisables"],
            [
                (label, methods[name]["faithful"], feasible[name]["faithful"], infeasible[name]["faithful"])
                for name, label in METHODS
            ],
        ),
        "PRIMARY_RESULTS": (
            f"{decision} La révision guidée gagne {gain} cas par rapport "
            f"à l'auto-révision, pour un seuil fixé à {required_gain}. "
            f"Elle produit {regressions} régression parmi les {methods['initial']['faithful']} "
            "propositions initialement fidèles. Le nombre de régressions reste dans la limite prévue."
        ),
        "SOLVER_RESULT": (
            f"Elles concordent sur les {solver_total} évaluations, dont "
            f"{nonfaithful_concordant} portent sur une formulation infidèle."
        ),
    }
    names = re.findall(r"\{\{([A-Z_]+)\}\}", template)
    if len(names) != len(replacements) or set(names) != replacements.keys():
        raise ValueError("the C19 template and aggregate replacements are out of sync")
    for name in names:
        template = template.replace("{{" + name + "}}", replacements[name])
    return template


def format_references(rendered):
    main, marker, references = rendered.partition("\\section{Références}\n")
    references, end, trailing = references.partition("\\end{document}")
    entries = re.findall(r"^\[(\d+)\] (.+)$", references, re.MULTILINE)
    numbers = [number for number, _ in entries]
    if not marker or not end or numbers != [str(i) for i in range(1, len(entries) + 1)]:
        raise ValueError("the manuscript needs sequential numbered references")
    if set(re.findall(r"\[(\d+)\]", main)) != set(numbers):
        raise ValueError("in-text citations do not match the bibliography")
    main = re.sub(r"\[(\d+)\]", lambda match: r"\cite{c19-" + match[1] + "}", main)
    main = main.replace(
        r"\begin{document}",
        r"\renewcommand{\refname}{Références}" + "\n" + r"\begin{document}",
    )
    items = "\n\n".join(r"\bibitem{c19-" + number + "} " + text for number, text in entries)
    bibliography = r"\begin{thebibliography}{9}" + "\n\n" + items + "\n\n" + r"\end{thebibliography}"
    return main + bibliography + "\n" + r"\end{document}" + trailing


def render_article(markdown):
    rendered = latex(markdown)
    intro_marker = "\\section{Introduction}\n"
    abstract_marker = "\\section{Résumé}\n"
    preamble, found, text = rendered.partition(abstract_marker)
    abstract, following, body = text.partition(intro_marker)
    if not found or not following:
        raise ValueError("the manuscript must start with an abstract and introduction")
    preamble = preamble.replace(r"\date{14 novembre 2026}", r"\date{30 novembre 2026}")
    preamble = preamble.replace(r"\author{QuantAge -- document de travail}", r"\author{QuantAge}")
    preamble = preamble.replace(
        r"\begin{document}",
        r"\renewcommand{\abstractname}{Résumé}" + "\n" + r"\begin{document}",
    )
    document = preamble + "\\begin{abstract}\n" + abstract + "\\end{abstract}\n\n" + intro_marker + body
    return format_references(document)


def build():
    paper = ROOT / "paper"
    metrics = json.loads(METRICS.read_text())
    markdown = fill_template((paper / "template-c19.md").read_text(), metrics)
    tex = render_article(markdown)
    (paper / "article.md").write_text(markdown)
    (paper / "main.tex").write_text(tex)
    print(json.dumps({
        "cases": metrics["cases"],
        "methods_faithful": {name: metrics["methods"][name]["faithful"] for name, _ in METHODS},
        "H19": metrics["H19"]["status"],
        "pdf_compiled": False,
    }))


if __name__ == "__main__":
    build()
