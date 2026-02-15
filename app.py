from flask import Flask, render_template, request, redirect, url_for, session
import os
import json
from werkzeug.utils import secure_filename
import numpy as np
from PIL import Image

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-this'  # Change this to a random secret key
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max file size

# Create uploads folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# Model accuracy data from your research
MODEL_ACCURACIES = {
    'avgpool_vgg16': 0.80,
    'vgg16': 0.71,
    'resnet50': 0.45,
    'xgboost': 0.40,
    'alexnet': 0.39,
    'svm': 0.39,
    'knn': 0.38
}

MODEL_NAMES = {
    'avgpool_vgg16': 'AvgPool VGG-16',
    'vgg16': 'VGG-16',
    'resnet50': 'Resnet-50',
    'xgboost': 'XGBoost',
    'alexnet': 'Alexnet',
    'svm': 'SVM',
    'knn': 'KNN'
}


def load_model(model_name):
    """
    Load your trained model here
    Replace this with your actual model loading code
    """
    # For now, returning None as placeholder
    return None


def preprocess_image(image_path, model_name):
    """
    Preprocess the image for your model
    Replace this with your actual preprocessing code
    """
    return None


def predict_with_model(model, preprocessed_image, model_name):
    """
    Make prediction using your model
    Replace this with your actual prediction code
    """
    import random
    results = ['ht1', 'ht2', 'nt', 'pt']
    result = random.choice(results)
    confidence = MODEL_ACCURACIES[model_name]

    return result, confidence


# ---------------- Language selection routes ---------------- #

@app.route("/choose-language")
def choose_language():
    """
    Page where user chooses UI language.
    """
    return render_template("choose_language.html")


@app.route("/set_language", methods=["POST"])
def set_language():
    """
    Store selected language in session and go to upload page.
    """
    data = request.get_json(silent=True) or {}
    lang = data.get("language", "en")
    session["language"] = lang
    return redirect(url_for("upload"))


# ---------------- Existing routes ---------------- #

@app.route('/')
def index():
    """
    Landing page with animated welcome screen and language selection
    This is your beautiful animated homepage
    """
    # You can access selected language if needed
    lang = session.get("language", "en")
    return render_template('index.html', lang=lang)


@app.route('/upload')
def upload():
    """
    Upload page where users select PPG image and model
    """
    lang = session.get("language", "en")
    return render_template('upload.html', lang=lang)


@app.route('/predict', methods=['POST'])
def predict():
    """
    Handle prediction request
    Processes uploaded image and returns prediction
    """
    # Check if file was uploaded
    if 'file' not in request.files:
        print("No file in request")
        return redirect(url_for('upload'))

    file = request.files['file']

    # Check if file is selected
    if file.filename == '':
        print("No file selected")
        return redirect(url_for('upload'))

    # Check if file is allowed
    if not allowed_file(file.filename):
        print(f"File type not allowed: {file.filename}")
        return redirect(url_for('upload'))

    # Get selected model
    model_key = request.form.get('model', 'avgpool_vgg16')
    model_name = MODEL_NAMES.get(model_key, 'AvgPool VGG-16')

    print(f"Processing prediction with model: {model_name}")

    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        print(f"File saved to: {filepath}")

        # Load model (replace with your actual model loading)
        model = load_model(model_key)

        # Preprocess image
        preprocessed_image = preprocess_image(filepath, model_key)

        # Make prediction
        result, confidence = predict_with_model(model, preprocessed_image, model_key)
        print(f"Prediction result: {result}, confidence: {confidence}")

        # Prepare all models data for comparison
        all_models = {
            MODEL_NAMES[k]: v for k, v in MODEL_ACCURACIES.items()
        }

        # Store prediction data in session
        session['predictionData'] = {
            'model': model_name,
            'result': result,
            'confidence': float(confidence),  # Ensure it's a JSON-serializable float
            'allModels': all_models
        }

        print("Prediction data stored in session successfully")
        return redirect(url_for('result'))

    except Exception as e:
        print(f"Error during prediction: {e}")
        import traceback
        traceback.print_exc()
        # In production, you might want to show an error page
        return redirect(url_for('upload'))


@app.route('/result')
def result():
    """
    Result page showing prediction with charts and analysis
    """
    # Get prediction data from session
    prediction_data = session.get('predictionData', None)

    if not prediction_data:
        print("No prediction data in session, redirecting to upload")
        # If no prediction data, redirect to upload page
        return redirect(url_for('upload'))

    lang = session.get("language", "en")
    print(f"Rendering result page with data: {prediction_data}")
    # Pass prediction_data and lang to template context
    return render_template('result.html', prediction_data=prediction_data, lang=lang)


@app.route('/api/prediction-data')
def get_prediction_data():
    """
    API endpoint to get prediction data as JSON
    Used by result.html JavaScript to display data
    """
    prediction_data = session.get('predictionData', {})
    return json.dumps(prediction_data)


# Error handlers
@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error"""
    return 'File is too large. Maximum size is 5MB.', 413


@app.errorhandler(404)
def page_not_found(error):
    """Handle 404 error - redirect to home"""
    return redirect(url_for('index'))


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 error"""
    print(f"Internal server error: {error}")
    import traceback
    traceback.print_exc()
    return 'An internal error occurred. Please try again.', 500


if __name__ == '__main__':
    # Run the application
    # Set debug=True for development, False for production
    app.run(debug=True, host='0.0.0.0', port=5000)
