"""
Initialize the vector database with sample sign language data
"""
import json
from pathlib import Path
from rag_engine import get_rag_engine

# Sample ISL (Indian Sign Language) signs
SAMPLE_SIGNS = [
    # Greetings
    {
        "gloss": "HELLO",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/4CAF50/FFFFFF?text=HELLO",
        "type": "image",
        "handshape": "open-palm",
        "motion": "wave-side-to-side",
        "description": "Wave hand with open palm to greet someone"
    },
    {
        "gloss": "GOODBYE",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/FF5722/FFFFFF?text=GOODBYE",
        "type": "image",
        "handshape": "open-palm",
        "motion": "wave-forward",
        "description": "Wave hand forward while opening and closing palm"
    },
    {
        "gloss": "GOOD-MORNING",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/FFC107/000000?text=GOOD+MORNING",
        "type": "image",
        "handshape": "flat-hand",
        "motion": "sunrise-gesture",
        "description": "Gesture representing the rising sun"
    },
    
    # Gratitude
    {
        "gloss": "THANK-YOU",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/9C27B0/FFFFFF?text=THANK-YOU",
        "type": "image",
        "handshape": "flat-palm",
        "motion": "chin-forward",
        "description": "Touch fingers to chin and move hand forward toward the person"
    },
    {
        "gloss": "THANK",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/9C27B0/FFFFFF?text=THANK",
        "type": "image",
        "handshape": "flat-palm",
        "motion": "chin-forward",
        "description": "Similar to THANK-YOU, touch chin and move forward"
    },
    {
        "gloss": "WELCOME",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/00BCD4/FFFFFF?text=WELCOME",
        "type": "image",
        "handshape": "open-arms",
        "motion": "embrace-gesture",
        "description": "Open arms in welcoming gesture"
    },
    
    # Pronouns
    {
        "gloss": "I",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/3F51B5/FFFFFF?text=I",
        "type": "image",
        "handshape": "index-finger",
        "motion": "point-to-self",
        "description": "Point index finger to oneself"
    },
    {
        "gloss": "YOU",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/3F51B5/FFFFFF?text=YOU",
        "type": "image",
        "handshape": "index-finger",
        "motion": "point-forward",
        "description": "Point index finger toward the person"
    },
    {
        "gloss": "WE",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/3F51B5/FFFFFF?text=WE",
        "type": "image",
        "handshape": "index-finger",
        "motion": "circular-pointing",
        "description": "Point to self and circle around to include others"
    },
    {
        "gloss": "THEY",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/3F51B5/FFFFFF?text=THEY",
        "type": "image",
        "handshape": "index-finger",
        "motion": "sweep-gesture",
        "description": "Sweep hand to indicate a group of people"
    },
    
    # Common verbs
    {
        "gloss": "LOVE",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/E91E63/FFFFFF?text=LOVE",
        "type": "image",
        "handshape": "crossed-arms",
        "motion": "hug-self",
        "description": "Cross arms over chest as if hugging oneself"
    },
    {
        "gloss": "LIKE",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/E91E63/FFFFFF?text=LIKE",
        "type": "image",
        "handshape": "thumbs-up",
        "motion": "upward-thumb",
        "description": "Thumbs up gesture"
    },
    {
        "gloss": "WANT",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/FF9800/FFFFFF?text=WANT",
        "type": "image",
        "handshape": "claw-hands",
        "motion": "pull-toward",
        "description": "Hands in claw shape pulling toward body"
    },
    {
        "gloss": "NEED",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/FF9800/FFFFFF?text=NEED",
        "type": "image",
        "handshape": "bent-index",
        "motion": "downward-movement",
        "description": "Bent index finger moving down firmly"
    },
    {
        "gloss": "HELP",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/2196F3/FFFFFF?text=HELP",
        "type": "image",
        "handshape": "fist-on-palm",
        "motion": "lift-up",
        "description": "One fist on flat palm, lift together"
    },
    {
        "gloss": "KNOW",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/673AB7/FFFFFF?text=KNOW",
        "type": "image",
        "handshape": "flat-hand",
        "motion": "tap-temple",
        "description": "Tap side of forehead with flat hand"
    },
    {
        "gloss": "THINK",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/673AB7/FFFFFF?text=THINK",
        "type": "image",
        "handshape": "index-finger",
        "motion": "circle-temple",
        "description": "Index finger circling near temple"
    },
    {
        "gloss": "EAT",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/8BC34A/FFFFFF?text=EAT",
        "type": "image",
        "handshape": "pinched-fingers",
        "motion": "to-mouth",
        "description": "Pinched fingers moving to mouth repeatedly"
    },
    {
        "gloss": "DRINK",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/8BC34A/FFFFFF?text=DRINK",
        "type": "image",
        "handshape": "c-shape",
        "motion": "tilt-to-mouth",
        "description": "C-shaped hand tilting toward mouth like holding a cup"
    },
    {
        "gloss": "GO",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/607D8B/FFFFFF?text=GO",
        "type": "image",
        "handshape": "index-fingers",
        "motion": "forward-movement",
        "description": "Index fingers pointing forward and moving"
    },
    {
        "gloss": "COME",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/607D8B/FFFFFF?text=COME",
        "type": "image",
        "handshape": "index-fingers",
        "motion": "toward-body",
        "description": "Index fingers beckoning toward body"
    },
    
    # Family
    {
        "gloss": "MOTHER",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/E91E63/FFFFFF?text=MOTHER",
        "type": "image",
        "handshape": "thumb-to-chin",
        "motion": "tap-chin",
        "description": "Thumb touching chin"
    },
    {
        "gloss": "FATHER",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/1976D2/FFFFFF?text=FATHER",
        "type": "image",
        "handshape": "thumb-to-forehead",
        "motion": "tap-forehead",
        "description": "Thumb touching forehead"
    },
    {
        "gloss": "FAMILY",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/9C27B0/FFFFFF?text=FAMILY",
        "type": "image",
        "handshape": "f-shape-hands",
        "motion": "circle-together",
        "description": "Both hands in F-shape circling to form a circle"
    },
    
    # Common words
    {
        "gloss": "HOME",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/795548/FFFFFF?text=HOME",
        "type": "image",
        "handshape": "flat-hands",
        "motion": "roof-shape",
        "description": "Hands forming roof shape"
    },
    {
        "gloss": "SCHOOL",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/00BCD4/FFFFFF?text=SCHOOL",
        "type": "image",
        "handshape": "clap-hands",
        "motion": "clapping",
        "description": "Clap hands together multiple times"
    },
    {
        "gloss": "WORK",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/FF5722/FFFFFF?text=WORK",
        "type": "image",
        "handshape": "fist",
        "motion": "hammering",
        "description": "Fist making hammering motion"
    },
    {
        "gloss": "WATER",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/2196F3/FFFFFF?text=WATER",
        "type": "image",
        "handshape": "w-shape",
        "motion": "tap-chin",
        "description": "W-shaped hand tapping chin"
    },
    {
        "gloss": "FOOD",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/4CAF50/FFFFFF?text=FOOD",
        "type": "image",
        "handshape": "flat-o",
        "motion": "to-mouth",
        "description": "Flat O-hand moving to mouth"
    },
    
    # Emotions
    {
        "gloss": "HAPPY",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/FFEB3B/000000?text=HAPPY",
        "type": "image",
        "handshape": "open-hands",
        "motion": "up-chest",
        "description": "Open hands brushing up chest repeatedly"
    },
    {
        "gloss": "SAD",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/9E9E9E/FFFFFF?text=SAD",
        "type": "image",
        "handshape": "drooping-hands",
        "motion": "down-face",
        "description": "Hands drooping down in front of face"
    },
    {
        "gloss": "ANGRY",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/F44336/FFFFFF?text=ANGRY",
        "type": "image",
        "handshape": "claw-hand",
        "motion": "scrunch-face",
        "description": "Claw hand in front of face, tense expression"
    },
    
    # Question words
    {
        "gloss": "WHAT",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/FF9800/FFFFFF?text=WHAT",
        "type": "image",
        "handshape": "shrug",
        "motion": "palms-up",
        "description": "Palms up, shoulders shrugged"
    },
    {
        "gloss": "WHERE",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/FF9800/FFFFFF?text=WHERE",
        "type": "image",
        "handshape": "index-finger",
        "motion": "side-to-side",
        "description": "Index finger waving side to side"
    },
    {
        "gloss": "WHEN",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/FF9800/FFFFFF?text=WHEN",
        "type": "image",
        "handshape": "index-fingers",
        "motion": "circle-motion",
        "description": "Index fingers in circular motion"
    },
    {
        "gloss": "WHO",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/FF9800/FFFFFF?text=WHO",
        "type": "image",
        "handshape": "index-finger",
        "motion": "circle-lips",
        "description": "Index finger circling near lips"
    },
    {
        "gloss": "HOW",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/FF9800/FFFFFF?text=HOW",
        "type": "image",
        "handshape": "curved-hands",
        "motion": "rotate-wrists",
        "description": "Curved hands rotating at wrists"
    },
    
    # Common adjectives
    {
        "gloss": "GOOD",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/4CAF50/FFFFFF?text=GOOD",
        "type": "image",
        "handshape": "flat-hand",
        "motion": "chin-outward",
        "description": "Flat hand from chin moving outward"
    },
    {
        "gloss": "BAD",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/F44336/FFFFFF?text=BAD",
        "type": "image",
        "handshape": "flat-hand",
        "motion": "chin-down",
        "description": "Flat hand from chin flipping down"
    },
    {
        "gloss": "BIG",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/9C27B0/FFFFFF?text=BIG",
        "type": "image",
        "handshape": "l-hands",
        "motion": "spread-apart",
        "description": "L-shaped hands spreading apart"
    },
    {
        "gloss": "SMALL",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/9C27B0/FFFFFF?text=SMALL",
        "type": "image",
        "handshape": "flat-hands",
        "motion": "pinch-together",
        "description": "Flat hands pinching close together"
    },
    
    # Time
    {
        "gloss": "TODAY",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/00BCD4/FFFFFF?text=TODAY",
        "type": "image",
        "handshape": "y-hands",
        "motion": "double-tap-down",
        "description": "Y-shaped hands tapping down twice"
    },
    {
        "gloss": "TOMORROW",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/00BCD4/FFFFFF?text=TOMORROW",
        "type": "image",
        "handshape": "a-hand",
        "motion": "forward-from-cheek",
        "description": "A-hand moving forward from cheek"
    },
    {
        "gloss": "YESTERDAY",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/00BCD4/FFFFFF?text=YESTERDAY",
        "type": "image",
        "handshape": "a-hand",
        "motion": "back-from-cheek",
        "description": "A-hand moving backward from cheek"
    },
    
    # Others
    {
        "gloss": "YES",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/4CAF50/FFFFFF?text=YES",
        "type": "image",
        "handshape": "fist",
        "motion": "nod-down",
        "description": "Fist nodding up and down"
    },
    {
        "gloss": "NO",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/F44336/FFFFFF?text=NO",
        "type": "image",
        "handshape": "index-middle",
        "motion": "snap-together",
        "description": "Index and middle finger snapping to thumb"
    },
    {
        "gloss": "PLEASE",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/2196F3/FFFFFF?text=PLEASE",
        "type": "image",
        "handshape": "flat-hand",
        "motion": "circle-chest",
        "description": "Flat hand circling on chest"
    },
    {
        "gloss": "SORRY",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/FF5722/FFFFFF?text=SORRY",
        "type": "image",
        "handshape": "fist",
        "motion": "circle-chest",
        "description": "Fist circling on chest"
    },
    {
        "gloss": "ALL",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/673AB7/FFFFFF?text=ALL",
        "type": "image",
        "handshape": "open-hand",
        "motion": "sweep-around",
        "description": "Open hand sweeping in circular motion"
    },
    
    # Numbers
    {
        "gloss": "ONE",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/3F51B5/FFFFFF?text=ONE",
        "type": "image",
        "handshape": "index-finger",
        "motion": "up",
        "description": "Index finger pointing up"
    },
    {
        "gloss": "TWO",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/3F51B5/FFFFFF?text=TWO",
        "type": "image",
        "handshape": "index-middle",
        "motion": "up",
        "description": "Index and middle finger pointing up"
    },
    {
        "gloss": "THREE",
        "language": "ISL",
        "illustration_url": "https://via.placeholder.com/300x300/3F51B5/FFFFFF?text=THREE",
        "type": "image",
        "handshape": "three-fingers",
        "motion": "up",
        "description": "Thumb, index, and middle finger up"
    },
]


def initialize_database():
    """Initialize the database with sample signs"""
    print("="*60)
    print("Initializing Sign Language RAG Database")
    print("="*60)
    
    # Get RAG engine
    rag_engine = get_rag_engine()
    
    # Check if database already has data
    current_count = rag_engine.vector_store.get_count()
    print(f"\nCurrent database size: {current_count} signs")
    
    if current_count > 0:
        response = input("\nDatabase already contains signs. Clear and reinitialize? (yes/no): ")
        if response.lower() in ['yes', 'y']:
            print("Clearing database...")
            rag_engine.vector_store.clear_all()
        else:
            print("Keeping existing data. Adding new signs...")
    
    # Add sample signs
    print(f"\nAdding {len(SAMPLE_SIGNS)} sample ISL signs...")
    added_ids = rag_engine.add_signs_batch(SAMPLE_SIGNS)
    
    print(f"\n✅ Successfully initialized database!")
    print(f"Total signs in database: {rag_engine.vector_store.get_count()}")
    
    # Show stats
    stats = rag_engine.get_database_stats()
    print(f"\nDatabase Statistics:")
    print(f"- Total signs: {stats['total_signs']}")
    print(f"- Languages: {list(stats['languages'].keys())}")
    print(f"\nAvailable glosses:")
    glosses = rag_engine.list_all_glosses()
    for i, gloss in enumerate(glosses, 1):
        print(f"  {i}. {gloss}")
    
    print("\n" + "="*60)
    print("Database initialization complete!")
    print("Run 'streamlit run app.py' to start the web interface")
    print("="*60)


if __name__ == "__main__":
    initialize_database()


