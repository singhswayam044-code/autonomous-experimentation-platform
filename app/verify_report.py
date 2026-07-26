import re

def extract_number(text, pattern):
    match = re.search(pattern, text)
    if match:
        for group in match.groups():
            if group is not None:
                return float(group.replace('%', ''))
    return None

def verify_report(report_text: str, actual_results: dict) -> dict:
    issues = []

    actual_rate_a = round(actual_results['rate_A'] * 100, 1)
    actual_rate_b = round(actual_results['rate_B'] * 100, 1)
    actual_pvalue = round(actual_results['p_value'], 4)
    actual_significant = actual_results['significant']

    found_a = extract_number(
        report_text,
        r'[Gg]roup\s*A.*?(\d+(?:\.\d+)?)\s*%|(\d+(?:\.\d+)?)\s*%.*?[Gg]roup\s*A'
    )
    found_b = extract_number(
        report_text,
        r'[Gg]roup\s*B.*?(\d+(?:\.\d+)?)\s*%|(\d+(?:\.\d+)?)\s*%.*?[Gg]roup\s*B'
    )

    if found_a is not None and abs(found_a - actual_rate_a) > 1:
        issues.append(
            f"Group A rate mismatch: report says {found_a}%, actual is {actual_rate_a}%"
        )

    if found_b is not None and abs(found_b - actual_rate_b) > 1:
        issues.append(
            f"Group B rate mismatch: report says {found_b}%, actual is {actual_rate_b}%"
        )

    sig_words_present = any(word in report_text.lower() for word in
                           ['not statistically significant', 'not significant', 'insignificant'])
    insig_words_present = any(word in report_text.lower() for word in
                             ['statistically significant', 'significant result', 'significant difference'])

    if actual_significant and sig_words_present:
        issues.append("Significance mismatch: result IS significant but report says it is not")
    if not actual_significant and insig_words_present and not sig_words_present:
        issues.append("Significance mismatch: result is NOT significant but report implies it is")

    pvalue_match = re.search(r'[Pp]-?value.*?(\d+\.\d+)', report_text)
    if pvalue_match:
        reported_pvalue = float(pvalue_match.group(1))
        if abs(reported_pvalue - actual_pvalue) > 0.01:
            issues.append(
                f"P-value mismatch: report says {reported_pvalue}, actual is {actual_pvalue}"
            )

    passed = len(issues) == 0

    return {
        "passed": passed,
        "issues": issues,
        "summary": "All checks passed." if passed else f"{len(issues)} issue(s) found: " + "; ".join(issues)
    }