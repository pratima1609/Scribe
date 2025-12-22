"""
Quick Start Script for Sign Language RAG Model
Interactive demo to showcase the system
"""
from rag_engine import get_rag_engine
import json


def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)


def print_sign_result(sign):
    """Print a single sign result"""
    print(f"\n  🤟 Sign: {sign['gloss']}")
    print(f"     Language: {sign['language']}")
    print(f"     Match: {sign['similarity']:.1%}")
    print(f"     Handshape: {sign.get('handshape', 'N/A')}")
    print(f"     Motion: {sign.get('motion', 'N/A')}")
    print(f"     Illustration: {sign['illustration_url'][:50]}...")
    if sign.get('description'):
        print(f"     Description: {sign['description']}")


def demo_search(rag, query):
    """Run a demo search"""
    print(f"\n📝 Input: \"{query}\"")
    print("─" * 70)
    
    result = rag.retrieve_signs(query)
    
    print(f"\n✨ Gloss Conversion: {result['gloss_string']}")
    print(f"📊 Results: {result['found_count']} found, {result['missing_count']} missing")
    
    if result['found_signs']:
        print(f"\n✅ Found Signs:")
        for sign in result['found_signs']:
            print_sign_result(sign)
    
    if result['missing_signs']:
        print(f"\n⚠️  Missing Signs:")
        for missing in result['missing_signs']:
            print(f"\n  • {missing['gloss']}")
            print(f"    {missing['explanation'][:150]}...")


def interactive_mode(rag):
    """Interactive search mode"""
    print_header("🔍 INTERACTIVE MODE")
    print("\nEnter text to search for sign language illustrations.")
    print("Type 'quit' or 'exit' to stop.\n")
    
    while True:
        try:
            query = input("👤 You: ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye! Thanks for using Sign Language RAG!")
                break
            
            if not query:
                continue
            
            print()
            result = rag.retrieve_signs(query)
            
            print(f"🔤 Gloss: {result['gloss_string']}")
            print(f"📊 Found {result['found_count']}/{result['total_glosses']} signs\n")
            
            if result['found_signs']:
                for sign in result['found_signs'][:3]:  # Show top 3
                    print(f"  ✅ {sign['gloss']} - {sign['illustration_url']}")
            
            if result['missing_signs']:
                for missing in result['missing_signs']:
                    print(f"  ⚠️  {missing['gloss']} - Not in database")
            
            print()
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")


def main():
    """Main quick start function"""
    print_header("🤟 SIGN LANGUAGE RAG MODEL - QUICK START")
    
    print("\n🚀 Initializing RAG engine...")
    rag = get_rag_engine()
    
    db_count = rag.vector_store.get_count()
    print(f"✅ Loaded! Database contains {db_count} signs")
    
    if db_count == 0:
        print("\n⚠️  Warning: Database is empty!")
        print("Run 'python initialize_data.py' to populate with sample data.")
        return
    
    # Demo searches
    print_header("📚 DEMO: Example Searches")
    
    demo_queries = [
        "Thank you to all",
        "Hello how are you",
        "I love my family"
    ]
    
    for query in demo_queries:
        demo_search(rag, query)
        print()
    
    # Database stats
    print_header("📊 DATABASE STATISTICS")
    stats = rag.get_database_stats()
    
    print(f"\n  Total Signs: {stats['total_signs']}")
    print(f"  Languages: {', '.join(stats['languages'].keys())}")
    
    print(f"\n  Available Glosses (sample):")
    glosses = sorted(stats['glosses'])[:15]
    for i, gloss in enumerate(glosses, 1):
        print(f"    {i}. {gloss}")
    if len(stats['glosses']) > 15:
        print(f"    ... and {len(stats['glosses']) - 15} more")
    
    # Interactive mode option
    print_header("💡 NEXT STEPS")
    print("""
  You can:
  
  1. 🌐 Start the web interface:
     > streamlit run app.py
  
  2. 🧪 Run tests:
     > python test_rag.py
  
  3. ➕ Add more signs:
     > python initialize_data.py
  
  4. 🔍 Try interactive mode now (below)
  
  5. 📖 Read the README.md for more details
    """)
    
    # Ask for interactive mode
    try:
        choice = input("\nWould you like to try interactive search mode? (yes/no): ").strip().lower()
        if choice in ['yes', 'y']:
            interactive_mode(rag)
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        print("\n⚠️  If the database is empty, run: python initialize_data.py")


