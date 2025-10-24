import os
from datetime import datetime

def save_html_report(results, submission_name, reference_names, report_dir="reports"):
    os.makedirs(report_dir, exist_ok=True)
    report_path = os.path.join(report_dir, submission_name + "_report.html")

    total_sentences = len(set([r["submission_sentence"] for r in results]))
    plagiarized_sentences = len(results)
    plagiarism_percent = (plagiarized_sentences / max(total_sentences, 1)) * 100

    html_content = f"""
    <html>
    <head>
        <title>Plagiarism Report - {submission_name}</title>
        <style>
            body {{ font-family: Arial, sans-serif; padding: 20px; background-color: #f9f9f9; color: #222; }}
            h1 {{ color: #2c3e50; }}
            .summary {{ margin-bottom: 20px; color: #34495e; }}
            .plagiarized {{ background-color: #ffebee; padding: 10px; margin: 5px 0; border-left: 5px solid #e74c3c; color: #c0392b; }}
            .reference {{ color: #2980b9; font-style: italic; }}
            .no-plagiarism {{ color: #27ae60; font-weight: bold; }}
        </style>
    </head>
    <body>
        <h1>Plagiarism Report - {submission_name}</h1>
        <div class="summary">
            <p><strong>Total suspicious sentences:</strong> {plagiarized_sentences}</p>
            <p><strong>Overall plagiarism percentage:</strong> {plagiarism_percent:.2f}%</p>
            <p><strong>Generated on:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        <hr>
        <h2>Details:</h2>
    """

    if results:
        for r in results:
            ref_name = reference_names[r["reference_id"]]
            html_content += f"""
            <div class="plagiarized">
                <p><strong>Submission:</strong> {r['submission_sentence']}</p>
                <p class="reference"><strong>Reference ({ref_name}):</strong> {r['reference_sentence']} | Similarity: {r['similarity']:.2f}</p>
            </div>
            """
    else:
        html_content += "<p class='no-plagiarism'>No plagiarism detected!</p>"

    html_content += """
    </body>
    </html>
    """

    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html_content)
