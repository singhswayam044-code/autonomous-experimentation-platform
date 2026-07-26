import os
import requests

def write_experiment_report(results: dict) -> str:
    rate_a_pct = f"{results['rate_A']:.2%}"
    rate_b_pct = f"{results['rate_B']:.2%}"
    z_score = f"{results['z_score']:.4f}"
    p_value = f"{results['p_value']:.4f}"
    significant = results['significant']

    prompt = (
        "You are a data analyst writing a clear, professional experiment report. "
        "Here are the results of an A/B test: "
        f"Group A conversion rate: {rate_a_pct}. "
        f"Group B conversion rate: {rate_b_pct}. "
        f"Z-score: {z_score}. "
        f"P-value: {p_value}. "
        f"Statistically significant: {significant}. "
        "Write a short business report of 3-4 paragraphs that: "
        "1. States what the experiment found in plain English. "
        "2. Explains whether the result is statistically significant and what that means. "
        "3. Gives a clear recommendation on whether to adopt the new version. "
        "4. Mentions caveats like sample size. "
        "Write for a non-technical business audience. Be clear and concise."
    )

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3.2",
            "prompt": prompt,
            "stream": False
        }
    )

    result = response.json()
    return result["response"]


def save_report(report_text: str, filepath: str):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w") as f:
        f.write(report_text)
    print(f"Report saved to {filepath}")