# Lab 13: Titanic Flask app. Written with help from Claude (AI).
import joblib
import pandas as pd
from flask import Flask, request, render_template_string

app = Flask(__name__)
model = joblib.load("model.pkl")  # complete pipeline: preprocessing + model

NUMBERS = {"Age": (float, 0, 100), "SibSp": (int, 0, 10),
           "Parch": (int, 0, 10), "Fare": (float, 0, 600)}
CHOICES = {"Pclass": ["1", "2", "3"], "Sex": ["female", "male"],
           "Embarked": ["S", "C", "Q"]}
LABELS = {"Pclass": "Passenger class", "Sex": "Sex", "Age": "Age",
          "SibSp": "Siblings / spouses", "Parch": "Parents / children",
          "Fare": "Fare", "Embarked": "Port (S, C, Q)"}

PAGE = """
<!doctype html>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Titanic Survival Predictor</title>
<style>
 * { box-sizing: border-box; }
 body { margin:0; min-height:100vh; display:flex; align-items:center; justify-content:center;
        padding:24px; font-family:"Segoe UI",Arial,sans-serif; color:#0f172a;
        background:linear-gradient(135deg,#0f172a,#0369a1); }
 .card { width:100%; max-width:640px; background:#fff; border-radius:20px; overflow:hidden; }
 h1 { margin:0; padding:24px; text-align:center; background:#f59e0b; font-size:26px; }
 form { display:grid; grid-template-columns:1fr 1fr; gap:16px; padding:28px; }
 label { display:block; font-weight:600; margin-bottom:6px; }
 input, select { width:100%; padding:11px; border:2px solid #cbd5e1; border-radius:10px; }
 button { grid-column:1/-1; padding:14px; border:0; border-radius:10px; cursor:pointer;
          background:#0369a1; color:#fff; font-size:17px; font-weight:700; }
 .box { margin:0 28px 28px; padding:18px; border-radius:12px; text-align:center; font-size:20px; }
 .error { background:#fee2e2; color:#b91c1c; }
 .result { background:#dcfce7; color:#166534; }
</style>
<div class="card">
 <h1>Titanic Survival Predictor</h1>
 <form method="post">
  {% for name, options in choices.items() %}
   <div><label>{{ labels[name] }}</label><select name="{{ name }}">
    {% for o in options %}<option {% if form.get(name) == o %}selected{% endif %}>{{ o }}</option>{% endfor %}
   </select></div>
  {% endfor %}
  {% for name in numbers %}
   <div><label>{{ labels[name] }}</label><input name="{{ name }}" value="{{ form.get(name, '') }}"></div>
  {% endfor %}
  <button>Predict</button>
 </form>
 {% if error %}<div class="box error">{{ error }}</div>{% endif %}
 {% if result %}<div class="box result">{{ result }}<br><small>A model estimate from historical data.</small></div>{% endif %}
</div>
"""


def make_row(form):
    row = {}
    for name, (kind, low, high) in NUMBERS.items():
        try:
            value = kind(form.get(name, ""))
        except ValueError:
            raise ValueError(f"Please enter a valid number for {LABELS[name]}.")
        if not low <= value <= high:
            raise ValueError(f"{LABELS[name]} must be between {low} and {high}.")
        row[name] = value
    for name, options in CHOICES.items():
        if form.get(name) not in options:
            raise ValueError(f"Please choose a valid {LABELS[name]}.")
        row[name] = form[name]
    row["Pclass"] = int(row["Pclass"])
    return pd.DataFrame([row])


@app.route("/", methods=["GET", "POST"])
def home():
    result = error = None
    if request.method == "POST":
        try:
            survived = model.predict(make_row(request.form))[0]
            result = "Prediction: Survived" if survived == 1 else "Prediction: Did not survive"
        except ValueError as e:
            error = str(e)
    return render_template_string(PAGE, numbers=NUMBERS, choices=CHOICES, labels=LABELS,
                                  form=request.form, result=result, error=error)


if __name__ == "__main__":
    app.run(debug=False)
