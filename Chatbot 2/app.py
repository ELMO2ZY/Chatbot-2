from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import re
import random
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import json
from datetime import datetime
import time

app = Flask(__name__)
CORS(app)

class DualAIChatbot:
    def __init__(self):
        # Knowledge base for TF-IDF similarity matching
        self.knowledge_base = {
            "technology": [
                "Technology is constantly evolving and shaping our world. From smartphones to AI, it's transforming how we live and work.",
                "Programming is the art of telling computers what to do. Popular languages include Python, JavaScript, Java, and C++.",
                "Web development involves creating websites and web applications using HTML, CSS, and JavaScript.",
                "Machine learning is a subset of AI that enables computers to learn from data without being explicitly programmed.",
                "Cloud computing allows you to access computing resources over the internet, including storage, processing, and databases."
            ],
            "programming": [
                "Python is a versatile programming language known for its simplicity and readability. It's great for beginners and experts alike.",
                "JavaScript is the language of the web, used for creating interactive websites and web applications.",
                "Object-oriented programming (OOP) is a programming paradigm based on objects containing data and code.",
                "Version control systems like Git help developers track changes and collaborate on code projects.",
                "APIs (Application Programming Interfaces) allow different software systems to communicate with each other."
            ],
            "ai_ml": [
                "Artificial Intelligence (AI) is the simulation of human intelligence in machines. It includes machine learning, natural language processing, and computer vision.",
                "Machine learning algorithms can identify patterns in data to make predictions or decisions without explicit programming.",
                "Deep learning uses neural networks with multiple layers to process complex data like images, text, and speech.",
                "Natural Language Processing (NLP) helps computers understand and generate human language.",
                "Computer vision enables machines to interpret and understand visual information from the world."
            ],
            "data_science": [
                "Data science combines statistics, programming, and domain expertise to extract insights from data.",
                "Big data refers to extremely large datasets that require special tools and techniques to process and analyze.",
                "Data visualization helps communicate complex data insights through charts, graphs, and interactive displays.",
                "Statistical analysis is fundamental to data science, helping identify patterns and relationships in data.",
                "Predictive analytics uses historical data to forecast future trends and behaviors."
            ],
            "general": [
                "Learning is a lifelong journey. The best way to improve is through consistent practice and curiosity.",
                "Problem-solving is a key skill in both technology and life. Break complex problems into smaller, manageable parts.",
                "Collaboration and teamwork are essential for building great software and achieving goals.",
                "Continuous improvement means always looking for ways to enhance your skills and processes.",
                "Innovation often comes from combining existing ideas in new and creative ways."
            ]
        }
        
        # Flatten knowledge base for TF-IDF
        self.knowledge_texts = []
        for category, responses in self.knowledge_base.items():
            self.knowledge_texts.extend(responses)
        
        # Initialize TF-IDF vectorizer
        self.vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
        self.knowledge_vectors = self.vectorizer.fit_transform(self.knowledge_texts)
        
        # Regex patterns for intent detection
        self.patterns = {
            'greeting': [
                r'\b(hi|hello|hey|good morning|good afternoon|good evening)\b',
                r'\b(howdy|yo|sup|what\'s up)\b'
            ],
            'farewell': [
                r'\b(bye|goodbye|see you|take care|farewell|good night)\b',
                r'\b(see you later|until next time|catch you later)\b'
            ],
            'thanks': [
                r'\b(thank you|thanks|thx|appreciate it|grateful)\b',
                r'\b(thank you so much|thanks a lot|much appreciated)\b'
            ],
            'affirmation': [
                r'\b(yes|yeah|yep|sure|absolutely|definitely|of course)\b',
                r'\b(correct|right|exactly|indeed|certainly)\b'
            ],
            'negation': [
                r'\b(no|nope|nah|not really|definitely not|absolutely not)\b',
                r'\b(wrong|incorrect|false|negative)\b'
            ],
            'help': [
                r'\b(help|assist|support|guide|explain)\b',
                r'\b(what can you do|how does this work|show me)\b'
            ]
        }
        
        # Response templates for each intent
        self.responses = {
            'greeting': [
                "Hello! How can I help you today?",
                "Hi there! What would you like to know?",
                "Hey! I'm here to assist you with any questions.",
                "Good to see you! How may I be of service?",
                "Hello! I'm ready to help with technology, programming, or general questions."
            ],
            'farewell': [
                "Goodbye! Have a great day!",
                "See you later! Feel free to come back anytime.",
                "Take care! I'll be here when you need me.",
                "Farewell! It was nice chatting with you.",
                "Goodbye! Don't hesitate to return if you have more questions."
            ],
            'thanks': [
                "You're welcome! I'm happy to help.",
                "No problem at all! That's what I'm here for.",
                "My pleasure! Feel free to ask more questions.",
                "You're very welcome! I enjoy being helpful.",
                "Glad I could assist! Let me know if you need anything else."
            ],
            'affirmation': [
                "Great! I'm glad we're on the same page.",
                "Excellent! That's the right approach.",
                "Perfect! You've got it.",
                "Absolutely! You're thinking correctly.",
                "Yes, that's exactly right!"
            ],
            'negation': [
                "I understand. Let me know if you change your mind.",
                "No problem at all. I'm here when you need me.",
                "That's perfectly fine. Take your time.",
                "Understood. Feel free to ask anything else.",
                "No worries at all. What else can I help with?"
            ],
            'help': [
                "I can help you with technology, programming, AI, data science, and general questions. Just ask me anything!",
                "I'm knowledgeable about programming languages, web development, machine learning, and more. What interests you?",
                "I can explain technical concepts, help with programming questions, or discuss AI and data science. What would you like to know?",
                "I'm here to assist with any questions about technology, coding, or general topics. What can I help you with?",
                "I specialize in technology and programming topics, but I'm happy to help with any questions you have!"
            ]
        }
    
    def detect_intent_regex(self, message):
        """Primary method: Regex pattern matching for intent detection"""
        message_lower = message.lower()
        
        for intent, patterns in self.patterns.items():
            for pattern in patterns:
                if re.search(pattern, message_lower):
                    return intent, 'regex'
        
        return None, 'regex'
    
    def get_similar_response(self, message):
        """Fallback method: TF-IDF similarity matching"""
        # Transform user message
        message_vector = self.vectorizer.transform([message])
        
        # Calculate similarities
        similarities = cosine_similarity(message_vector, self.knowledge_vectors).flatten()
        
        # Get most similar response
        max_similarity_idx = similarities.argmax()
        max_similarity = similarities[max_similarity_idx]
        
        # Only return if similarity is above threshold
        if max_similarity > 0.1:
            return self.knowledge_texts[max_similarity_idx], 'tfidf'
        
        return None, 'tfidf'
    
    def get_response(self, message):
        """Main method to get response using dual AI approach"""
        start_time = time.time()
        
        # Try regex pattern matching first (primary method)
        intent, method = self.detect_intent_regex(message)
        
        if intent and intent in self.responses:
            response = random.choice(self.responses[intent])
            response_time = (time.time() - start_time) * 1000
            return {
                'response': response,
                'method': method,
                'intent': intent,
                'response_time': round(response_time, 2)
            }
        
        # Fallback to TF-IDF similarity matching
        similar_response, method = self.get_similar_response(message)
        
        if similar_response:
            response_time = (time.time() - start_time) * 1000
            return {
                'response': similar_response,
                'method': method,
                'intent': 'similarity_match',
                'response_time': round(response_time, 2)
            }
        
        # Default response if no match found
        response_time = (time.time() - start_time) * 1000
        return {
            'response': "I'm not sure I understand. Could you rephrase that or ask me about technology, programming, AI, or general topics?",
            'method': 'default',
            'intent': 'unknown',
            'response_time': round(response_time, 2)
        }

# Initialize chatbot
chatbot = DualAIChatbot()

@app.route('/')
def index():
    """Serve the main chat interface"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat requests"""
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({'error': 'Message is required'}), 400
        
        message = data['message'].strip()
        
        if not message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Get response from chatbot
        result = chatbot.get_response(message)
        
        # Add timestamp
        result['timestamp'] = datetime.now().isoformat()
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'chatbot_ready': True
    })

@app.route('/api/knowledge', methods=['GET'])
def get_knowledge_base():
    """Get knowledge base information"""
    return jsonify({
        'categories': list(chatbot.knowledge_base.keys()),
        'total_responses': len(chatbot.knowledge_texts),
        'patterns': list(chatbot.patterns.keys())
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
