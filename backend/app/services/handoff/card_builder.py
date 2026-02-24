from typing import Dict, List, Any, Optional
from datetime import datetime
from app.core.config import settings


class HandoffCardBuilder:
    """
    Generates human-optimized cognitive briefs (Handoff Cards).
    
    The card is designed for human agents to act in <10 seconds
    without asking "How can I help you?"
    """
    
    def build_card(
        self,
        session_id: str,
        events: List[Dict[str, Any]],
        scores: List[Dict[str, Any]],
        trigger_reasons: List[str],
        frustration_at_trigger: float,
    ) -> Dict[str, Any]:
        """
        Build a handoff card from session data.
        
        Returns:
            {
                "user_goal": str,
                "summary": str,
                "tried": List[Dict],
                "failed": List[Dict],
                "avoid_repeats": List[str],
                "suggested_opening": str,
                "tool_trace": List[Dict],
                "sparkline": List[float],
            }
        """
        # Extract user goal
        user_goal = self._extract_user_goal(events)
        
        # Build summary
        summary = self._build_summary(events, trigger_reasons)
        
        # What AI tried
        tried = self._extract_ai_attempts(events)
        
        # What didn't work
        failed = self._extract_failures(events)
        
        # What to avoid repeating
        avoid_repeats = self._extract_avoid_repeats(events, failed)
        
        # Suggested opening sentence
        suggested_opening = self._generate_opening(
            user_goal, 
            trigger_reasons, 
            tried, 
            failed
        )
        
        # Tool trace
        tool_trace = self._extract_tool_trace(events)
        
        # Sparkline data (frustration scores over time)
        sparkline = [s.get("frustration", 0) for s in scores[-15:]]  # Last 15 scores
        
        return {
            "user_goal": user_goal[:settings.HANDOFF_CARD_MAX_LENGTH] if user_goal else None,
            "summary": summary[:settings.HANDOFF_CARD_MAX_LENGTH],
            "tried": tried,
            "failed": failed,
            "avoid_repeats": avoid_repeats,
            "suggested_opening": suggested_opening[:settings.HANDOFF_SUGGESTED_OPENING_MAX_LENGTH],
            "tool_trace": tool_trace,
            "sparkline": sparkline,
        }
    
    def _extract_user_goal(self, events: List[Dict]) -> Optional[str]:
        """Extract user's inferred goal from conversation."""
        user_messages = [
            e for e in events 
            if e.get("type") == "user_message" and e.get("payload", {}).get("text")
        ]
        
        if not user_messages:
            return None
        
        # Use first substantial user message as goal
        for msg in user_messages[:3]:  # Check first 3 messages
            text = msg.get("payload", {}).get("text", "").strip()
            if len(text) > 20:  # Substantial message
                # Clean up and summarize
                if len(text) > 200:
                    return text[:197] + "..."
                return text
        
        return None
    
    def _build_summary(
        self, 
        events: List[Dict], 
        trigger_reasons: List[str]
    ) -> str:
        """Build a concise summary of the session."""
        user_msg_count = sum(1 for e in events if e.get("type") == "user_message")
        agent_msg_count = sum(1 for e in events if e.get("type") == "agent_message")
        tool_calls = sum(1 for e in events if e.get("type") == "tool_call")
        
        summary_parts = [
            f"User exchanged {user_msg_count} messages with the AI assistant.",
        ]
        
        if tool_calls > 0:
            summary_parts.append(f"AI attempted {tool_calls} tool operations.")
        
        if trigger_reasons:
            primary_reason = trigger_reasons[0] if trigger_reasons else "Unknown trigger"
            summary_parts.append(f"Handoff triggered due to: {primary_reason.lower()}.")
        
        return " ".join(summary_parts)
    
    def _extract_ai_attempts(self, events: List[Dict]) -> List[Dict]:
        """Extract what the AI tried to do."""
        attempts = []
        
        for event in events:
            if event.get("type") == "tool_call":
                tool_name = event.get("payload", {}).get("tool_name", "Unknown tool")
                tool_params = event.get("payload", {}).get("parameters", {})
                attempts.append({
                    "action": f"Called {tool_name}",
                    "parameters": tool_params,
                    "timestamp": event.get("timestamp"),
                    "success": None,  # Will be updated by tool_result
                })
            elif event.get("type") == "agent_message":
                text = event.get("payload", {}).get("text", "")
                if len(text) > 10:  # Substantial message
                    attempts.append({
                        "action": "Sent message to user",
                        "text_preview": text[:100] + "..." if len(text) > 100 else text,
                        "timestamp": event.get("timestamp"),
                        "success": True,
                    })
        
        # Update success status from tool results
        for attempt in attempts:
            if attempt.get("action", "").startswith("Called"):
                # Find corresponding tool_result
                for event in events:
                    if event.get("type") == "tool_result":
                        if event.get("payload", {}).get("tool_name") in attempt.get("action", ""):
                            attempt["success"] = event.get("payload", {}).get("success", False)
                            break
        
        return attempts[-10:]  # Last 10 attempts
    
    def _extract_failures(self, events: List[Dict]) -> List[Dict]:
        """Extract what didn't work."""
        failures = []
        
        # Tool failures
        for event in events:
            if event.get("type") == "tool_result":
                payload = event.get("payload", {})
                if not payload.get("success", True):
                    failures.append({
                        "type": "tool_error",
                        "tool": payload.get("tool_name", "Unknown"),
                        "error": payload.get("error", "Unknown error"),
                        "timestamp": event.get("timestamp"),
                    })
        
        # Repeated questions (potential failure)
        user_messages = [
            e.get("payload", {}).get("text", "") 
            for e in events 
            if e.get("type") == "user_message"
        ]
        
        # Check for user repeating same question
        if len(user_messages) >= 2:
            last_two = user_messages[-2:]
            if self._similar_messages(last_two[0], last_two[1]):
                failures.append({
                    "type": "user_repetition",
                    "description": "User repeated similar question",
                    "timestamp": events[-1].get("timestamp"),
                })
        
        return failures
    
    def _extract_avoid_repeats(
        self, 
        events: List[Dict], 
        failures: List[Dict]
    ) -> List[str]:
        """Extract what to avoid repeating."""
        avoid = []
        
        # From failures
        for failure in failures:
            if failure.get("type") == "tool_error":
                tool = failure.get("tool", "Unknown")
                avoid.append(f"Repeating failed {tool} operation")
            elif failure.get("type") == "user_repetition":
                avoid.append("Asking user to repeat information")
        
        # Check for repeated agent actions
        agent_messages = [
            e.get("payload", {}).get("text", "") 
            for e in events 
            if e.get("type") == "agent_message"
        ]
        
        if len(agent_messages) >= 2:
            # Check if last two messages are similar
            if self._similar_messages(agent_messages[-2], agent_messages[-1]):
                avoid.append("Repeating same explanation or question")
        
        # Check for apologies (indicates something went wrong)
        apologies = [
            e for e in events 
            if e.get("type") == "agent_message" 
            and "sorry" in e.get("payload", {}).get("text", "").lower()
        ]
        if len(apologies) > 1:
            avoid.append("Multiple apologies (indicates repeated issues)")
        
        return avoid if avoid else ["No specific patterns to avoid"]
    
    def _generate_opening(
        self,
        user_goal: Optional[str],
        trigger_reasons: List[str],
        tried: List[Dict],
        failed: List[Dict],
    ) -> str:
        """Generate suggested opening sentence for human agent."""
        parts = []
        
        if user_goal:
            # Extract key phrase from goal
            goal_phrase = user_goal.split(".")[0][:50] if "." in user_goal else user_goal[:50]
            parts.append(f"I can see you've been trying to {goal_phrase.lower()}")
        
        # Add context about what went wrong
        if "loop" in " ".join(trigger_reasons).lower():
            parts.append("and the system kept looping")
        elif failed:
            parts.append("and encountered some technical issues")
        else:
            parts.append("and the assistant wasn't able to fully resolve it")
        
        parts.append("— I've got the full context and can fix this properly.")
        
        return " ".join(parts)
    
    def _extract_tool_trace(self, events: List[Dict]) -> List[Dict]:
        """Extract tool call trace."""
        trace = []
        
        for event in events:
            if event.get("type") == "tool_call":
                trace.append({
                    "tool": event.get("payload", {}).get("tool_name"),
                    "parameters": event.get("payload", {}).get("parameters"),
                    "timestamp": event.get("timestamp"),
                })
            elif event.get("type") == "tool_result":
                # Update last tool call with result
                if trace:
                    trace[-1]["result"] = event.get("payload", {}).get("result")
                    trace[-1]["success"] = event.get("payload", {}).get("success", True)
        
        return trace
    
    def _similar_messages(self, msg1: str, msg2: str) -> bool:
        """Check if two messages are similar (simple heuristic)."""
        words1 = set(msg1.lower().split())
        words2 = set(msg2.lower().split())
        
        if not words1 or not words2:
            return False
        
        overlap = len(words1 & words2) / max(len(words1), len(words2))
        return overlap > 0.6  # 60% word overlap
