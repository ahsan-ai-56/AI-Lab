# Lab 12: Flask app for the Lab 11 model. Generated with Claude (AI).
import joblib
import pandas as pd
from flask import Flask, request, render_template_string

app = Flask(__name__)
model = joblib.load("model.pkl")  # loaded once, no retraining

NUMBERS = {"age": (int, 18, 64), "bmi": (float, 15, 55), "children": (int, 0, 5)}
CHOICES = {"sex": ["female", "male"], "smoker": ["no", "yes"],
           "region": ["northeast", "northwest", "southeast", "southwest"]}

PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Insurance Cost Predictor</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; min-height: 100vh; display: flex; align-items: center; justify-content: center;
         padding: 24px; font-family: "Segoe UI", Arial, sans-serif; color: #1f2544;
         background: linear-gradient(135deg, #4f46e5, #06b6d4); }
  .card { width: 100%; max-width: 640px; background: #fff; border-radius: 20px; overflow: hidden;
          box-shadow: 0 20px 50px rgba(0,0,0,.25); }
  header { background: #1f2544; color: #fff; text-align: center; padding: 26px; }
  header h1 { margin: 0 0 6px; font-size: 28px; }
  header p { margin: 0; color: #a5f3fc; }
  form { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; padding: 28px; }
  label { display: block; font-weight: 600; text-transform: capitalize; margin-bottom: 6px; }
  input, select { width: 100%; padding: 11px; font-size: 15px; border: 2px solid #e0e7ff;
                  border-radius: 10px; background: #f8faff; color: #1f2544; }
  input:focus, select:focus { outline: none; border-color: #4f46e5; }
  button { grid-column: 1 / -1; padding: 14px; font-size: 17px; font-weight: 700; color: #fff;
           border: 0; border-radius: 10px; cursor: pointer;
           background: linear-gradient(90deg, #4f46e5, #06b6d4); }
  button:hover { filter: brightness(1.1); }
  .box { margin: 0 28px 28px; padding: 18px; border-radius: 12px; text-align: center; }
  .error { background: #fee2e2; color: #b91c1c; }
  .result { background: #dcfce7; color: #166534; }
  .result strong { display: block; font-size: 34px; margin: 6px 0; }
  @media (max-width: 500px) { form { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<div class="card">
  <header>
    <h1>Insurance Cost Predictor</h1>
    <p>Enter the details to get an estimate</p>
  </header>
  <form method="post">
    {% for name, rule in numbers.items() %}
      <div>
        <label for="{{ name }}">{{ name }} ({{ rule[1] }}-{{ rule[2] }})</label>
        <input id="{{ name }}" name="{{ name }}" value="{{ form.get(name, '') }}">
      </div>
    {% endfor %}
    {% for name, options in choices.items() %}
      <div>
        <label for="{{ name }}">{{ name }}</label>
        <select id="{{ name }}" name="{{ name }}">
          {% for o in options %}
            <option {% if form.get(name) == o %}selected{% endif %}>{{ o }}</option>
          {% endfor %}
        </select>
      </div>
    {% endfor %}
    <button>Predict</button>
  </form>
  {% if error %}<div class="box error">{{ error }}</div>{% endif %}
  {% if result %}<div class="box result">Estimated charges<strong>{{ result }}</strong>
    This is a model estimate, not a guaranteed cost.</div>{% endif %}
</div>
</body>
</html>
"""


def make_row(form):
    """Check the form values and build one row in the model's column order."""
    values = {}
    for name, (kind, low, high) in NUMBERS.items():
        try:
            value = kind(form.get(name, ""))
        except ValueError:
            kind_name = "whole number" if kind is int else "number"
            raise ValueError(f"{name} must be a {kind_name}.")
        if not low <= value <= high:
            raise ValueError(f"{name} must be between {low} and {high}.")
        values[name] = value
    for name, options in CHOICES.items():
        if form.get(name) not in options:
            raise ValueError(f"Please choose a valid {name}.")
        for option in options:
            values[f"{name}_{option}"] = int(form[name] == option)
    return pd.DataFrame([values])[list(model.feature_names_in_)]


@app.route("/", methods=["GET", "POST"])
def home():
    result = error = None
    if request.method == "POST":
        try:
            result = f"{model.predict(make_row(request.form))[0]:,.2f}"
        except ValueError as e:
            error = str(e)
    return render_template_string(PAGE, numbers=NUMBERS, choices=CHOICES,
                                  form=request.form, result=result, error=error)


if __name__ == "__main__":
    app.run(debug=False)
