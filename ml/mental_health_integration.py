class MentalHealthIntegration:
    def __init__(self):
        self.assessment_questions = [
            {"id": 1, "question": "How often do you feel anxious or worried?", "category": "anxiety", "options": ["Never", "Rarely", "Sometimes", "Often", "Always"], "scores": [0, 1, 2, 3, 4]},
            {"id": 2, "question": "How would you rate your overall mood today?", "category": "mood", "options": ["Very poor", "Poor", "Fair", "Good", "Excellent"], "scores": [4, 3, 2, 1, 0]},
            {"id": 3, "question": "How well do you sleep at night?", "category": "sleep", "options": ["Very poorly", "Poorly", "Fairly well", "Well", "Very well"], "scores": [4, 3, 2, 1, 0]},
            {"id": 4, "question": "How often do you feel overwhelmed by daily tasks?", "category": "stress", "options": ["Never", "Rarely", "Sometimes", "Often", "Always"], "scores": [0, 1, 2, 3, 4]},
            {"id": 5, "question": "How connected do you feel to others?", "category": "social", "options": ["Not at all", "Slightly", "Moderately", "Quite a bit", "Extremely"], "scores": [4, 3, 2, 1, 0]},
            {"id": 6, "question": "How confident do you feel about your future?", "category": "confidence", "options": ["Not at all", "Slightly", "Moderately", "Quite a bit", "Extremely"], "scores": [4, 3, 2, 1, 0]},
            {"id": 7, "question": "How often do you engage in activities you enjoy?", "category": "enjoyment", "options": ["Never", "Rarely", "Sometimes", "Often", "Always"], "scores": [0, 1, 2, 3, 4]},
            {"id": 8, "question": "How would you rate your energy levels?", "category": "energy", "options": ["Very low", "Low", "Moderate", "High", "Very high"], "scores": [4, 3, 2, 1, 0]},
            {"id": 9, "question": "How often do you feel sad or down?", "category": "depression", "options": ["Never", "Rarely", "Sometimes", "Often", "Always"], "scores": [0, 1, 2, 3, 4]},
            {"id": 10, "question": "How well do you cope with stress?", "category": "coping", "options": ["Very poorly", "Poorly", "Fairly well", "Well", "Very well"], "scores": [4, 3, 2, 1, 0]}
        ]
    
    def get_assessment_questions(self):
        return self.assessment_questions
    
    def calculate_mental_health_score(self, responses):
        total_score = 0
        category_scores = {}
        for response in responses:
            question_id = response['question_id']
            answer_index = response['answer_index']
            question = next((q for q in self.assessment_questions if q['id'] == question_id), None)
            if question:
                score = question['scores'][answer_index]
                total_score += score
                category = question['category']
                if category not in category_scores:
                    category_scores[category] = 0
                category_scores[category] += score
        return total_score, category_scores
    
    def get_mental_health_recommendations(self, total_score, category_scores):
        if total_score <= 15:
            risk_level = 'low'
        elif total_score <= 30:
            risk_level = 'medium'
        else:
            risk_level = 'high'
        
        recommendations = []
        if risk_level == 'low':
            recommendations = ['Continue maintaining your current healthy habits', 'Practice gratitude daily', 'Maintain work-life balance']
        elif risk_level == 'medium':
            recommendations = ['Practice stress management techniques', 'Maintain social connections', 'Engage in hobbies']
        else:
            recommendations = ['Consider speaking with a mental health professional', 'Practice daily mindfulness', 'Maintain regular sleep schedule']
        
        return {
            'risk_level': risk_level,
            'total_score': total_score,
            'category_scores': category_scores,
            'recommendations': recommendations,
            'yoga_recommendations': ['Child\'s Pose', 'Corpse Pose', 'Breathing exercises']
        }
    
    def analyze_text_sentiment(self, text):
        return {'sentiment': 'neutral', 'confidence': 0.5}
