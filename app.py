import csv
import io
import json
import re
from collections import Counter
from pathlib import Path

from flask import Flask, render_template, request, send_file, flash, redirect, url_for

app = Flask(__name__)
app.secret_key = "replace-this-with-a-random-secret"
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2 MB


def analyze_text(text):
    tokens = re.findall(r"[A-Za-z0-9]+(?:['’][A-Za-z0-9]+)*", text.lower())
    sentence_parts = re.findall(r"[.!?]+(?=\s|$)", text)
    frequencies = Counter(tokens)

    return {
        "characters": len(text),
        "words": len(tokens),
        "sentences": len(sentence_parts),
        "unique_words": len(frequencies),
        "top_words": [
            {"word": word, "count": count}
            for word, count in frequencies.most_common(10)
        ],
        "all_words": dict(frequencies),
    }


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    filename = None
    search_word = None
    search_count = None

    if request.method == "POST":
        uploaded = request.files.get("file")
        if not uploaded or not uploaded.filename:
            flash("Please choose a .txt file.")
            return redirect(url_for("index"))

        if Path(uploaded.filename).suffix.lower() != ".txt":
            flash("Please upload a plain text (.txt) file.")
            return redirect(url_for("index"))

        raw = uploaded.read()
        if not raw:
            flash("That file is empty. Please choose another file.")
            return redirect(url_for("index"))

        try:
            content = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            content = raw.decode("utf-8", errors="replace")

        result = analyze_text(content)
        filename = Path(uploaded.filename).name

    return render_template(
        "index.html",
        result=result,
        filename=filename,
        search_word=search_word,
        search_count=search_count,
    )


@app.route("/search-word", methods=["POST"])
def search_word():
    try:
        result = json.loads(request.form["analysis"])
        filename = request.form.get("filename", "Uploaded document")
        word = request.form.get("word", "").strip()

        if not word:
            search_word = ""
            search_count = None
        else:
            search_word = word
            search_count = result.get("all_words", {}).get(word.lower(), 0)

        return render_template(
            "index.html",
            result=result,
            filename=filename,
            search_word=search_word,
            search_count=search_count,
        )
    except (KeyError, ValueError, TypeError):
        flash("Could not search this document. Please upload it again.")
        return redirect(url_for("index"))


@app.route("/download-csv", methods=["POST"])
def download_csv():
    try:
        data = json.loads(request.form["analysis"])
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Metric", "Value"])
        writer.writerow(["Characters", data.get("characters", 0)])
        writer.writerow(["Words", data.get("words", 0)])
        writer.writerow(["Sentences", data.get("sentences", 0)])
        writer.writerow(["Unique words", data.get("unique_words", 0)])
        writer.writerow([])
        writer.writerow(["Word", "Frequency"])
        for word, count in data.get("all_words", {}).items():
            writer.writerow([word, count])

        memory = io.BytesIO(output.getvalue().encode("utf-8-sig"))
        memory.seek(0)
        return send_file(
            memory,
            mimetype="text/csv",
            as_attachment=True,
            download_name="text_analysis.csv",
        )
    except (KeyError, ValueError, TypeError):
        flash("Could not create the CSV report.")
        return redirect(url_for("index"))


@app.errorhandler(413)
def too_large(_error):
    flash("File is too large. Maximum upload size is 2 MB.")
    return redirect(url_for("index"))


if __name__ == "__main__":
    import os
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
