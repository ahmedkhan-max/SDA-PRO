import sys
import os
import time
# Import the logic from the other file
from core_agents import LLMInterface, MemoryManager, LiteratureSearchAgent, IdeationAgent, ReviewerAgent

# ANSI Colors for Professional Output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

class ResearchOrchestrator:
    def __init__(self):
        self.llm = LLMInterface()
        self.memory = MemoryManager()
        # Initialize the agents
        self.lit_agent = LiteratureSearchAgent("📚 Librarian", self.llm)
        self.idea_agent = IdeationAgent("💡 Inventor", self.llm)
        self.review_agent = ReviewerAgent("🧐 Critic", self.llm)
        
        # Load previous state (Memory/Checkpointing)
        self.state = self.memory.load_checkpoint() or {
            "step": "START",
            "topic": None,
            "papers": [],
            "candidates": [],
            "selected_project": None
        }

    def run(self, topic: str):
        # 1. Start / Initialization
        if self.state["step"] == "START":
            self.state["topic"] = topic
            print(f"\n{Colors.HEADER}=== 🚀 INITIALIZING NEW RESEARCH CYCLE: {topic} ==={Colors.ENDC}\n")
            self.state["step"] = "LITERATURE_SEARCH"
            self.memory.save_checkpoint(self.state)
        
        # 2. Literature Search
        if self.state["step"] == "LITERATURE_SEARCH":
            print(f"{Colors.CYAN}--- PHASE 1: LITERATURE SEARCH ---{Colors.ENDC}")
            current_topic = self.state.get("topic", topic) 
            papers = self.lit_agent.perform_search(current_topic)
            self.state["papers"] = papers
            self.state["step"] = "IDEATION_TREE"
            self.memory.save_checkpoint(self.state)
            print(f"   {Colors.GREEN}[💾 Memory] Checkpoint saved.{Colors.ENDC}")

        # 3. Ideation
        if self.state["step"] == "IDEATION_TREE":
            print(f"\n{Colors.CYAN}--- PHASE 2: TREE SEARCH IDEATION ---{Colors.ENDC}")
            candidates = self.idea_agent.generate_hypotheses_tree(self.state["papers"])
            self.state["candidates"] = candidates
            self.state["step"] = "REVIEW_SELECTION"
            self.memory.save_checkpoint(self.state)
            print(f"   {Colors.GREEN}[💾 Memory] Checkpoint saved.{Colors.ENDC}")

        # 4. Review
        if self.state["step"] == "REVIEW_SELECTION":
            print(f"\n{Colors.CYAN}--- PHASE 3: AUTOMATED PEER REVIEW ---{Colors.ENDC}")
            winner = self.review_agent.evaluate_and_select(self.state["candidates"])
            self.state["selected_project"] = winner
            self.state["step"] = "COMPLETE"
            self.memory.save_checkpoint(self.state)
            print(f"   {Colors.GREEN}[💾 Memory] Checkpoint saved.{Colors.ENDC}")

        # 5. Finish
        if self.state["step"] == "COMPLETE":
            winner = self.state['selected_project']
            print(f"\n\n{Colors.HEADER}=== 🎉 RESEARCH PROPOSAL FINALIZED ==={Colors.ENDC}")
            print(f"Topic: {self.state['topic']}")
            print(f"Title: {Colors.BOLD}{winner['title']}{Colors.ENDC}")
            print(f"Hypothesis: {winner['hypothesis']}")
            print(f"Final Score: {Colors.GREEN}{winner.get('final_score', 0):.2f}/10{Colors.ENDC}")
            print("==========================================")
            
            # Cleanup for next run so you can run it again immediately
            try:
                os.remove("research_state.json")
            except:
                pass

if __name__ == "__main__":
    system = ResearchOrchestrator()
    # If the file exists from a previous bad run, delete it
    if os.path.exists("research_state.json") and len(sys.argv) > 1 and sys.argv[1] == "--fresh":
        os.remove("research_state.json")
        
    system.run("Autonomous Cyber-Defense Agents")