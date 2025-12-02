"""
Staxtech Internship FAQ Chatbot
AI/ML Task 1: AI Chatbot for FAQs
Author: [Your Name]
Date: December 2025
"""

from flask import Flask, render_template, request, jsonify
import re

app = Flask(__name__)

# ==================== FAQ RESPONSE DATABASE ====================
FAQ_RESPONSES = {
    "greeting": "Hello! 👋 Welcome to Staxtech Internship Assistant. How can I help you today?",
    
    "farewell": "Goodbye! Feel free to ask more questions anytime. All the best! 🚀",
    
    "application": (
        "📝 **Application Process:**\n"
        "1. Visit our website\n"
        "2. Click 'Apply Now'\n"
        "3. Fill the form with your details\n"
        "4. Upload your resume\n"
        "5. Submit and await confirmation email\n\n"
        "💡 *Pro tip: Complete your profile with projects for better chances!*"
    ),
    
    "duration": (
        "⏳ **Internship Duration:**\n"
        "- Standard: 3 months\n"
        "- Extendable up to 6 months based on performance\n"
        "- Flexible start dates available\n"
        "- Part-time options: 20 hours/week\n"
        "- Full-time options: 40 hours/week"
    ),
    
    "paid": (
        "💰 **Stipend Details:**\n"
        "✅ **YES, this is a PAID internship!**\n"
        "- Monthly stipend: ₹10,000 - ₹25,000\n"
        "- Based on domain, skills, and performance\n"
        "- Additional bonuses for exceptional work\n"
        "- Certificates and recommendation letters included\n"
        "- Payout: End of each month"
    ),
    
    "domains": (
        "🎯 **Available Domains:**\n"
        "1. Frontend Web Development (HTML, CSS, JS, React)\n"
        "2. Backend Web Development (Node.js, Python, Java)\n"
        "3. Full Stack Development\n"
        "4. AI/ML Engineering (Python, TensorFlow)\n"
        "5. Cloud Computing (AWS, Azure, GCP)\n"
        "6. UI/UX Design (Figma, Adobe XD)\n"
        "7. Programming (Java/Python/C++)\n"
        "8. Data Science (Python, SQL, Analytics)\n"
        "9. Mobile App Development (Flutter, React Native)\n\n"
        "🔍 *Not sure? Take our domain assessment quiz!*"
    ),
    
    "deadline": (
        "📅 **Deadline Information:**\n"
        "- Application deadline: 30th November\n"
        "- Early bird applications get priority review\n"
        "- Results announced within 2 weeks of application\n"
        "- Rolling admissions for exceptional candidates\n"
        "- Next batch starts: 1st December"
    ),
    
    "eligibility": (
        "✅ **Eligibility Criteria:**\n"
        "- Currently pursuing/completed Bachelor's in CS/IT/related field\n"
        "- Basic programming knowledge required\n"
        "- Portfolio/projects (preferred but not mandatory)\n"
        "- Good communication skills\n"
        "- Available for minimum 3 months\n"
        "- Passion for technology and learning\n\n"
        "🎓 *Final year students and fresh graduates welcome!*"
    ),
    
    "projects": (
        "🛠️ **Project Work:**\n"
        "You'll work on real-world projects matching your domain:\n\n"
        "- **Frontend**: Responsive websites, UI components\n"
        "- **Backend**: REST APIs, Database design, Authentication\n"
        "- **AI/ML**: Chatbots, Recommendation systems, Predictive models\n"
        "- **Cloud**: Deployment, Scaling, Serverless applications\n"
        "- **Mobile**: Cross-platform apps with Flutter/React Native\n\n"
        "📈 *All projects are portfolio-ready with GitHub repositories*"
    ),
    
    "certificate": (
        "📜 **Certificate Policy:**\n"
        "✅ Certificate provided upon successful completion\n"
        "✅ Includes:\n"
        "   - Skills learned\n"
        "   - Project details\n"
        "   - Performance evaluation\n"
        "   - Duration & dates\n\n"
        "✅ Can be verified online via QR code\n"
        "✅ LinkedIn recommended format\n"
        "✅ Issued within 7 days of completion"
    ),
    
    "selection": (
        "📋 **Selection Process:**\n"
        "1. **Application Review** (2-3 days)\n"
        "2. **Technical Assessment** (3-4 days)\n"
        "   - Domain-specific test\n"
        "   - Problem-solving questions\n"
        "3. **Technical Interview** (1 week)\n"
        "   - Live coding/discussion\n"
        "   - Project discussion\n"
        "4. **HR Interview** (2-3 days)\n"
        "5. **Offer Letter** (within 2 weeks)\n\n"
        "⏱️ *Total process: 2-3 weeks from application to offer*"
    ),
    
    "default": (
        "🤔 I'm not sure about that. Try asking about:\n\n"
        "• **Application process** - 'How do I apply?'\n"
        "• **Stipend details** - 'Is it paid?'\n"
        "• **Available domains** - 'What fields can I choose?'\n"
        "• **Internship duration** - 'How long is it?'\n"
        "• **Deadlines** - 'When is the last date?'\n"
        "• **Eligibility** - 'Who can apply?'\n\n"
        "Or click any question from the sidebar! 👈"
    )
}

# ==================== INTENT DETECTION PATTERNS ====================
INTENT_PATTERNS = {
    "greeting": [r'hi\b', r'hello\b', r'hey\b', r'good morning', r'good afternoon'],
    "farewell": [r'bye\b', r'goodbye', r'see you', r'take care'],
    "application": [r'apply', r'application', r'how to apply', r'submit', r'register'],
    "duration": [r'duration', r'how long', r'length', r'months', r'time period'],
    "paid": [r'paid', r'stipend', r'salary', r'money', r'compensation', r'earn'],
    "domains": [r'domain', r'field', r'role', r'available', r'what can', r'which one'],
    "deadline": [r'deadline', r'last date', r'when to apply', r'last day'],
    "eligibility": [r'eligible', r'qualification', r'requirement', r'criteria'],
    "projects": [r'project', r'work on', r'task', r'what will i do'],
    "certificate": [r'certificate', r'certification', r'certified'],
    "selection": [r'selection', r'interview', r'process', r'hiring']
}

# ==================== HELPER FUNCTIONS ====================
def detect_intent(user_message):
    """Detect user intent from message using pattern matching."""
    message = user_message.lower().strip()
    
    # Score each intent based on pattern matches
    scores = {}
    
    for intent, patterns in INTENT_PATTERNS.items():
        score = 0
        for pattern in patterns:
            if re.search(pattern, message):
                score += 1
        if score > 0:
            scores[intent] = score
    
    # Return intent with highest score
    if scores:
        return max(scores, key=scores.get)
    
    # Special cases for better accuracy
    if 'internship' in message:
        if any(word in message for word in ['paid', 'stipend', 'money']):
            return "paid"
        elif any(word in message for word in ['duration', 'long', 'months']):
            return "duration"
        elif any(word in message for word in ['domain', 'field', 'what']):
            return "domains"
        elif any(word in message for word in ['apply', 'how to']):
            return "application"
    
    return "default"

def get_response(intent):
    """Get response for detected intent."""
    return FAQ_RESPONSES.get(intent, FAQ_RESPONSES["default"])

# ==================== FLASK ROUTES ====================
@app.route('/')
def home():
    """Render the main chat interface."""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages from the frontend."""
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({
                'response': "Please enter a question!",
                'intent': 'error'
            })
        
        # Detect intent and get response
        intent = detect_intent(user_message)
        response = get_response(intent)
        
        return jsonify({
            'response': response,
            'intent': intent,
            'success': True
        })
        
    except Exception as e:
        return jsonify({
            'response': f"Error processing your request: {str(e)}",
            'intent': 'error',
            'success': False
        })

@app.route('/health')
def health_check():
    """Health check endpoint for monitoring."""
    return jsonify({
        'status': 'healthy',
        'service': 'Staxtech FAQ Chatbot',
        'version': '1.0.0'
    })

# ==================== MAIN ====================
if __name__ == '__main__':
    print("=" * 50)
    print("🚀 Staxtech Internship FAQ Chatbot")
    print("📡 Server starting on http://127.0.0.1:5000")
    print("=" * 50)
    print("\nAvailable endpoints:")
    print("  • GET  /          - Chat interface")
    print("  • POST /chat      - Chat API")
    print("  • GET  /health    - Health check")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 50)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )