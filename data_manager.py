import json
import random
import os

# Define paths relative to this file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
THEMES_PATH = os.path.join(DATA_DIR, 'themes.json')

def load_themes():
    """Loads the themes data from the JSON file."""
    try:
        with open(THEMES_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"Could not find themes file at {THEMES_PATH}")

def get_random_selection():
    """
    Selects a random Theme, Topic, and Subtopic.
    Returns a dictionary with the selection details.
    """
    themes = load_themes()
    
    if not themes:
        raise ValueError("Themes data is empty")

    # 1. Select a random Theme
    selected_theme_obj = random.choice(themes)
    theme_name = selected_theme_obj['theme']
    
    # 2. Select a random Topic within that Theme
    topics = selected_theme_obj.get('topics', [])
    if not topics:
        # Fallback if a theme has no topics (shouldn't happen with valid data)
        return get_random_selection()
        
    selected_topic_obj = random.choice(topics)
    topic_name = selected_topic_obj['name']
    
    # 3. Select a random Subtopic
    subtopics = selected_topic_obj.get('subtopics', [])
    # Some topics might not have subtopics, but per the JSON structure they seem to.
    # If strictly required, we pick one.
    subtopic_name = random.choice(subtopics) if subtopics else None
    
    return {
        "theme": theme_name,
        "topic": topic_name,
        "subtopic": subtopic_name,
        "vocab_categories": selected_topic_obj.get('vocab_categories', [])
    }

def get_vocab_for_categories(categories, limit=20):
    """
    Retrieves a random sample of vocabulary words for the given categories.
    """
    if not categories:
        return []
        
    vocab_path = os.path.join(DATA_DIR, 'vocab.json')
    try:
        with open(vocab_path, 'r', encoding='utf-8') as f:
            all_vocab = json.load(f)
    except FileNotFoundError:
        return []

    # Filter vocab by categories
    relevant_vocab = [
        item for item in all_vocab 
        if item.get('category') in categories
    ]
    
    if not relevant_vocab:
        return []
        
    # Return a random sample if list is too long, to avoid huge prompts
    if len(relevant_vocab) > limit:
        return random.sample(relevant_vocab, limit)
    
    return relevant_vocab

if __name__ == "__main__":
    # Simple test when running directly
    try:
        selection = get_random_selection()
        print("Random Selection:")
        print(json.dumps(selection, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Error: {e}")
