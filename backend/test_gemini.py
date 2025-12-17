import os
import google.generativeai as genai
from dotenv import load_dotenv

def test_gemini_connection():
    print("🔍 Testing Gemini API connection...")
    
    # Load environment variables
    load_dotenv()
    
    # Get API key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ Error: GEMINI_API_KEY is not set in .env file")
        return False
    
    try:
        # Configure Gemini
        genai.configure(api_key=api_key)
        
        # Test with a simple prompt
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content("Say 'API is working' if you can read this")
        
        if response and response.text:
            print("✅ Gemini API is working correctly!")
            print(f"Response: {response.text}")
            return True
        else:
            print("⚠️  Got a response, but it was empty")
            return False
            
    except Exception as e:
        print(f"❌ Error connecting to Gemini API: {str(e)}")
        print("\nPlease check:")
        print("1. Your internet connection")
        print("2. Your GEMINI_API_KEY in the .env file")
        print("3. That you have access to the Gemini API")
        return False

if __name__ == "__main__":
    test_gemini_connection()
