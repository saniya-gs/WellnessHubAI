// Health Platform Frontend JavaScript
const API_BASE = 'http://localhost:5000/api';

// Global variables
let currentUser = null;
let mentalHealthQuestions = [];
let currentQuizResponses = [];

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    // Set up event listeners
    setupEventListeners();
    
    // Load mental health questions
    loadMentalHealthQuestions();
});

function setupEventListeners() {
    // Disease prediction form
    document.getElementById('diseaseForm').addEventListener('submit', handleDiseasePrediction);
    
    // Fitness form
    document.getElementById('fitnessForm').addEventListener('submit', handleFitnessRecommendations);
    
    // Login form
    document.getElementById('loginForm').addEventListener('submit', handleLogin);
    
    // Register form
    document.getElementById('registerForm').addEventListener('submit', handleRegister);
}

// Authentication functions
function showLogin() {
    new bootstrap.Modal(document.getElementById('loginModal')).show();
}

function showRegister() {
    new bootstrap.Modal(document.getElementById('registerModal')).show();
}

async function handleLogin(e) {
    e.preventDefault();
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            currentUser = { username, session_token: data.session_token };
            localStorage.setItem('user', JSON.stringify(currentUser));
            bootstrap.Modal.getInstance(document.getElementById('loginModal')).hide();
            showMainContent();
            showNotification('Login successful!', 'success');
        } else {
            showNotification(data.error || 'Login failed', 'error');
        }
    } catch (error) {
        showNotification('Network error. Please try again.', 'error');
    }
}

async function handleRegister(e) {
    e.preventDefault();
    const username = document.getElementById('registerUsername').value;
    const email = document.getElementById('registerEmail').value;
    const password = document.getElementById('registerPassword').value;
    
    try {
        const response = await fetch(`${API_BASE}/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username, email, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            bootstrap.Modal.getInstance(document.getElementById('registerModal')).hide();
            showNotification('Registration successful! Please login.', 'success');
            showLogin();
        } else {
            showNotification(data.error || 'Registration failed', 'error');
        }
    } catch (error) {
        showNotification('Network error. Please try again.', 'error');
    }
}

function showMainContent() {
    document.getElementById('mainContent').style.display = 'block';
    document.querySelector('.hero-section').style.display = 'none';
}

// Disease Prediction
async function handleDiseasePrediction(e) {
    e.preventDefault();
    
    const symptoms = document.getElementById('symptoms').value;
    const age = document.getElementById('age').value;
    const gender = document.getElementById('gender').value;
    
    if (!symptoms.trim()) {
        showNotification('Please enter symptoms', 'error');
        return;
    }
    
    showLoading('diseaseForm');
    
    try {
        const response = await fetch(`${API_BASE}/health/predict-disease`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                symptoms: symptoms,
                age: parseInt(age),
                gender: gender
            })
        });
        
        const data = await response.json();
        hideLoading('diseaseForm');
        
        if (response.ok) {
            displayDiseaseResults(data);
        } else {
            showNotification(data.error || 'Prediction failed', 'error');
        }
    } catch (error) {
        hideLoading('diseaseForm');
        showNotification('Network error. Please try again.', 'error');
    }
}

function displayDiseaseResults(data) {
    const resultsDiv = document.getElementById('diseaseResults');
    
    let html = `
        <div class="result-card">
            <h5><i class="fas fa-diagnosis me-2"></i>Prediction Results</h5>
            <h4>${data.predicted_disease}</h4>
            <p><strong>Description:</strong> ${data.description}</p>
            
            <h6><i class="fas fa-shield-alt me-2"></i>Precautions:</h6>
            <ul>
                ${data.precautions.map(precaution => `<li>${precaution}</li>`).join('')}
            </ul>
            
            <h6><i class="fas fa-pills me-2"></i>Medications:</h6>
            <ul>
                ${data.medications.map(medication => `<li>${medication}</li>`).join('')}
            </ul>
            
            <h6><i class="fas fa-utensils me-2"></i>Diet Recommendations:</h6>
            <ul>
                ${data.diet_recommendations.map(diet => `<li>${diet}</li>`).join('')}
            </ul>
            
            <h6><i class="fas fa-dumbbell me-2"></i>Exercise Recommendations:</h6>
            <ul>
                ${data.workout_recommendations.map(workout => `<li>${workout}</li>`).join('')}
            </ul>
        </div>
    `;
    
    resultsDiv.innerHTML = html;
}

// Mental Health Assessment
async function loadMentalHealthQuestions() {
    try {
        const response = await fetch(`${API_BASE}/mental-health/questions`);
        const questions = await response.json();
        mentalHealthQuestions = questions;
        renderMentalHealthQuiz();
    } catch (error) {
        console.error('Failed to load mental health questions:', error);
    }
}

function renderMentalHealthQuiz() {
    const quizDiv = document.getElementById('mentalHealthQuiz');
    
    let html = '';
    mentalHealthQuestions.forEach((question, index) => {
        html += `
            <div class="mb-4">
                <h6>${question.question}</h6>
                <div class="btn-group-vertical w-100" role="group">
                    ${question.options.map((option, optionIndex) => `
                        <input type="radio" class="btn-check" name="question_${question.id}" id="q${question.id}_${optionIndex}" value="${optionIndex}">
                        <label class="btn btn-outline-primary" for="q${question.id}_${optionIndex}">${option}</label>
                    `).join('')}
                </div>
            </div>
        `;
    });
    
    quizDiv.innerHTML = html;
    document.getElementById('submitQuiz').style.display = 'block';
}

async function submitMentalHealthQuiz() {
    // Collect responses
    const responses = [];
    mentalHealthQuestions.forEach(question => {
        const selectedOption = document.querySelector(`input[name="question_${question.id}"]:checked`);
        if (selectedOption) {
            responses.push({
                question_id: question.id,
                answer: question.options[parseInt(selectedOption.value)],
                answer_index: parseInt(selectedOption.value),
                score: question.scores[parseInt(selectedOption.value)]
            });
        }
    });
    
    if (responses.length !== mentalHealthQuestions.length) {
        showNotification('Please answer all questions', 'error');
        return;
    }
    
    showLoading('submitQuiz');
    
    try {
        const response = await fetch(`${API_BASE}/mental-health/submit-quiz`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ responses })
        });
        
        const data = await response.json();
        hideLoading('submitQuiz');
        
        if (response.ok) {
            displayMentalHealthResults(data);
        } else {
            showNotification(data.error || 'Assessment failed', 'error');
        }
    } catch (error) {
        hideLoading('submitQuiz');
        showNotification('Network error. Please try again.', 'error');
    }
}

function displayMentalHealthResults(data) {
    const resultsDiv = document.getElementById('mentalHealthResults');
    
    const riskColor = data.risk_level === 'high' ? 'danger' : 
                     data.risk_level === 'medium' ? 'warning' : 'success';
    
    let html = `
        <div class="card">
            <div class="card-header bg-${riskColor} text-white">
                <h5><i class="fas fa-brain me-2"></i>Assessment Results</h5>
            </div>
            <div class="card-body">
                <h6>Risk Level: <span class="badge bg-${riskColor}">${data.risk_level.toUpperCase()}</span></h6>
                <p><strong>Total Score:</strong> ${data.total_score}</p>
                
                <h6><i class="fas fa-lightbulb me-2"></i>Recommendations:</h6>
                <ul>
                    ${data.recommendations.map(rec => `<li>${rec}</li>`).join('')}
                </ul>
                
                ${data.yoga_recommendations ? `
                    <h6><i class="fas fa-om me-2"></i>Yoga Recommendations:</h6>
                    <ul>
                        ${data.yoga_recommendations.map(yoga => `<li>${yoga}</li>`).join('')}
                    </ul>
                ` : ''}
            </div>
        </div>
    `;
    
    resultsDiv.innerHTML = html;
}

// Fitness Recommendations
async function handleFitnessRecommendations(e) {
    e.preventDefault();
    
    const age = document.getElementById('fitnessAge').value;
    const gender = document.getElementById('fitnessGender').value;
    const height = document.getElementById('height').value;
    const weight = document.getElementById('weight').value;
    const activityLevel = document.getElementById('activityLevel').value;
    const fitnessGoals = document.getElementById('fitnessGoals').value;
    
    if (!age || !height || !weight) {
        showNotification('Please fill in all required fields', 'error');
        return;
    }
    
    showLoading('fitnessForm');
    
    try {
        // First create fitness profile
        const profileResponse = await fetch(`${API_BASE}/fitness/profile`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                age: parseInt(age),
                gender: gender,
                height: parseFloat(height),
                weight: parseFloat(weight),
                activity_level: activityLevel,
                fitness_goals: fitnessGoals
            })
        });
        
        const profileData = await profileResponse.json();
        
        if (profileResponse.ok) {
            // Get recommendations
            const recResponse = await fetch(`${API_BASE}/fitness/recommendations`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    profile_id: profileData.profile_id,
                    age: parseInt(age),
                    gender: gender,
                    height: parseFloat(height),
                    weight: parseFloat(weight),
                    activity_level: activityLevel,
                    fitness_goals: fitnessGoals
                })
            });
            
            const recData = await recResponse.json();
            hideLoading('fitnessForm');
            
            if (recResponse.ok) {
                displayFitnessResults(recData);
            } else {
                showNotification(recData.error || 'Failed to get recommendations', 'error');
            }
        } else {
            hideLoading('fitnessForm');
            showNotification(profileData.error || 'Failed to create profile', 'error');
        }
    } catch (error) {
        hideLoading('fitnessForm');
        showNotification('Network error. Please try again.', 'error');
    }
}

function displayFitnessResults(data) {
    const resultsDiv = document.getElementById('fitnessResults');
    
    let html = `
        <div class="row">
            <div class="col-12 mb-3">
                <div class="card">
                    <div class="card-header bg-info text-white">
                        <h5><i class="fas fa-chart-line me-2"></i>BMI Analysis</h5>
                    </div>
                    <div class="card-body">
                        <h6>BMI: ${data.bmi_analysis.bmi}</h6>
                        <p><strong>Category:</strong> ${data.bmi_analysis.category}</p>
                    </div>
                </div>
            </div>
            
            <div class="col-12 mb-3">
                <div class="card">
                    <div class="card-header bg-success text-white">
                        <h5><i class="fas fa-utensils me-2"></i>Diet Plan</h5>
                    </div>
                    <div class="card-body">
                        <p><strong>Daily Calories:</strong> ${data.diet_plan.daily_calories}</p>
                        <h6>Macronutrients:</h6>
                        <ul>
                            <li>Protein: ${data.diet_plan.macronutrients.protein}</li>
                            <li>Carbohydrates: ${data.diet_plan.macronutrients.carbohydrates}</li>
                            <li>Fat: ${data.diet_plan.macronutrients.fat}</li>
                        </ul>
                        
                        <h6>Meal Plan:</h6>
                        <div class="row">
                            <div class="col-md-6">
                                <h6>Breakfast (${data.diet_plan.meal_plan.breakfast.calories} cal)</h6>
                                <ul>
                                    ${data.diet_plan.meal_plan.breakfast.suggestions.map(item => `<li>${item}</li>`).join('')}
                                </ul>
                            </div>
                            <div class="col-md-6">
                                <h6>Lunch (${data.diet_plan.meal_plan.lunch.calories} cal)</h6>
                                <ul>
                                    ${data.diet_plan.meal_plan.lunch.suggestions.map(item => `<li>${item}</li>`).join('')}
                                </ul>
                            </div>
                            <div class="col-md-6">
                                <h6>Dinner (${data.diet_plan.meal_plan.dinner.calories} cal)</h6>
                                <ul>
                                    ${data.diet_plan.meal_plan.dinner.suggestions.map(item => `<li>${item}</li>`).join('')}
                                </ul>
                            </div>
                            <div class="col-md-6">
                                <h6>Snacks (${data.diet_plan.meal_plan.snacks.calories} cal)</h6>
                                <ul>
                                    ${data.diet_plan.meal_plan.snacks.suggestions.map(item => `<li>${item}</li>`).join('')}
                                </ul>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="col-12">
                <div class="card">
                    <div class="card-header bg-warning text-dark">
                        <h5><i class="fas fa-dumbbell me-2"></i>Exercise Plan</h5>
                    </div>
                    <div class="card-body">
                        <p><strong>Intensity:</strong> ${data.exercise_plan.intensity}</p>
                        <p><strong>Duration:</strong> ${data.exercise_plan.duration_minutes} minutes</p>
                        <p><strong>Frequency:</strong> ${data.exercise_plan.frequency_per_week} times per week</p>
                        
                        <h6>Recommended Exercises:</h6>
                        <ul>
                            ${data.exercise_plan.exercises.map(exercise => 
                                `<li><strong>${exercise.name}</strong> - ${exercise.calories_per_minute} cal/min (${exercise.difficulty})</li>`
                            ).join('')}
                        </ul>
                        
                        <h6>Weekly Schedule:</h6>
                        <div class="row">
                            ${Object.entries(data.exercise_plan.weekly_schedule).map(([day, schedule]) => `
                                <div class="col-md-6 mb-2">
                                    <strong>${day.charAt(0).toUpperCase() + day.slice(1)}:</strong> ${schedule.type}
                                    ${schedule.exercises.length > 0 ? `
                                        <ul>
                                            ${schedule.exercises.map(ex => `<li>${ex.name}</li>`).join('')}
                                        </ul>
                                    ` : ''}
                                </div>
                            `).join('')}
                        </div>
                        
                        <h6>Safety Notes:</h6>
                        <ul>
                            ${data.exercise_plan.safety_notes.map(note => `<li>${note}</li>`).join('')}
                        </ul>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    resultsDiv.innerHTML = html;
}

// Utility functions
function showLoading(formId) {
    const form = document.getElementById(formId);
    const loading = form.querySelector('.loading');
    if (loading) {
        loading.style.display = 'inline-block';
    }
}

function hideLoading(formId) {
    const form = document.getElementById(formId);
    const loading = form.querySelector('.loading');
    if (loading) {
        loading.style.display = 'none';
    }
}

function showNotification(message, type) {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `alert alert-${type === 'error' ? 'danger' : 'success'} alert-dismissible fade show position-fixed`;
    notification.style.top = '20px';
    notification.style.right = '20px';
    notification.style.zIndex = '9999';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.parentNode.removeChild(notification);
        }
    }, 5000);
}

// Check if user is logged in on page load
document.addEventListener('DOMContentLoaded', function() {
    const savedUser = localStorage.getItem('user');
    if (savedUser) {
        currentUser = JSON.parse(savedUser);
        showMainContent();
    }
});
