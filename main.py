from llm import ask, MODELS

QUESTION = "What is the biggest risk in large-scale software projects, in one sentence?"

PREVIEW_LEN = 55


def preview(text):
    text = text.replace("\n", " ")
    return text if len(text) <= PREVIEW_LEN else text[:PREVIEW_LEN - 1] + "…"


def h_border(left, mid, right, col_widths):
    return left + mid.join("─" * (w + 2) for w in col_widths) + right


def table_row(cells, col_widths):
    return "│ " + " │ ".join(f"{c:<{col_widths[i]}}" for i, c in enumerate(cells)) + " │"


if __name__ == "__main__":
    results = []
    print(f"Question: {QUESTION}\n")
    for model in MODELS:
        try:
            answer, latency, in_tok, out_tok, cost = ask(QUESTION, model)
            results.append((model, preview(answer), f"{latency:.2f}s", f"${cost:.6f}"))
        except Exception as e:
            results.append((model, preview(f"ERROR: {e}"), "-", "-"))

    headers = ("Model", "Answer Preview", "Latency", "Cost")
    col_widths = [max(len(row[i]) for row in results) for i in range(4)]
    col_widths = [max(col_widths[i], len(headers[i])) for i in range(4)]

    print(h_border("┌", "┬", "┐", col_widths))
    print(table_row(headers, col_widths))
    print(h_border("├", "┼", "┤", col_widths))
    for row in results:
        print(table_row(row, col_widths))
    print(h_border("└", "┴", "┘", col_widths))
