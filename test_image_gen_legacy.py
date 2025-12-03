import google.generativeai as genai
import os
from dotenv import load_dotenv
from PIL import Image
import io

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def test_generation():
    print("Testing image generation with google-generativeai...")
    model = genai.GenerativeModel("gemini-2.5-flash-image")
    
    prompt = "A drawing of a cute robot holding a sunflower."
    
    try:
        response = model.generate_content(prompt)
        print("Response received.")
        print(f"Response parts: {len(response.parts)}")
        
        for part in response.parts:
            print(f"Part text: {part.text}")
            # print(f"Part inline_data: {part.inline_data}") # inline_data might not be directly accessible like this in old SDK
            
            # Check for image data
            if hasattr(part, 'inline_data') and part.inline_data:
                 print("Found inline data!")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_generation()
