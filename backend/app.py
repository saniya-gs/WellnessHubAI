from flask import Flask, request, jsonify, session
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import json
import os
import uuid
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import sys
import pickle

# Add the ml directory to the path to import our models
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'ml'))

# Import our integrated models
from disease_prediction_integration import DiseasePredictionIntegration
from mental_health_integration import MentalHealthIntegration
from fitness_integration import FitnessIntegration

app = Flask(__name__)
app.secret_key = 'health_platform_secret_key_2024'
CORS(app)

# Initialize the ML models
disease_predictor = DiseasePredictionIntegration()
mental_health_assessor = MentalHealthIntegration()
fitness_recommender = FitnessIntegration()

# Database connection
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'health.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# Initialize database
def init_db():
    try:
        # ✅ Corrected schema path (database folder inside backend)
        schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database', 'schema.sql')

        if not os.path.exists(schema_path):
            raise FileNotFoundError(f"Schema file not found at: {schema_path}")

        with open(schema_path, 'r', encoding='utf-8') as f:
            schema = f.read()

        # Ensure CREATE TABLE only if not exists
        schema = schema.replace("CREATE TABLE ", "CREATE TABLE IF NOT EXISTS ")

        conn = get_db_connection()
        conn.executescript(schema)
        conn.commit()
        conn.close()

        print(f"✅ Database initialized successfully at {DB_PATH}")
    except Exception as e:
        print("❌ Error initializing database:", e)


# ------------------- User Authentication ------------------- #
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not username or not email or not password:
        return jsonify({'error': 'Missing required fields'}), 400

    conn = get_db_connection()
    existing_user = conn.execute('SELECT id FROM users WHERE username = ? OR email = ?', 
                                (username, email)).fetchone()
    if existing_user:
        conn.close()
        return jsonify({'error': 'User already exists'}), 400

    password_hash = generate_password_hash(password)
    conn.execute('INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                (username, email, password_hash))
    conn.commit()
    conn.close()
    return jsonify({'message': 'User created successfully'}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()

    if user and check_password_hash(user['password_hash'], password):
        session_token = str(uuid.uuid4())
        session['user_id'] = user['id']
        session['session_token'] = session_token

        conn = get_db_connection()
        expires_at = datetime.now() + timedelta(hours=24)
        conn.execute('INSERT INTO user_sessions (user_id, session_token, expires_at) VALUES (?, ?, ?)',
                     (user['id'], session_token, expires_at))
        conn.commit()
        conn.close()

        return jsonify({'message': 'Login successful', 'session_token': session_token})
    else:
        return jsonify({'error': 'Invalid credentials'}), 401

# ------------------- Disease Prediction ------------------- #
@app.route('/api/health/predict-disease', methods=['POST'])
def predict_disease():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    data = request.get_json()
    user_id = session['user_id']

    conn = get_db_connection()
    conn.execute('''INSERT INTO physical_health_inputs 
                    (user_id, age, gender, height, weight, blood_pressure_systolic, 
                     blood_pressure_diastolic, cholesterol_level, blood_sugar_level, 
                     symptoms, family_history, lifestyle_factors) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                 (user_id, data.get('age'), data.get('gender'), data.get('height'),
                  data.get('weight'), data.get('bp_systolic'), data.get('bp_diastolic'),
                  data.get('cholesterol'), data.get('blood_sugar'), data.get('symptoms'),
                  data.get('family_history'), data.get('lifestyle_factors')))
    health_input_id = conn.lastrowid

    try:
        symptoms_input = data.get('symptoms', '')
        prediction_result = disease_predictor.predict_disease_with_recommendations(symptoms_input)

        if 'error' in prediction_result:
            conn.close()
            return jsonify({'error': prediction_result['error']}), 400

        conn.execute('''INSERT INTO disease_predictions 
                        (user_id, health_input_id, predicted_diseases, risk_level, 
                         confidence_score, recommendations) 
                        VALUES (?, ?, ?, ?, ?, ?)''',
                     (user_id, health_input_id, prediction_result['predicted_disease'],
                      'medium', 0.75, json.dumps(prediction_result)))
        conn.commit()
        return jsonify(prediction_result)

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

# ------------------- Mental Health ------------------- #
@app.route('/api/mental-health/questions', methods=['GET'])
def get_mental_health_questions():
    questions = mental_health_assessor.get_assessment_questions()
    return jsonify(questions)

@app.route('/api/mental-health/submit-quiz', methods=['POST'])
def submit_mental_health_quiz():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    data = request.get_json()
    user_id = session['user_id']
    responses = data.get('responses', [])

    total_score, category_scores = mental_health_assessor.calculate_mental_health_score(responses)
    assessment_result = mental_health_assessor.get_mental_health_recommendations(total_score, category_scores)

    conn = get_db_connection()
    for response in responses:
        question_id = response['question_id']
        answer = response['answer']
        score = response.get('score', 0)
        conn.execute('''INSERT INTO mental_health_responses 
                        (user_id, question_id, answer, score) 
                        VALUES (?, ?, ?, ?)''',
                     (user_id, question_id, answer, score))

    conn.execute('''INSERT INTO mental_health_assessments 
                    (user_id, total_score, assessment_type, risk_level, recommendations) 
                    VALUES (?, ?, ?, ?, ?)''',
                 (user_id, total_score, 'general', assessment_result['risk_level'], 
                  json.dumps(assessment_result['recommendations'])))
    conn.commit()
    conn.close()

    return jsonify(assessment_result)

@app.route('/api/mental-health/analyze-text', methods=['POST'])
def analyze_text_sentiment():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    data = request.get_json()
    text = data.get('text', '')

    sentiment_result = mental_health_assessor.analyze_text_sentiment(text)
    return jsonify(sentiment_result)

# ------------------- Fitness ------------------- #
@app.route('/api/fitness/profile', methods=['POST'])
def create_fitness_profile():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    data = request.get_json()
    user_id = session['user_id']

    conn = get_db_connection()
    conn.execute('''INSERT INTO fitness_profiles 
                    (user_id, age, gender, height, weight, activity_level, 
                     fitness_goals, medical_conditions, dietary_restrictions) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                 (user_id, data.get('age'), data.get('gender'), data.get('height'),
                  data.get('weight'), data.get('activity_level'), data.get('fitness_goals'),
                  data.get('medical_conditions'), data.get('dietary_restrictions')))
    profile_id = conn.lastrowid
    conn.commit()
    conn.close()
    return jsonify({'profile_id': profile_id, 'message': 'Fitness profile created'})

@app.route('/api/fitness/recommendations', methods=['POST'])
def get_fitness_recommendations():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    data = request.get_json()
    user_id = session['user_id']

    fitness_recommendations = fitness_recommender.get_fitness_recommendations(data)

    conn = get_db_connection()
    conn.execute('''INSERT INTO diet_plans 
                    (user_id, fitness_profile_id, plan_name, plan_type, 
                     daily_calories, macronutrients, meal_plan, duration_weeks) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                 (user_id, data.get('profile_id'), 'Personalized Diet Plan', 'Balanced',
                  fitness_recommendations['diet_plan']['daily_calories'], 
                  json.dumps(fitness_recommendations['diet_plan']['macronutrients']),
                  json.dumps(fitness_recommendations['diet_plan']['meal_plan']), 4))

    conn.execute('''INSERT INTO exercise_routines 
                    (user_id, fitness_profile_id, routine_name, routine_type, 
                     exercises, duration_minutes, difficulty_level, frequency_per_week) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                 (user_id, data.get('profile_id'), 'Personalized Exercise Routine', 'Mixed',
                  json.dumps(fitness_recommendations['exercise_plan']['exercises']), 
                  fitness_recommendations['exercise_plan']['duration_minutes'],
                  fitness_recommendations['exercise_plan']['intensity'], 
                  fitness_recommendations['exercise_plan']['frequency_per_week']))
    conn.commit()
    conn.close()
    return jsonify(fitness_recommendations)

# ------------------- Run App ------------------- #
if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
