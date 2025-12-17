# ai_verification/groq_client.py - Groq AI Integration for CARSPHERE
import os
from groq import Groq
from typing import Dict, List, Optional
import json
import base64
import requests


class GroqAIClient:
    """Groq AI Client for document verification and monitoring"""
    
    def __init__(self):
        self.client = Groq(
            api_key="your-groq-api-key-here60JX"
        )
        self.model = "llama-3.3-70b-versatile"  # Groq's best model
    
    def verify_document(self, document_text: str, document_type: str = "ID") -> Dict:
        """
        Analyze document text for verification
        Returns: {
            'is_valid': bool,
            'confidence_score': float,
            'extracted_data': dict,
            'fraud_indicators': list
        }
        """
        prompt = f"""You are an AI document verification expert. Analyze this {document_type} document.

Document Content:
{document_text}

Analyze and provide:
1. Is this document valid? (YES/NO)
2. Confidence score (0-100)
3. Extracted information (name, ID number, expiry date, etc.)
4. Any fraud indicators or red flags
5. Verification recommendation

Respond in JSON format:
{{
    "is_valid": true/false,
    "confidence_score": 0-100,
    "extracted_data": {{
        "full_name": "",
        "id_number": "",
        "expiry_date": "",
        "issue_date": "",
        "nationality": ""
    }},
    "fraud_indicators": [],
    "recommendation": "APPROVE/REJECT/MANUAL_REVIEW",
    "reasoning": ""
}}
"""
        
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert document verification AI. Always respond with valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model,
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            return {
                "is_valid": False,
                "confidence_score": 0,
                "extracted_data": {},
                "fraud_indicators": [f"AI Error: {str(e)}"],
                "recommendation": "MANUAL_REVIEW"
            }
    
    def analyze_reputation(self, user_data: Dict) -> Dict:
        """
        Analyze user reputation and performance
        Returns recommendation for action
        """
        prompt = f"""You are an AI reputation monitoring system. Analyze this user's performance:

User Performance Data:
- Total Jobs: {user_data.get('total_jobs', 0)}
- Completed Jobs: {user_data.get('completed_jobs', 0)}
- Cancelled Jobs: {user_data.get('cancelled_jobs', 0)}
- Average Rating: {user_data.get('average_rating', 0)}/5
- Recent Ratings: {user_data.get('recent_ratings', [])}
- Customer Complaints: {user_data.get('complaints', 0)}
- Late Deliveries: {user_data.get('late_deliveries', 0)}

Analyze and provide:
1. Overall performance assessment
2. Risk level (LOW/MEDIUM/HIGH/CRITICAL)
3. Recommended action (NONE/WARNING/SUSPEND/REMOVE)
4. Specific issues identified
5. Improvement suggestions

Respond in JSON format:
{{
    "performance_rating": "EXCELLENT/GOOD/FAIR/POOR",
    "risk_level": "LOW/MEDIUM/HIGH/CRITICAL",
    "reputation_score": 0-100,
    "recommended_action": "NONE/WARNING/SUSPEND/REMOVE",
    "issues": [],
    "improvement_suggestions": [],
    "reasoning": ""
}}
"""
        
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are an AI performance analyst. Always respond with valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model,
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            return {
                "performance_rating": "UNKNOWN",
                "risk_level": "MEDIUM",
                "reputation_score": 50,
                "recommended_action": "MANUAL_REVIEW",
                "issues": [f"AI Error: {str(e)}"],
                "reasoning": "Error during analysis"
            }
    
    def detect_fraud_patterns(self, transaction_history: List[Dict]) -> Dict:
        """
        Detect fraudulent patterns in transaction history
        """
        prompt = f"""Analyze these transactions for fraud patterns:

Transaction History:
{json.dumps(transaction_history, indent=2)}

Look for:
1. Unusual patterns
2. Velocity fraud
3. Geographic anomalies
4. Amount anomalies
5. Account takeover signs

Respond in JSON format:
{{
    "fraud_detected": true/false,
    "confidence": 0-100,
    "fraud_type": "",
    "suspicious_patterns": [],
    "recommendation": "ALLOW/BLOCK/MANUAL_REVIEW",
    "reasoning": ""
}}
"""
        
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a fraud detection AI. Always respond with valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model,
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            return {
                "fraud_detected": False,
                "confidence": 0,
                "suspicious_patterns": [],
                "recommendation": "MANUAL_REVIEW",
                "reasoning": f"Error: {str(e)}"
            }
    
    def generate_chat_response(self, message: str, context: str = "") -> str:
        """
        Generate AI assistant response for customer chat
        """
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": f"""You are CARSPHERE AI Assistant, a helpful automotive marketplace assistant.
                        
Context: {context}

Be friendly, professional, and helpful. Provide accurate information about:
- Spare parts and products
- Mechanic services
- Delivery tracking
- Order status
- Payment methods

Keep responses concise and action-oriented."""
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                model=self.model,
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"I apologize, but I'm having trouble processing your request. Please try again or contact support."


# Singleton instance
groq_client = GroqAIClient()
