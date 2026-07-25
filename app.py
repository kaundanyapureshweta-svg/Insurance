import pickle
import numpy as np
from flask import Flask, render_template_string, request

app = Flask(__name__)

# Load the trained model
with open("insurance.pkl", "rb") as f:
    model = pickle.load(f)

# HTML + CSS with Glassmorphism UI & Animations
HTML_LAYOUT = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Insurance Cost Predictor</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }

        body {
            min-height: 100vh;
            background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #311042 100%);
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
            color: #ffffff;
            overflow-x: hidden;
        }

        /* Animated floating background circles */
        .circle {
            position: absolute;
            border-radius: 50%;
            background: linear-gradient(45deg, #6366f1, #a855f7);
            filter: blur(80px);
            opacity: 0.4;
            animation: float 10s infinite alternate ease-in-out;
            z-index: 0;
        }
        .circle-1 { width: 300px; height: 300px; top: 10%; left: 15%; }
        .circle-2 { width: 350px; height: 350px; bottom: 10%; right: 15%; animation-delay: -5s; }

        @keyframes float {
            0% { transform: translateY(0px) scale(1); }
            100% { transform: translateY(-40px) scale(1.1); }
        }

        /* Container Card */
        .container {
            position: relative;
            z-index: 1;
            width: 100%;
            max-width: 600px;
            background: rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.15);
            border-radius: 24px;
            padding: 40px;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
            animation: fadeIn 0.8s ease-out;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }

        h2 {
            text-align: center;
            margin-bottom: 25px;
            font-size: 28px;
            font-weight: 700;
            background: linear-gradient(90deg, #38bdf8, #c084fc);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .form-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }

        @media(max-width: 500px) {
            .form-grid { grid-template-columns: 1fr; }
        }

        .form-group {
            display: flex;
            flex-direction: column;
            gap: 8px;
        }

        label {
            font-size: 14px;
            color: #cbd5e1;
            font-weight: 500;
        }

        input, select {
            width: 100%;
            padding: 12px 16px;
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 12px;
            color: #ffffff;
            font-size: 15px;
            outline: none;
            transition: all 0.3s ease;
        }

        select option {
            background-color: #1e1b4b;
            color: #ffffff;
        }

        input:focus, select:focus {
            border-color: #38bdf8;
            box-shadow: 0 0 12px rgba(56, 189, 248, 0.4);
            background: rgba(255, 255, 255, 0.12);
        }

        .full-width {
            grid-column: 1 / -1;
        }

        /* Pulsing Submit Button */
        button {
            width: 100%;
            padding: 15px;
            border: none;
            border-radius: 12px;
            background: linear-gradient(90deg, #0284c7, #9333ea);
            color: #ffffff;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(147, 51, 234, 0.3);
            margin-top: 10px;
        }

        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(147, 51, 234, 0.5);
            background: linear-gradient(90deg, #0369a1, #7e22ce);
        }

        /* Result Animation */
        .result-box {
            margin-top: 25px;
            padding: 20px;
            background: rgba(16, 185, 129, 0.15);
            border: 1px solid rgba(16, 185, 129, 0.4);
            border-radius: 16px;
            text-align: center;
            animation: pulse 1.2s infinite alternate ease-in-out;
        }

        .result-box h3 {
            font-size: 16px;
            color: #6ee7b7;
            margin-bottom: 5px;
        }

        .result-box .price {
            font-size: 32px;
            font-weight: 800;
            color: #34d399;
        }

        @keyframes pulse {
            0% { transform: scale(0.99); box-shadow: 0 0 10px rgba(52, 211, 153, 0.2); }
            100% { transform: scale(1.02); box-shadow: 0 0 25px rgba(52, 211, 153, 0.5); }
        }
    </style>
</head>
<body>

    <div class="circle circle-1"></div>
    <div class="circle circle-2"></div>

    <div class="container">
        <h2>Medical Insurance Estimator</h2>
        
        <form method="POST" action="/predict">
            <div class="form-grid">
                <div class="form-group">
                    <label for="age">Age</label>
                    <input type="number" id="age" name="age" min="18" max="100" placeholder="e.g. 30" required>
                </div>

                <div class="form-group">
                    <label for="sex">Gender</label>
                    <select id="sex" name="sex" required>
                        <option value="1">Male</option>
                        <option value="0">Female</option>
                    </select>
                </div>

                <div class="form-group">
                    <label for="bmi">BMI</label>
                    <input type="number" step="0.1" id="bmi" name="bmi" placeholder="e.g. 25.4" required>
                </div>

                <div class="form-group">
                    <label for="children">Children</label>
                    <input type="number" id="children" name="children" min="0" max="10" placeholder="e.g. 2" required>
                </div>

                <div class="form-group">
                    <label for="smoker">Smoker</label>
                    <select id="smoker" name="smoker" required>
                        <option value="0">No</option>
                        <option value="1">Yes</option>
                    </select>
                </div>

                <div class="form-group">
                    <label for="region">Region</label>
                    <select id="region" name="region" required>
                        <option value="0">Northeast</option>
                        <option value="1">Northwest</option>
                        <option value="2">Southeast</option>
                        <option value="3">Southwest</option>
                    </select>
                </div>

                <div class="full-width">
                    <button type="submit">Calculate Estimated Premium</button>
                </div>
            </div>
        </form>

        {% if prediction %}
        <div class="result-box">
            <h3>Estimated Annual Cost</h3>
            <div class="price">${{ prediction }}</div>
        </div>
        {% endif %}
    </div>

</body>
</html>
"""

@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML_LAYOUT)

@app.route("/predict", methods=["POST"])
def predict():
    try:
        # Extract features matching model order: age, sex, bmi, children, smoker, region
        age = float(request.form["age"])
        sex = float(request.form["sex"])
        bmi = float(request.form["bmi"])
        children = float(request.form["children"])
        smoker = float(request.form["smoker"])
        region = float(request.form["region"])

        features = np.array([[age, sex, bmi, children, smoker, region]])
        prediction = model.predict(features)[0]
        
        formatted_prediction = f"{prediction:,.2f}"
        return render_template_string(HTML_LAYOUT, prediction=formatted_prediction)
    except Exception as e:
        return render_template_string(HTML_LAYOUT, prediction="Error in processing request")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
