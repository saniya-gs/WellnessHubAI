import numpy as np
import pandas as pd
import pickle
import os

class DiseasePredictionIntegration:
    def __init__(self):
        try:
            BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # path to this script (/ml)

            # Load datasets with absolute paths
            self.sym_des = pd.read_csv(os.path.join(BASE_DIR, "symptoms_df.csv"))
            self.precautions = pd.read_csv(os.path.join(BASE_DIR, "precautions_df.csv"))
            self.workout = pd.read_csv(os.path.join(BASE_DIR, "workout_df.csv"))
            self.description = pd.read_csv(os.path.join(BASE_DIR, "description.csv"))
            self.medications = pd.read_csv(os.path.join(BASE_DIR, "medications.csv"))
            self.diets = pd.read_csv(os.path.join(BASE_DIR, "diets.csv"))
            
            # Symptoms and diseases mapping
            self.symptoms_list = {'itching': 0, 'skin_rash': 1, 'nodal_skin_eruptions': 2, 'continuous_sneezing': 3, 'shivering': 4, 'chills': 5, 'joint_pain': 6, 'stomach_pain': 7, 'acidity': 8, 'ulcers_on_tongue': 9, 'muscle_wasting': 10, 'vomiting': 11, 'burning_micturition': 12, 'spotting_ urination': 13, 'fatigue': 14, 'weight_gain': 15, 'anxiety': 16, 'cold_hands_and_feets': 17, 'mood_swings': 18, 'weight_loss': 19, 'restlessness': 20, 'lethargy': 21, 'patches_in_throat': 22, 'irregular_sugar_level': 23, 'cough': 24, 'high_fever': 25, 'sunken_eyes': 26, 'breathlessness': 27, 'sweating': 28, 'dehydration': 29, 'indigestion': 30, 'headache': 31, 'yellowish_skin': 32, 'dark_urine': 33, 'nausea': 34, 'loss_of_appetite': 35, 'pain_behind_the_eyes': 36, 'back_pain': 37, 'constipation': 38, 'abdominal_pain': 39, 'diarrhoea': 40, 'mild_fever': 41, 'yellow_urine': 42, 'yellowing_of_eyes': 43, 'acute_liver_failure': 44, 'fluid_overload': 45, 'swelling_of_stomach': 46, 'swelled_lymph_nodes': 47, 'malaise': 48, 'blurred_and_distorted_vision': 49, 'phlegm': 50, 'throat_irritation': 51, 'redness_of_eyes': 52, 'sinus_pressure': 53, 'runny_nose': 54, 'congestion': 55, 'chest_pain': 56, 'weakness_in_limbs': 57, 'fast_heart_rate': 58, 'pain_during_bowel_movements': 59, 'pain_in_anal_region': 60, 'bloody_stool': 61, 'irritation_in_anus': 62, 'neck_pain': 63, 'dizziness': 64, 'cramps': 65, 'bruising': 66, 'obesity': 67, 'swollen_legs': 68, 'swollen_blood_vessels': 69, 'puffy_face_and_eyes': 70, 'enlarged_thyroid': 71, 'brittle_nails': 72, 'swollen_extremeties': 73, 'excessive_hunger': 74, 'extra_marital_contacts': 75, 'drying_and_tingling_lips': 76, 'slurred_speech': 77, 'knee_pain': 78, 'hip_joint_pain': 79, 'muscle_weakness': 80, 'stiff_neck': 81, 'swelling_joints': 82, 'movement_stiffness': 83, 'spinning_movements': 84, 'loss_of_balance': 85, 'unsteadiness': 86, 'weakness_of_one_body_side': 87, 'loss_of_smell': 88, 'bladder_discomfort': 89, 'foul_smell_of urine': 90, 'continuous_feel_of_urine': 91, 'passage_of_gases': 92, 'internal_itching': 93, 'toxic_look_(typhos)': 94, 'depression': 95, 'irritability': 96, 'muscle_pain': 97, 'altered_sensorium': 98, 'red_spots_over_body': 99, 'belly_pain': 100, 'abnormal_menstruation': 101, 'dischromic _patches': 102, 'watering_from_eyes': 103, 'increased_appetite': 104, 'polyuria': 105, 'family_history': 106, 'mucoid_sputum': 107, 'rusty_sputum': 108, 'lack_of_concentration': 109, 'visual_disturbances': 110, 'receiving_blood_transfusion': 111, 'receiving_unsterile_injections': 112, 'coma': 113, 'stomach_bleeding': 114, 'distention_of_abdomen': 115, 'history_of_alcohol_consumption': 116, 'fluid_overload.1': 117, 'blood_in_sputum': 118, 'prominent_veins_on_calf': 119, 'palpitations': 120, 'painful_walking': 121, 'pus_filled_pimples': 122, 'blackheads': 123, 'scurring': 124, 'skin_peeling': 125, 'silver_like_dusting': 126, 'small_dents_in_nails': 127, 'inflammatory_nails': 128, 'blister': 129, 'red_sore_around_nose': 130, 'yellow_crust_ooze': 131}
            
            self.diseases_list = {15: 'Fungal infection', 4: 'Allergy', 16: 'GERD', 9: 'Chronic cholestasis', 14: 'Drug Reaction', 33: 'Peptic ulcer diseae', 1: 'AIDS', 12: 'Diabetes ', 17: 'Gastroenteritis', 6: 'Bronchial Asthma', 23: 'Hypertension ', 30: 'Migraine', 7: 'Cervical spondylosis', 32: 'Paralysis (brain hemorrhage)', 28: 'Jaundice', 29: 'Malaria', 8: 'Chicken pox', 11: 'Dengue', 37: 'Typhoid', 40: 'hepatitis A', 19: 'Hepatitis B', 20: 'Hepatitis C', 21: 'Hepatitis D', 22: 'Hepatitis E', 3: 'Alcoholic hepatitis', 36: 'Tuberculosis', 10: 'Common Cold', 34: 'Pneumonia', 13: 'Dimorphic hemmorhoids(piles)', 18: 'Heart attack', 39: 'Varicose veins', 26: 'Hypothyroidism', 24: 'Hyperthyroidism', 25: 'Hypoglycemia', 31: 'Osteoarthristis', 5: 'Arthritis', 0: '(vertigo) Paroymsal  Positional Vertigo', 2: 'Acne', 38: 'Urinary tract infection', 35: 'Psoriasis', 27: 'Impetigo'}
            
            self.symptoms_list_processed = {symptom.replace('_', ' ').lower(): value for symptom, value in self.symptoms_list.items()}
        except Exception as e:
            print(f"Error loading disease prediction model: {e}")
            self.Rf = None
    
    def correct_spelling(self, symptom):
        """Simple spelling correction"""
        symptom_lower = symptom.lower().strip()
        for key in self.symptoms_list_processed.keys():
            if symptom_lower in key or key in symptom_lower:
                return key
        return None
    
    def predicted_value(self, patient_symptoms):
        """Predict disease using the actual Random Forest model"""
        if not self.Rf:
            return "Common Cold"  # Default fallback
        
        i_vector = np.zeros(len(self.symptoms_list_processed))
        for symptom in patient_symptoms:
            if symptom in self.symptoms_list_processed:
                i_vector[self.symptoms_list_processed[symptom]] = 1
        return self.diseases_list[self.Rf.predict([i_vector])[0]]
    
    def get_disease_information(self, predicted_disease):
        """Get comprehensive information about the predicted disease"""
        try:
            # Get disease description
            disease_description = self.description[self.description['Disease'] == predicted_disease]['Description']
            disease_description = " ".join([w for w in disease_description])
            
            # Get precautions
            disease_precautions = self.precautions[self.precautions['Disease'] == predicted_disease][['Precaution_1', 'Precaution_2', 'Precaution_3', 'Precaution_4']]
            precautions_list = []
            for _, row in disease_precautions.iterrows():
                precautions_list.extend([col for col in row.values if pd.notna(col)])
            
            # Get medications
            disease_medications = self.medications[self.medications['Disease'] == predicted_disease]['Medication']
            medications_list = []
            for med in disease_medications.values:
                if pd.notna(med):
                    try:
                        import ast
                        med_list = ast.literal_eval(med)
                        medications_list.extend(med_list)
                    except:
                        medications_list.append(med)
            
            # Get diet recommendations
            disease_diet = self.diets[self.diets['Disease'] == predicted_disease]['Diet']
            diet_list = []
            for diet in disease_diet.values:
                if pd.notna(diet):
                    try:
                        import ast
                        diet_items = ast.literal_eval(diet)
                        diet_list.extend(diet_items)
                    except:
                        diet_list.append(diet)
            
            # Get workout recommendations
            disease_workout = self.workout[self.workout['disease'] == predicted_disease]['workout']
            workout_list = [workout for workout in disease_workout.values if pd.notna(workout)]
            
            return {
                'description': disease_description,
                'precautions': precautions_list,
                'medications': medications_list,
                'diet': diet_list,
                'workout': workout_list
            }
        except Exception as e:
            return {
                'description': 'Consult a healthcare professional for proper diagnosis and treatment.',
                'precautions': ['Rest well', 'Stay hydrated', 'Monitor symptoms'],
                'medications': ['Consult your doctor for appropriate medication'],
                'diet': ['Eat a balanced diet', 'Stay hydrated'],
                'workout': ['Light exercise as tolerated']
            }
    
    def predict_disease_with_recommendations(self, symptoms_input):
        """Main function to predict disease and get recommendations"""
        try:
            # Process symptoms input
            if isinstance(symptoms_input, str):
                patient_symptoms = [s.strip() for s in symptoms_input.split(',')]
            else:
                patient_symptoms = symptoms_input
            
            # Clean symptoms
            patient_symptoms = [symptom.strip("[]' ") for symptom in patient_symptoms]
            
            # Correct spelling of symptoms
            corrected_symptoms = []
            for symptom in patient_symptoms:
                corrected_symptom = self.correct_spelling(symptom)
                if corrected_symptom:
                    corrected_symptoms.append(corrected_symptom)
                else:
                    return {'error': f"Symptom '{symptom}' not found in the database."}
            
            # Predict disease
            predicted_disease = self.predicted_value(corrected_symptoms)
            
            # Get comprehensive information
            disease_info = self.get_disease_information(predicted_disease)
            
            return {
                'predicted_disease': predicted_disease,
                'symptoms_used': corrected_symptoms,
                'description': disease_info['description'],
                'precautions': disease_info['precautions'],
                'medications': disease_info['medications'],
                'diet_recommendations': disease_info['diet'],
                'workout_recommendations': disease_info['workout']
            }
        except Exception as e:
            return {'error': f'Prediction failed: {str(e)}'}
