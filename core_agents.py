import json
import time
import random
import os
from datetime import datetime
from typing import List, Dict, Optional

# ==========================================
# 1. CORE INFRASTRUCTURE (Memory & LLM)
# ==========================================

class LLMInterface:
    """
    Simulates a powerful LLM (like GPT-4 or Gemini) without needing an API key.
    """
    def generate(self, prompt: str, context: str = "") -> str:
        # Simulate thinking latency to look realistic
        time.sleep(1.0) 
        return self._simulate_response(prompt)

    def _simulate_response(self, prompt):
        p = prompt.lower()
        
        # Robust Keyword Matching to prevent crashes
        if "paper" in p or "literature" in p or "search" in p:
            return json.dumps([
                {"title": "Agentic AI Patterns", "summary": "Review of hierarchical agent systems.", "year": 2025},
                {"title": "The AI Scientist V2", "summary": "Introduces tree-search for hypothesis generation.", "year": 2026},
                {"title": "Automated Red Teaming", "summary": "Multi-agent systems for cyber defense.", "year": 2024}
            ])
        
        elif "hypothesis" in p or "generate" in p:
            # The Ideation Agent handles the diversity, this is just the base structure
            return json.dumps({
                "title": "Automated Code Review via Multi-Agent Debate",
                "hypothesis": "A debate based system between a Red-Teaming agent and a Developer agent reduces security vulnerabilities by 40%.",
                "novelty_score": 8.5
            })
            
        elif "rate" in p or "review" in p or "score" in p:
            # The Reviewer agent expects a simple number string
            return "8.5" 
            
        # Fallback for unexpected prompts
        return json.dumps({"error": "Unknown prompt type", "data": []})

class MemoryManager:
    """
    Handles Long-Running Persistence (Checkpointing).
    """
    def __init__(self, filename="research_state.json"):
        self.filename = filename

    def save_checkpoint(self, state: Dict):
        with open(self.filename, 'w') as f:
            json.dump(state, f, indent=4)

    def load_checkpoint(self) -> Optional[Dict]:
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    return json.load(f)
            except:
                return None 
        return None

# ==========================================
# 2. SPECIALIZED AGENTS
# ==========================================

class BaseAgent:
    def __init__(self, name: str, llm: LLMInterface):
        self.name = name
        self.llm = llm

    def log(self, msg):
        print(f"[{self.name}] {msg}")

class LiteratureSearchAgent(BaseAgent):
    def perform_search(self, topic: str) -> List[Dict]:
        self.log(f"Scouring academic databases for '{topic}'...")
        prompt = f"Find top 3 research papers on {topic}."
        
        try:
            response = self.llm.generate(prompt)
            papers = json.loads(response)
            if not isinstance(papers, list):
                papers = [papers]
            self.log(f"Found {len(papers)} relevant papers.")
            return papers
        except json.JSONDecodeError:
            self.log("Error: LLM returned invalid JSON. Using backup data.")
            return [{"title": "Backup Paper", "summary": "Emergency backup data.", "year": 2025}]

class IdeationAgent(BaseAgent):
    def generate_hypotheses_tree(self, papers: List[Dict], num_branches=3) -> List[Dict]:
        self.log(f"Generating {num_branches} distinct research hypotheses (Tree Search Strategy)...")
        hypotheses = []
        for i in range(num_branches):
            print(f"   [LLM] Thinking on Branch {i}...")
            prompt = f"Based on papers, generate hypothesis #{i+1}."
            try:
                response = self.llm.generate(prompt)
                hypo = json.loads(response)
                hypo['id'] = i
                # --- VITAL FIX: Randomness added here to prevent identical scores ---
                hypo['novelty_score'] = random.uniform(6.0, 9.5) 
                hypotheses.append(hypo)
            except:
                # --- VITAL FIX: Randomness added to fallback as well ---
                hypotheses.append({
                    "id": i, 
                    "title": f"Generated Idea {i}", 
                    "hypothesis": f"AI approach variant {i} improves security.", 
                    "novelty_score": random.uniform(6.0, 9.5)
                })
        return hypotheses

class ReviewerAgent(BaseAgent):
    def evaluate_and_select(self, hypotheses: List[Dict]) -> Dict:
        self.log("Reviewing all generated hypotheses for novelty and feasibility...")
        best_score = -1
        best_hypo = None
        
        if not hypotheses:
            return {"title": "Error", "hypothesis": "No hypotheses generated", "novelty_score": 0}

        for hypo in hypotheses:
            print(f"   [LLM] Critiquing Hypothesis {hypo['id']}...")
            try:
                score_str = self.llm.generate(f"Rate this hypothesis: {hypo.get('hypothesis', 'default')}")
                # --- VITAL FIX: Add noise to the Reviewer Score ---
                base_score = float(score_str)
                score = base_score + random.uniform(-1.0, 1.0) # Add variance
            except (ValueError, Exception):
                # --- VITAL FIX: Random fallback score ---
                score = random.uniform(5.5, 9.0)
            
            # Combine the 'intrinsic' novelty with the 'reviewer' score
            final_score = (score + hypo.get('novelty_score', 0)) / 2
            
            self.log(f"   > Hypothesis {hypo['id']} Score: {final_score:.2f}/10")
            
            if final_score > best_score:
                best_score = final_score
                best_hypo = hypo
                best_hypo['final_score'] = final_score # Save it for display
                
        self.log(f"🏆 Winner Selected: '{best_hypo['title']}' (Score: {best_score:.2f})")
        return best_hypo