class FitnessIntegration:
    def __init__(self):
        self.activity_multipliers = {
            'sedentary': 1.2, 'light': 1.375, 'moderate': 1.55, 'active': 1.725, 'very_active': 1.9
        }
    
    def calculate_bmr(self, age, gender, weight, height):
        if gender.lower() == 'male':
            bmr = 10 * weight + 6.25 * height - 5 * age + 5
        else:
            bmr = 10 * weight + 6.25 * height - 5 * age - 161
        return bmr
    
    def calculate_daily_calories(self, age, gender, weight, height, activity_level, goal):
        bmr = self.calculate_bmr(age, gender, weight, height)
        activity_multiplier = self.activity_multipliers.get(activity_level, 1.55)
        maintenance_calories = bmr * activity_multiplier
        
        if goal == 'weight_loss':
            return int(maintenance_calories - 500)
        elif goal == 'muscle_gain':
            return int(maintenance_calories + 300)
        else:
            return int(maintenance_calories)
    
    def calculate_bmi(self, weight, height):
        height_m = height / 100
        bmi = weight / (height_m ** 2)
        if bmi < 18.5:
            category = 'Underweight'
        elif bmi < 25:
            category = 'Normal weight'
        elif bmi < 30:
            category = 'Overweight'
        else:
            category = 'Obese'
        return {'bmi': round(bmi, 1), 'category': category}
    
    def get_fitness_recommendations(self, user_profile):
        age = user_profile.get('age', 30)
        gender = user_profile.get('gender', 'male')
        weight = user_profile.get('weight', 70)
        height = user_profile.get('height', 170)
        activity_level = user_profile.get('activity_level', 'moderate')
        fitness_goals = user_profile.get('fitness_goals', 'general fitness')
        
        bmi_info = self.calculate_bmi(weight, height)
        daily_calories = self.calculate_daily_calories(age, gender, weight, height, activity_level, fitness_goals)
        
        protein_grams = int(daily_calories * 0.25 / 4)
        carb_grams = int(daily_calories * 0.45 / 4)
        fat_grams = int(daily_calories * 0.30 / 9)
        
        diet_plan = {
            'daily_calories': daily_calories,
            'macronutrients': {
                'protein': f"{protein_grams}g",
                'carbohydrates': f"{carb_grams}g",
                'fat': f"{fat_grams}g"
            },
            'meal_plan': {
                'breakfast': {'calories': int(daily_calories * 0.25), 'suggestions': ['Oatmeal with berries', 'Greek yogurt with granola']},
                'lunch': {'calories': int(daily_calories * 0.35), 'suggestions': ['Grilled chicken salad', 'Quinoa bowl']},
                'dinner': {'calories': int(daily_calories * 0.30), 'suggestions': ['Baked salmon', 'Vegetable stir-fry']},
                'snacks': {'calories': int(daily_calories * 0.10), 'suggestions': ['Apple with nuts', 'Greek yogurt']}
            }
        }
        
        exercise_plan = {
            'intensity': 'intermediate',
            'duration_minutes': 45,
            'frequency_per_week': 4,
            'exercises': [
                {'name': 'Running', 'calories_per_minute': 10, 'difficulty': 'intermediate'},
                {'name': 'Push-ups', 'calories_per_minute': 8, 'difficulty': 'beginner'},
                {'name': 'Squats', 'calories_per_minute': 6, 'difficulty': 'beginner'},
                {'name': 'Plank', 'calories_per_minute': 5, 'difficulty': 'beginner'}
            ],
            'weekly_schedule': {
                'monday': {'type': 'Cardio + Strength', 'exercises': [], 'duration': 45},
                'tuesday': {'type': 'Rest', 'exercises': [], 'duration': 0},
                'wednesday': {'type': 'Cardio', 'exercises': [], 'duration': 45},
                'thursday': {'type': 'Rest', 'exercises': [], 'duration': 0},
                'friday': {'type': 'Strength', 'exercises': [], 'duration': 45},
                'saturday': {'type': 'Active Recovery', 'exercises': [], 'duration': 30},
                'sunday': {'type': 'Rest', 'exercises': [], 'duration': 0}
            },
            'safety_notes': ['Always warm up before exercising', 'Stay hydrated', 'Listen to your body']
        }
        
        return {
            'bmi_analysis': bmi_info,
            'diet_plan': diet_plan,
            'exercise_plan': exercise_plan,
            'general_recommendations': ['Maintain a balanced diet', 'Exercise regularly', 'Get adequate sleep']
        }
