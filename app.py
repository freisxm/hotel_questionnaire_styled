# -*- coding: utf-8 -*-
from flask import Flask, request, render_template_string, send_file, redirect, url_for, session
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = "mot_de_passe_secret_grimoire"
EXCEL_FILE = "reponses_hotels.xlsx"
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

QUESTIONS = [
    ("Indiquez votre nom et prénom", "text"),
    ("Quel est le nom de l'hôtel à valoriser ?", "text"),
    ("Est-ce qu'une société est à valoriser ou il existe une OpCo et une PropCo ?",
     ["Une seule société à valoriser", "OpCo", "PropCo", "Les deux (OpCo & PropCo)"]),
    ("Si OpCo et PropCo, quelle société souhaitez-vous valoriser ? mettez NA si non applicable", "text"),
    ("Quel est le classement de l'hôtel (nombre d'étoiles) ?", ["1", "2", "3", "4", "5"]),
    ("Quelle est la forme de la société à valoriser ?", ["SARL", "SAS", "SA", "EURL", "SNC", "SCI", "SASU", "Autre"]),
    ("Quel est le numéro SIREN de la société à valoriser ?", "text"),
    ("Quel est son code postal ?", "text"),
    ("De combien de chambres dispose l'hôtel ?", "number"),
    ("Dans quelle zone se situe l'hôtel ?", ["Paris", "Ile de France", "Métropole", "Alpin", "Balnéaire", "Ville secondaire", "Autre"]),
    ("Quelle est la catégorie de l'hôtel ?", ["Économique", "Milieu de Gamme", "Haut de Gamme", "Luxe"]),
    ("L'hôtel est-il sous contrat de franchise, gestion ou affiliation ?", ["Aucun", "Franchise", "Gestion", "Affiliation"]),
    ("Si oui, avec quelle marque/groupe ? Si aucun mettez NA", "text"),
    ("Quel est le capital de la société à valoriser ?", "text"),
    ("De combien de droits sociaux est composé ce capital ?", "number"),
    ("Combien de droits sociaux sont à céder ?", "number"),
    ("L'hôtel possède-t-il un restaurant exploité à l'intérieur ?", ["Oui", "Non"]),
    ("Quelle est l'année de la dernière rénovation ?", "number")
]

def save_to_excel(data: dict):
    df_new = pd.DataFrame([data])
    if os.path.exists(EXCEL_FILE):
        df_existing = pd.read_excel(EXCEL_FILE)
        df_all = pd.concat([df_existing, df_new], ignore_index=True)
    else:
        df_all = df_new
    df_all.to_excel(EXCEL_FILE, index=False)

HTML_FORM = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Questionnaire Hôtel</title>
    <style>
        body {
            background-color: #f7fafc;
            font-family: 'Segoe UI', Roboto, sans-serif;
            color: #2d3748;
            margin: 0;
            padding: 0;
            display: flex;
            justify-content: center;
            align-items: flex-start;
            min-height: 100vh;
        }
        .container {
            background: white;
            margin-top: 40px;
            border-radius: 12px;
            padding: 40px;
            max-width: 600px;
            width: 90%;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        }
        h1 {
            color: #2b6cb0;
            text-align: center;
            margin-bottom: 25px;
        }
        label {
            display: block;
            font-weight: 600;
            margin-top: 12px;
        }
        input, select {
            width: 100%;
            padding: 10px;
            margin-top: 6px;
            border-radius: 8px;
            border: 1px solid #cbd5e0;
            font-size: 15px;
            outline: none;
        }
        input:focus, select:focus {
            border-color: #2b6cb0;
            box-shadow: 0 0 4px rgba(66, 153, 225, 0.5);
        }
        button {
            margin-top: 20px;
            background-color: #2b6cb0;
            color: white;
            padding: 12px 20px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            width: 100%;
        }
        button:hover {
            background-color: #2c5282;
        }
        .footer {
            text-align: center;
            margin-top: 20px;
        }
        .footer a {
            color: #2b6cb0;
            text-decoration: none;
            font-weight: 600;
        }
        .footer a:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Questionnaire Hôtelier</h1>
        <form method="POST" action="/submit">
            {% for q in questions %}
                <label>{{ loop.index }}. {{ q[0] }}</label>
                {% if q[1] == 'text' %}
                    <input type="text" name="{{ loop.index0 }}" required>
                {% elif q[1] == 'number' %}
                    <input type="number" name="{{ loop.index0 }}" required>
                {% else %}
                    <select name="{{ loop.index0 }}" required>
                        {% for opt in q[1] %}
                            <option value="{{ opt }}">{{ opt }}</option>
                        {% endfor %}
                    </select>
                {% endif %}
            {% endfor %}
            <button type="submit">Envoyer les réponses</button>
        </form>
        <div class="footer">
            <a href="/admin">Espace administrateur</a>
        </div>
    </div>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_FORM, questions=QUESTIONS)

@app.route("/submit", methods=["POST"])
def submit():
    responses = {QUESTIONS[i][0]: request.form[str(i)] for i in range(len(QUESTIONS))}
    save_to_excel(responses)
    return "<h2 style='text-align:center;'>✅ Merci pour vos réponses !</h2><div style='text-align:center;'><a href='/'>Retour au questionnaire</a></div>"

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("download"))
        return "<h3 style='color:red;'>❌ Mot de passe incorrect</h3><a href='/admin'>Réessayer</a>"
    return """<form method='POST' style='max-width:300px;margin:100px auto;text-align:center;'>
                <h2>Espace administrateur</h2>
                <input type='password' name='password' placeholder='Mot de passe' style='padding:10px;width:100%;margin-bottom:10px;'>
                <button type='submit' style='padding:10px;width:100%;background:#2b6cb0;color:white;border:none;border-radius:5px;'>Connexion</button>
              </form>"""

@app.route("/download")
def download():
    if not session.get("admin"):
        return redirect("/admin")
    if os.path.exists(EXCEL_FILE):
        return send_file(EXCEL_FILE, as_attachment=True)
    return "<h3>Aucune donnée disponible</h3>"

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)
