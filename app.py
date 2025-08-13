import os
from flask import Flask, request, jsonify, render_template, send_from_directory
import numpy as np
import joblib
import pandas as pd

app = Flask(__name__, 
            static_folder='../frontend/static',
            template_folder='../frontend/templates')

# Load the model and label encoder
model_path = os.path.join(os.path.dirname(__file__), 'phq9_classifier.pkl')
encoder_path = os.path.join(os.path.dirname(__file__), 'label_encoder.pkl')

classifier = joblib.load(model_path)
label_encoder = joblib.load(encoder_path)

# Define PHQ-9 questions for reference
phq9_questions = [
    "Little interest or pleasure in doing things",
    "Feeling down, depressed, or hopeless",
    "Trouble falling or staying asleep, or sleeping too much",
    "Feeling tired or having little energy",
    "Poor appetite or overeating",
    "Feeling bad about yourself or that you are a failure or have let yourself or your family down",
    "Trouble concentrating on things, such as reading the newspaper or watching television",
    "Moving or speaking so slowly that other people could have noticed. Or the opposite — being so fidgety or restless that you have been moving around a lot more than usual",
    "Thoughts that you would be better off dead or of hurting yourself in some way"
]

# Define severity levels and their descriptions
severity_descriptions = {
    "minimal": "Your symptoms suggest minimal depression. Self-care activities like regular exercise and mindfulness may be beneficial.",
    "mild": "Your symptoms suggest mild depression. Consider talking to a mental health professional about your feelings and exploring self-help strategies.",
    "moderate": "Your symptoms suggest moderate depression. It's recommended to consult with a healthcare provider for a proper evaluation and treatment options.",
    "moderately_severe": "Your symptoms suggest moderately severe depression. Please consider seeking professional help soon, as treatment can be very effective.",
    "severe": "Your symptoms suggest severe depression. It's important to speak with a healthcare provider as soon as possible about treatment options."
}

# Define recommendations based on severity
recommendations = {
    "minimal": [
        "Regular physical exercise (30 minutes daily)",
        "Maintain a consistent sleep schedule",
        "Practice mindfulness meditation",
        "Connect with friends and family"
    ],
    "mild": [
        "Consider self-help books on cognitive behavioral techniques",
        "Join a support group",
        "Establish a daily routine",
        "Limit alcohol and avoid drugs"
    ],
    "moderate": [
        "Schedule an appointment with a mental health professional",
        "Keep a mood journal to track symptoms",
        "Learn stress management techniques",
        "Ensure proper nutrition and hydration"
    ],
    "moderately_severe": [
        "Consult with a psychiatrist or psychologist",
        "Consider psychotherapy options like CBT",
        "Develop a safety plan for difficult moments",
        "Inform trusted friends or family about your condition"
    ],
    "severe": [
        "Seek immediate professional help",
        "Discuss medication options with a psychiatrist",
        "Consider intensive outpatient treatment",
        "Ensure you have emergency contacts available"
    ]
}

# Mood-appropriate meditation exercises
meditation_exercises = {
    "minimal": {
        "title": "Gratitude Meditation",
        "description": "Focus on appreciation and positivity",
        "steps": [
            "Find a comfortable position and close your eyes",
            "Take 5 deep breaths, in through your nose and out through your mouth",
            "Bring to mind 3 things you're grateful for today",
            "For each item, spend 1 minute focusing on why you're grateful for it",
            "Notice how appreciation feels in your body",
            "When ready, slowly open your eyes"
        ],
        "duration": "10 minutes"
    },
    "mild": {
        "title": "Mindful Breathing",
        "description": "Anchor your attention to the present moment",
        "steps": [
            "Sit comfortably with your back straight",
            "Close your eyes and bring attention to your breathing",
            "Notice the sensation of air entering and leaving your nostrils",
            "When your mind wanders, gently return focus to your breath",
            "Continue for 10-15 minutes"
        ],
        "duration": "15 minutes"
    },
    "moderate": {
        "title": "Body Scan Relaxation",
        "description": "Release tension throughout your body",
        "steps": [
            "Lie down in a comfortable position",
            "Starting at your toes, bring awareness to each part of your body",
            "Notice any tension and consciously relax that area",
            "Move slowly up through your entire body",
            "End by resting in awareness of your whole body"
        ],
        "duration": "20 minutes"
    },
    "moderately_severe": {
        "title": "Self-Compassion Practice",
        "description": "Cultivate kindness toward yourself",
        "steps": [
            "Sit comfortably and place a hand over your heart",
            "Acknowledge any difficult emotions without judgment",
            "Repeat gently: 'This is a moment of suffering. Suffering is part of life.'",
            "Then say: 'May I be kind to myself in this moment'",
            "Feel the warmth of your hand on your heart"
        ],
        "duration": "10 minutes"
    },
    "severe": {
        "title": "Grounding Exercise",
        "description": "Connect with the present moment using your senses",
        "steps": [
            "Sit or stand in a comfortable position",
            "Name 5 things you can see around you",
            "Notice 4 things you can touch or feel",
            "Listen for 3 sounds in your environment",
            "Identify 2 things you can smell",
            "Note 1 thing you can taste",
            "Repeat if needed until feeling more centered"
        ],
        "duration": "5 minutes"
    }
}

@app.route('/')
def index():
    """Render the main page"""
    return render_template('base.html', questions=phq9_questions)

@app.route('/meditation')
def meditation():
    """Render the meditation page"""
    return render_template('meditation.html')

@app.route('/api/predict', methods=['POST'])
def predict():
    """API endpoint to make predictions based on PHQ-9 responses"""
    try:
        data = request.json

        # Extract PHQ-9 responses
        responses = data.get('phq9_scores', [])

        # Validate input
        if not responses or len(responses) != 9:
            return jsonify({'status': 'error', 'message': 'Invalid input. Must provide 9 PHQ-9 scores.'}), 400

        # Calculate total score
        total_score = sum(responses)

        # Make prediction
        input_data = np.array([responses])
        severity_index = classifier.predict(input_data)[0]
        severity = label_encoder.inverse_transform([severity_index])[0]

        # Get appropriate recommendations and meditation exercise
        result = {
            'status': 'success',
            'severity': severity,
            'total_score': total_score,
            'description': severity_descriptions.get(severity, ""),
            'recommendations': recommendations.get(severity, []),
            'meditation': meditation_exercises.get(severity, {})
        }

        return jsonify(result)

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})


@app.route('/api/questions')
def get_questions():
    """Return the PHQ-9 questions"""
    return jsonify({
        'questions': [
            {'id': i+1, 'text': q} for i, q in enumerate(phq9_questions)
        ]
    })

if __name__ == '__main__':
    app.run(debug=True)