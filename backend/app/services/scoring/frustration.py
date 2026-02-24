from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
import re


class FrustrationScorer:
    """
    Multi-signal frustration scoring engine.
    
    Formula:
    Frustration Score = (0.30 × Sentiment Volatility) + 
                       (0.25 × Conversation Loop Index) + 
                       (0.15 × User Effort Score) + 
                       (0.15 × Agent Failure Signals) + 
                       (0.10 × Time-to-Resolution Drift) + 
                       (0.05 × Linguistic Stress Markers)
    """
    
    def __init__(self):
        self.weights = {
            "sentiment_volatility": 0.30,
            "loop_index": 0.25,
            "user_effort": 0.15,
            "agent_failure": 0.15,
            "time_drift": 0.10,
            "linguistic_stress": 0.05,
        }
        self.vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
    
    def calculate_frustration_score(
        self,
        events: List[Dict[str, Any]],
        session_start: datetime,
        baseline_resolution_time: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Calculate frustration score from events.
        
        Returns:
            {
                "frustration": float (0-100),
                "velocity": float,
                "components": {
                    "sentiment_volatility": float,
                    "loop_index": float,
                    "user_effort": float,
                    "agent_failure": float,
                    "time_drift": float,
                    "linguistic_stress": float,
                },
                "reasons": List[str],
            }
        """
        if not events:
            return self._empty_score()
        
        # Extract user and agent messages
        user_messages = [
            e for e in events 
            if e.get("type") == "user_message" and e.get("payload", {}).get("text")
        ]
        agent_messages = [
            e for e in events 
            if e.get("type") == "agent_message" and e.get("payload", {}).get("text")
        ]
        
        # Calculate components
        sentiment_volatility = self._calculate_sentiment_volatility(user_messages)
        loop_index = self._calculate_loop_index(user_messages + agent_messages)
        user_effort = self._calculate_user_effort_score(user_messages)
        agent_failure = self._calculate_agent_failure_signals(events)
        time_drift = self._calculate_time_drift(
            session_start, 
            events[-1].get("timestamp", datetime.utcnow()),
            baseline_resolution_time
        )
        linguistic_stress = self._calculate_linguistic_stress(user_messages)
        
        # Weighted sum
        frustration = (
            self.weights["sentiment_volatility"] * sentiment_volatility +
            self.weights["loop_index"] * loop_index +
            self.weights["user_effort"] * user_effort +
            self.weights["agent_failure"] * agent_failure +
            self.weights["time_drift"] * time_drift +
            self.weights["linguistic_stress"] * linguistic_stress
        )
        
        # Clamp to 0-100
        frustration = max(0, min(100, frustration))
        
        # Calculate velocity (rate of change - simplified for MVP)
        velocity = self._calculate_velocity(events)
        
        # Generate reasons
        reasons = self._generate_reasons({
            "sentiment_volatility": sentiment_volatility,
            "loop_index": loop_index,
            "user_effort": user_effort,
            "agent_failure": agent_failure,
            "time_drift": time_drift,
            "linguistic_stress": linguistic_stress,
        })
        
        return {
            "frustration": round(frustration, 2),
            "velocity": round(velocity, 2),
            "components": {
                "sentiment_volatility": round(sentiment_volatility, 2),
                "loop_index": round(loop_index, 2),
                "user_effort": round(user_effort, 2),
                "agent_failure": round(agent_failure, 2),
                "time_drift": round(time_drift, 2),
                "linguistic_stress": round(linguistic_stress, 2),
            },
            "reasons": reasons,
        }
    
    def _calculate_sentiment_volatility(self, messages: List[Dict]) -> float:
        """Calculate sentiment volatility (rate of emotional change)."""
        if len(messages) < 2:
            return 0.0
        
        # Simple sentiment scoring (MVP - can be enhanced with proper NLP)
        sentiments = []
        for msg in messages:
            text = msg.get("payload", {}).get("text", "").lower()
            score = 0.5  # Neutral baseline
            
            # Negative indicators
            negative_words = ["frustrated", "angry", "annoyed", "wrong", "error", "failed", "broken", "terrible", "awful"]
            positive_words = ["thanks", "great", "good", "perfect", "excellent", "helpful"]
            
            neg_count = sum(1 for word in negative_words if word in text)
            pos_count = sum(1 for word in positive_words if word in text)
            
            if neg_count > pos_count:
                score = 0.2 - (neg_count * 0.1)  # More negative
            elif pos_count > neg_count:
                score = 0.8 + (pos_count * 0.05)  # More positive
            
            # Caps and punctuation
            if text.isupper() or "!!!" in text:
                score -= 0.2
            
            sentiments.append(max(0, min(1, score)))
        
        # Calculate volatility (standard deviation of changes)
        if len(sentiments) < 2:
            return 0.0
        
        changes = [abs(sentiments[i] - sentiments[i-1]) for i in range(1, len(sentiments))]
        volatility = np.std(changes) if changes else 0.0
        
        # Scale to 0-100
        return min(100, volatility * 200)
    
    def _calculate_loop_index(self, messages: List[Dict]) -> float:
        """Calculate conversation loop index (semantic repetition)."""
        if len(messages) < 2:
            return 0.0
        
        texts = [msg.get("payload", {}).get("text", "") for msg in messages if msg.get("payload", {}).get("text")]
        
        if len(texts) < 2:
            return 0.0
        
        try:
            # Use TF-IDF for similarity
            tfidf_matrix = self.vectorizer.fit_transform(texts)
            similarities = cosine_similarity(tfidf_matrix)
            
            # Find high similarity pairs (potential loops)
            loop_score = 0.0
            for i in range(len(similarities)):
                for j in range(i+1, len(similarities)):
                    if similarities[i][j] > 0.7:  # High similarity threshold
                        loop_score += similarities[i][j]
            
            # Normalize
            max_pairs = len(texts) * (len(texts) - 1) / 2
            loop_index = (loop_score / max_pairs) * 100 if max_pairs > 0 else 0.0
            
            return min(100, loop_index)
        except:
            # Fallback to simple lexical similarity
            return self._simple_loop_detection(texts)
    
    def _simple_loop_detection(self, texts: List[str]) -> float:
        """Simple lexical-based loop detection."""
        if len(texts) < 2:
            return 0.0
        
        # Check for exact or near-exact repeats
        repeats = 0
        for i in range(len(texts)):
            for j in range(i+1, len(texts)):
                # Simple word overlap
                words_i = set(texts[i].lower().split())
                words_j = set(texts[j].lower().split())
                if len(words_i) > 0 and len(words_j) > 0:
                    overlap = len(words_i & words_j) / max(len(words_i), len(words_j))
                    if overlap > 0.7:
                        repeats += 1
        
        max_pairs = len(texts) * (len(texts) - 1) / 2
        return (repeats / max_pairs * 100) if max_pairs > 0 else 0.0
    
    def _calculate_user_effort_score(self, messages: List[Dict]) -> float:
        """Calculate user effort score (frustration without emotion)."""
        if not messages:
            return 0.0
        
        score = 0.0
        
        # Shorter replies over time
        lengths = [len(msg.get("payload", {}).get("text", "")) for msg in messages]
        if len(lengths) >= 3:
            recent_avg = np.mean(lengths[-3:])
            early_avg = np.mean(lengths[:min(3, len(lengths))])
            if recent_avg < early_avg * 0.5:  # Replies getting much shorter
                score += 30
        
        # "Just fix it" style messages
        for msg in messages[-3:]:  # Last 3 messages
            text = msg.get("payload", {}).get("text", "").lower()
            if any(phrase in text for phrase in ["just fix", "just do", "stop asking", "enough"]):
                score += 20
        
        # Repeating information
        unique_info = set()
        for msg in messages:
            text = msg.get("payload", {}).get("text", "")
            # Simple check for repeated key phrases
            key_phrases = re.findall(r'\b\d{4,}\b|\b[A-Z]{2,}\b', text)  # Numbers, acronyms
            for phrase in key_phrases:
                if phrase in unique_info:
                    score += 10
                unique_info.add(phrase)
        
        return min(100, score)
    
    def _calculate_agent_failure_signals(self, events: List[Dict]) -> float:
        """Calculate agent failure signals from telemetry."""
        score = 0.0
        
        tool_retries = sum(1 for e in events if e.get("type") == "tool_call" and e.get("payload", {}).get("retry", False))
        tool_errors = sum(1 for e in events if e.get("type") == "tool_result" and not e.get("payload", {}).get("success", True))
        apologies = sum(1 for e in events if e.get("type") == "agent_message" and "sorry" in e.get("payload", {}).get("text", "").lower())
        
        # Count hedging language
        hedging = 0
        for e in events:
            if e.get("type") == "agent_message":
                text = e.get("payload", {}).get("text", "").lower()
                if any(word in text for word in ["might", "possibly", "perhaps", "maybe", "could be"]):
                    hedging += 1
        
        # Weighted scoring
        score += min(40, tool_retries * 10)
        score += min(30, tool_errors * 15)
        score += min(20, apologies * 10)
        score += min(10, hedging * 5)
        
        return min(100, score)
    
    def _calculate_time_drift(
        self, 
        session_start: datetime, 
        last_event: datetime,
        baseline: Optional[float] = None
    ) -> float:
        """Calculate time-to-resolution drift."""
        elapsed = (last_event - session_start).total_seconds() / 60  # minutes
        
        if baseline is None:
            baseline = 5.0  # Default 5 minutes
        
        if elapsed > baseline * 2:
            return min(100, ((elapsed - baseline) / baseline) * 50)
        
        return 0.0
    
    def _calculate_linguistic_stress(self, messages: List[Dict]) -> float:
        """Calculate linguistic stress markers."""
        if not messages:
            return 0.0
        
        score = 0.0
        
        for msg in messages[-5:]:  # Last 5 messages
            text = msg.get("payload", {}).get("text", "")
            
            # All caps
            if text.isupper() and len(text) > 5:
                score += 20
            
            # Excessive punctuation
            if text.count("!") > 2 or text.count("?") > 3:
                score += 15
            
            # Multiple question marks or exclamations
            if "???" in text or "!!!" in text:
                score += 10
        
        return min(100, score)
    
    def _calculate_velocity(self, events: List[Dict]) -> float:
        """Calculate frustration velocity (rate of change)."""
        # Simplified - would need historical scores for real velocity
        # For MVP, return 0 (would be calculated from score history)
        return 0.0
    
    def _generate_reasons(self, components: Dict[str, float]) -> List[str]:
        """Generate human-readable reasons for frustration."""
        reasons = []
        
        if components["sentiment_volatility"] > 50:
            reasons.append("Sentiment volatility detected")
        
        if components["loop_index"] > 40:
            reasons.append("Conversation loop detected")
        
        if components["user_effort"] > 30:
            reasons.append("User effort markers present")
        
        if components["agent_failure"] > 30:
            reasons.append("Agent failure signals detected")
        
        if components["time_drift"] > 30:
            reasons.append("Time-to-resolution drift")
        
        if components["linguistic_stress"] > 30:
            reasons.append("Linguistic stress markers")
        
        return reasons if reasons else ["No specific triggers"]
    
    def _empty_score(self) -> Dict[str, Any]:
        """Return empty score structure."""
        return {
            "frustration": 0.0,
            "velocity": 0.0,
            "components": {
                "sentiment_volatility": 0.0,
                "loop_index": 0.0,
                "user_effort": 0.0,
                "agent_failure": 0.0,
                "time_drift": 0.0,
                "linguistic_stress": 0.0,
            },
            "reasons": [],
        }
