# 🌱 KrishiSense: AI Crop Advisor for Farmers

KrishiSense helps farmers with two of their biggest decisions:

1. **What to sow.** The user enters soil nutrients and weather readings, and a trained Random Forest model suggests the three best-suited crops out of 22, with a confidence score, growing tips and plain-language soil advice.
2. **What is wrong with a plant.** The user uploads a photo of a leaf, and a Convolutional Neural Network (CNN) identifies the plant disease (or confirms the leaf is healthy) across 38 classes and 14 crops.

Built with **Django**, **scikit-learn**, **TensorFlow / Keras** and a responsive, mobile-friendly interface.

**Live demo:** https://krishisense-dxe8.onrender.com

<!-- Add screenshots to a /screenshots folder and uncomment:
![Home](screenshots/home.png)
![Crop result](screenshots/result.png)
![Disease result](screenshots/disease.png)
-->

---

## Features

**Accounts**
- Sign up, log in and log out
- Change password (secure Django authentication)
- Show/hide password eye icon on every password field

**Crop prediction**
- Seven inputs with linked sliders and number boxes: N, P, K, temperature, humidity, pH and rainfall
- One-tap example fields (wet paddy land, dry pulse land, warm and humid, cool hill orchard)
- Input validation within the ranges the model was trained on
- Top 3 crops with confidence percentages

**Crop disease detection**
- Upload a leaf photo from a phone or computer
- Detects 38 classes: 26 diseases plus healthy leaves for 14 crops
- Shows the crop, the disease name and a confidence score
- Crop list on the page is built from the model's own class labels
- Available to logged-in users

**Extra information for farmers**
- Season, duration and water need for each recommended crop, plus a practical growing tip
- Soil notes: acidic or alkaline soil, low N/P/K, heavy rain, high humidity and heat stress
- Searchable crop guide for all 22 crops, filterable by season and water need
- Crop names in English and Hindi
- Prediction history per user, with delete
- Responsive layout for desktop and mobile, with an advisory warning in the footer

---

## Tech stack

| Layer | Tools |
|---|---|
| Backend | Python, Django, Gunicorn, WhiteNoise |
| Crop recommendation | scikit-learn (RandomForestClassifier, 200 trees), NumPy, pandas |
| Disease detection | TensorFlow / Keras (CNN), TensorFlow Lite for serving, Pillow |
| Database | SQLite (local), PostgreSQL recommended in production |
| Frontend | HTML, CSS, vanilla JavaScript |
| Hosting | Render |

---

## How the models work

### 1. Crop recommendation (Random Forest)

The model (`advisor/ml/Crop_recommender_Rf.pkl`) is a Random Forest classifier trained on seven features:

| Feature | Meaning | Training range used in the form |
|---|---|---|
| N | Nitrogen in soil | 0 – 140 |
| P | Phosphorus in soil | 5 – 145 |
| K | Potassium in soil | 5 – 205 |
| temperature | °C | 8 – 44 |
| humidity | % | 14 – 100 |
| ph | Soil pH | 3.5 – 9.9 |
| rainfall | mm | 20 – 300 |

It predicts one of 22 crops: apple, banana, blackgram, chickpea, coconut, coffee, cotton, grapes, jute, kidneybeans, lentil, maize, mango, mothbeans, mungbean, muskmelon, orange, papaya, pigeonpeas, pomegranate, rice and watermelon.

The app calls `predict_proba` and shows the three most probable crops. A low top percentage means several crops suit the field about equally well.

> **Dataset:** _add the source of your training data and your model's accuracy here._

### 2. Crop disease detection (CNN)

The disease model is a Convolutional Neural Network built from scratch with Keras and trained on leaf images resized to **128 × 128 RGB**.

**Architecture (summary)**
- Five blocks of two `Conv2D` layers (ReLU, `same` padding) followed by `MaxPool2D`, with filters increasing from 32 upward
- `Flatten` → `Dense(1024, relu)` → `Dense(38, softmax)`
- Optimizer: Adam · Loss: categorical cross-entropy · Metric: accuracy
- Trained for 10 epochs

**Classes:** 38 classes across 14 crops: apple, blueberry, cherry, corn (maize), grape, orange, peach, bell pepper, potato, raspberry, soybean, squash, strawberry and tomato. Each crop has a *healthy* class and one or more disease classes (for example apple scab, potato early blight, tomato late blight).

**Accuracy:** about **98%** 
**Serving:** the trained `.keras` model is converted to **TensorFlow Lite** for the website. This uses far less memory than full TensorFlow, which matters on small hosting plans. Class names are stored in `class_names.json`, so the page loads without loading the model.

> **Dataset:** https://www.kaggle.com/datasets/vipoooool/new-plant-diseases-dataset

**Limitations:** the training images were taken on plain backgrounds under good lighting. Real field photos with soil, shadows or several leaves may give lower accuracy. Photograph a single leaf, close up, in daylight.

---

## Getting started

**Requirements:** Python 3.10 or newer.

```bash
# 1. Clone
git clone https://github.com/<your-username>/KrishiSense.git
cd KrishiSense

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create the database
python manage.py migrate

# 5. Run
python manage.py runserver
```

Open http://127.0.0.1:8000, create an account, then click **Find my crop** or open **Disease check** and upload a leaf photo.

> The crop model was saved with **scikit-learn 1.6.1**, so that version is pinned in `requirements.txt`. Other versions may load it with a warning or fail.

**Optional:** `python manage.py createsuperuser` gives you access to the admin panel at `/admin/`.

### Converting the disease model to TensorFlow Lite

Run this once on your computer after training:

```python
import json
import tensorflow as tf

model = tf.keras.models.load_model("trained_plant_disease_model.keras")
converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
open("advisor/ml/plant_disease.tflite", "wb").write(converter.convert())

# Save the class names in training order
json.dump(training_set.class_names, open("advisor/ml/class_names.json", "w"))
```

---

## Project structure

```
KrishiSense/
├── manage.py
├── requirements.txt
├── cropsite/                 # Django project settings and root URLs
└── advisor/                  # Main app
    ├── ml/
    │   ├── Crop_recommender_Rf.pkl   # Crop recommendation model
    │   ├── plant_disease.tflite      # Disease detection model (TFLite)
    │   └── class_names.json          # 38 disease class labels
    ├── ml.py                 # Loads the crop model, predicts, builds soil notes
    ├── disease.py            # Loads the disease model and predicts from an image
    ├── disease_views.py      # Disease check page and upload handling
    ├── crop_data.py          # Season, water need, tips and Hindi names
    ├── forms.py              # Login, sign-up, password and prediction forms
    ├── models.py             # Prediction history
    ├── views.py
    ├── urls.py
    ├── templates/advisor/    # HTML pages
    └── static/advisor/       # CSS, JavaScript, logo, crop images
```

### Using real crop photos
Add images named after the model's labels (`rice.jpg`, `mango.jpg`, …) to `advisor/static/advisor/img/crops/`. They automatically replace the emoji icons. File names are case-sensitive on Linux servers, so use lowercase names exactly as listed.

---

## Deployment

The live demo runs on **Render** with Gunicorn.
- **Current status:** disease detection is limited on the live demo because of free hosting limits. Upgrading to a paid instance with more RAM (or using TensorFlow Lite) is planned.

Set these environment variables:

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | A long random secret string |
| `DJANGO_DEBUG` | `0` in production |
| `DJANGO_ALLOWED_HOSTS` | Your domain, comma-separated |

Also add `STATIC_ROOT = BASE_DIR / "staticfiles"` to `settings.py` and run `python manage.py collectstatic`.

**Notes for small servers (such as Render's free plan, 512 MB RAM)**
- Serve the disease model with TensorFlow Lite, not full TensorFlow. Importing full TensorFlow can exceed the memory limit and time out the request.
- Load the model only when an image is uploaded, and read class names from `class_names.json`.
- Start command: `gunicorn cropsite.wsgi:application --timeout 120`
- Render's disk is reset on each deploy, so SQLite data (user accounts and history) is lost. Use Render PostgreSQL to keep it.

---

## Disclaimer

KrishiSense gives **guidance only**. Crop suggestions are not a guarantee of yield, and disease results are not a confirmed diagnosis. Confirm with a local soil test, a plant health expert, or your nearest Krishi Vigyan Kendra (KVK) or agriculture officer before sowing or spraying any pesticide.

The crop model file is a Python pickle. Only load pickle files you created or fully trust.

---

## Future improvements

- Treatment and prevention advice for each detected disease
- Transfer learning (MobileNetV2 / EfficientNet) for better accuracy on real field photos
- Full Hindi and regional-language interface
- Live weather and rainfall lookup by location
- PDF export of results
- Fertiliser quantity suggestions
- Move the live demo to a paid hosting plan with more memory, so disease detection works online (currently limited by free hosting due to budget constraints)
- Serve the disease model with TensorFlow Lite to reduce memory use on low-cost servers
---

## Author

**Gaurav Ahirrao**:  
