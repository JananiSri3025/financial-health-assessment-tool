from flask import Flask, request, send_file
import pandas as pd
import os
import pdfkit
from datetime import datetime

app = Flask(__name__)
config = pdfkit.configuration()
UPLOAD_FOLDER = "uploads"
REPORT_FOLDER = "reports"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REPORT_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"csv", "xlsx"}

#  CHANGE THIS if your wkhtmltopdf path is different
#WKHTML_PATH = r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"
#config = pdfkit.configuration(wkhtmltopdf=WKHTML_PATH)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET", "POST"])
def home():
    summary_html = ""

    if request.method == "POST":
        file = request.files.get("file")

        if not file or not allowed_file(file.filename):
            return "<h3 style='color:red'>Upload valid CSV or XLSX file</h3>"

        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)

        # Read file
        if file.filename.endswith(".csv"):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)

        # Normalize column names
        df.columns = df.columns.str.strip().str.lower()

        required_cols = {"year", "revenue", "expenses"}
        if not required_cols.issubset(df.columns):
            return f"<h3 style='color:red'>Missing columns. Found: {list(df.columns)}</h3>"

        # Calculations
        total_revenue = df["revenue"].sum()
        total_expenses = df["expenses"].sum()
        profit = total_revenue - total_expenses
        profit_margin = (profit / total_revenue) * 100 if total_revenue else 0

        insight = (
            "Business is financially strong with good profit margin."
            if profit_margin > 20
            else "Business is stable but expenses can be optimized."
            if profit_margin > 10
            else "Low profit margin. Cost control required."
        )

        year_summary = df.groupby("year").sum().reset_index()

        # Build HTML (NO emojis → PDF safe)
        summary_html = f"""
        <h2>Financial Summary</h2>
        <p><b>Total Revenue:</b> Rs. {total_revenue}</p>
        <p><b>Total Expenses:</b> Rs. {total_expenses}</p>
        <p><b>Profit:</b> Rs. {profit}</p>

        <h3>Business Insight</h3>
        <p>{insight}</p>

        <h3>Year-wise Summary</h3>
        <table border="1" cellpadding="8" cellspacing="0">
            <tr>
                <th>Year</th>
                <th>Revenue</th>
                <th>Expenses</th>
                <th>Profit</th>
            </tr>
        """

        for _, row in year_summary.iterrows():
            summary_html += f"""
            <tr>
                <td>{row['year']}</td>
                <td>Rs. {row['revenue']}</td>
                <td>Rs. {row['expenses']}</td>
                <td>Rs. {row['revenue'] - row['expenses']}</td>
            </tr>
            """

        summary_html += "</table>"

        # Save PDF
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_path = os.path.join(REPORT_FOLDER, f"financial_report_{timestamp}.pdf")

        pdfkit.from_string(
            f"""
            <html>
            <head>
                <meta charset="UTF-8">
                <style>
                    body {{ font-family: Arial; }}
                    table {{ border-collapse: collapse; width: 100%; }}
                    th, td {{ border: 1px solid black; padding: 8px; }}
                </style>
            </head>
            <body>
                {summary_html}
            </body>
            </html>
            """,
            pdf_path,
            configuration=config,
        )

        return f"""
        <html>
        <body style="font-family:Arial">
            {summary_html}
            <br><br>
            <a href="/download/{os.path.basename(pdf_path)}">
                <button>Download PDF Report</button>
            </a>
        </body>
        </html>
        """

    return """
    <html>
    <body style="font-family:Arial">
        <h1>Financial Health Dashboard</h1>
        <form method="POST" enctype="multipart/form-data">
            <input type="file" name="file" required>
            <button type="submit">Upload</button>
        </form>
    </body>
    </html>
    """


@app.route("/download/<filename>")
def download(filename):
    return send_file(
        os.path.join(REPORT_FOLDER, filename),
        as_attachment=True
    )


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)





