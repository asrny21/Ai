from typing import List, Set, Dict, Optional
import re

class LogicEngine:
    def __init__(self):
        self.clue_to_trait_map = {
            "footprints in the wrong direction": "footprints_wrong_direction",
            "half-eaten snacks": "half_eaten_snacks",
            "broken items": "broken_items",
            "signs of hiding under rocks": "hiding_under_rocks",
            "cracked helmet pieces": "cracked_helmet",
            "acorn shells or science gear": "acorn_shells",
            "karate damage": "karate_damage",
            "rope or lasso marks": "rope_marks",
            "snapped clarinet reeds": "clarinet_reeds",
            "noise complaints": "noise_complaints",
            "angry footprints": "angry_footprints",
            "paint stains or music sheets": "paint_stains",
            "coin trails or empty vaults": "coin_trails",
            "claw marks": "claw_marks",
            "torn receipts": "torn_receipts",
            "smell of chum or krabby patty": "krabby_patty_smell",
            "broken steering wheels": "broken_steering_wheels",
            "inflated fish odor or puff scales": "puff_scales",
            "failed test papers": "failed_test_papers",
            "tire marks and panic notes": "tire_marks",
            "tiny footprints": "tiny_footprints",
            "broken microchips or blueprints": "broken_microchips",
            "green slime": "green_slime",
            "parts of karen (computer wife)": "karen_parts"
        }
        
        # Inverse mapping for trait to clue
        self.trait_to_clue_map = {v: k for k, v in self.clue_to_trait_map.items()}

        # Map of suspects with their possible traits
        self.suspect_traits_map = {
            "Patrick Star": ["footprints_wrong_direction", "half_eaten_snacks", "broken_items", "hiding_under_rocks"],
            "Sandy Cheeks": ["cracked_helmet", "acorn_shells", "karate_damage", "rope_marks"],
            "Squidward Tentacles": ["clarinet_reeds", "noise_complaints", "angry_footprints", "paint_stains"],
            "Mr. Krabs": ["coin_trails", "claw_marks", "torn_receipts", "krabby_patty_smell"],
            "Mrs. Puff": ["broken_steering_wheels", "puff_scales", "failed_test_papers", "tire_marks"],
            "Plankton": ["tiny_footprints", "broken_microchips", "green_slime", "karen_parts"]
        }
        
        # Telltale signs of guilt in interrogation answers
        self.guilty_answers = [
            "Nope, didn't hear a thing!",
            "Uh… I think he was sleeping?",
            "No, I've never seen it."
        ]
    
    def extract_trait_from_clue(self, clue: str) -> Optional[str]:
        """Extract the trait from a clue statement."""
        clue = clue.lower()
        
        # Find matching trait
        for clue_text, trait in self.clue_to_trait_map.items():
            if clue_text.lower() in clue:
                return trait
        return None
    
    def analyze_clues(self, clues: List[str]) -> Set[str]:
        """Analyze a list of clues and return the set of required traits."""
        required_traits = set()
        for clue in clues:
            trait = self.extract_trait_from_clue(clue)
            if trait:
                required_traits.add(trait)
        return required_traits
    
    def can_eliminate_suspect(self, suspect: Dict, required_traits: Set[str]) -> bool:
        """Determine if a suspect can be eliminated based on required traits."""
        suspect_traits = set(suspect['traits'])
        
        # A suspect can be eliminated if they don't have ALL required traits
        return not required_traits.issubset(suspect_traits)
    
    def get_matching_suspects(self, suspects: List[Dict], required_traits: Set[str]) -> List[Dict]:
        """Get a list of suspects that match all required traits."""
        return [
            suspect for suspect in suspects
            if not self.can_eliminate_suspect(suspect, required_traits)
        ]
    
    def get_suspect_elimination_reason(self, suspect: Dict, required_traits: Set[str]) -> Optional[str]:
        """Get the reason why a suspect can be eliminated."""
        suspect_traits = set(suspect['traits'])
        missing_traits = required_traits - suspect_traits
        
        if missing_traits:
            missing_clues = [self.trait_to_clue_map[trait].capitalize() for trait in missing_traits]
            return f"{suspect['name']} cannot be the culprit because they don't match these clues: {', '.join(missing_clues)}"
        return None
    
    def analyze_suspect_traits(self, suspect: Dict) -> str:
        """Get a human-readable description of a suspect's traits."""
        trait_descriptions = [self.trait_to_clue_map[trait].capitalize() for trait in suspect['traits']]
        result = f"{suspect['name']} has these traits: {', '.join(trait_descriptions)}"
        
        # Add interrogation results if available
        if 'interrogation' in suspect:
            result += "\n\nInterrogation Results:"
            for qa in suspect['interrogation']:
                result += f"\nQ: {qa['question']}\nA: {qa['answer']}"
                
                # Add detective's analysis for suspicious answers
                if qa['answer'] in self.guilty_answers:
                    result += "\n   This answer seems suspicious!"
        
        return result
    
    def analyze_interrogation(self, suspect: Dict) -> Dict:
        """Analyze interrogation responses for signs of guilt."""
        if 'interrogation' not in suspect:
            return {'suspicious_count': 0, 'suspicious_answers': []}
            
        suspicious_answers = []
        for qa in suspect['interrogation']:
            if qa['answer'] in self.guilty_answers:
                suspicious_answers.append(qa)
                
        return {
            'suspicious_count': len(suspicious_answers),
            'suspicious_answers': suspicious_answers
        }
    
    def get_deduction_summary(self, clues: List[str], suspects: List[Dict]) -> str:
        """Get a summary of the current deduction state."""
        required_traits = self.analyze_clues(clues)
        matching_suspects = self.get_matching_suspects(suspects, required_traits)
        
        summary = []
        summary.append("Sponge Pop's Investigation Status:")
        summary.append(f"Collected Clues ({len(clues)}):")
        for clue in clues:
            summary.append(f"- {clue}")
        
        summary.append("\nEvidence Points To:")
        for trait in required_traits:
            summary.append(f"- {self.trait_to_clue_map[trait].capitalize()}")
        
        summary.append("\nSuspect Analysis:")
        for suspect in suspects:
            # Add interrogation analysis if available
            interrogation_info = ""
            if 'interrogation' in suspect:
                analysis = self.analyze_interrogation(suspect)
                if analysis['suspicious_count'] > 0:
                    interrogation_info = f" (Gave {analysis['suspicious_count']} suspicious answers!)"
            
            if suspect in matching_suspects:
                summary.append(f"✓ {suspect['name']}{interrogation_info}")
            else:
                reason = self.get_suspect_elimination_reason(suspect, required_traits)
                summary.append(f"✗ {reason}")
        
        if len(matching_suspects) == 1:
            summary.append(f"\nConclusion: {matching_suspects[0]['name']} is the most likely culprit!")
        elif len(matching_suspects) == 0:
            summary.append("\nWarning: No suspects match all the clues! There might be a contradiction in the evidence.")
        else:
            summary.append(f"\nNote: {len(matching_suspects)} suspects still match the clues. More investigation needed.")
        
        return "\n".join(summary) 