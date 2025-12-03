import os
import json
import typing
import google.generativeai as google_genai
from google import genai
from google.genai import types
from dotenv import load_dotenv
from PIL import Image
import io
import wave
import replicate
import requests
import random

# Load environment variables
load_dotenv()

# Configure Gemini API
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables. Please check your .env file.")

# Configure Replicate API
# Replicate client automatically looks for REPLICATE_API_TOKEN in env
REPLICATE_API_TOKEN = os.getenv("REPLICATE_API_TOKEN")
if not os.getenv("REPLICATE_API_TOKEN"):
     print("Warning: REPLICATE_API_TOKEN not found. Image generation and Replicate TTS will fail.")

genai_client = genai.Client(api_key=API_KEY)
google_genai.configure(api_key=API_KEY)

# Replicate Voice IDs for minimax/speech-02-turbo
VOICE_IDS = [
    "Wise_Woman", "Friendly_Person", "Inspirational_girl", "Deep_Voice_Man",
    "Calm_Woman", "Casual_Guy", "Lively_Girl", "Patient_Man", "Young_Knight",
    "Determined_Man", "Lovely_Girl", "Decent_Boy", "Imposing_Manner",
    "Elegant_Man", "Abbess", "Sweet_Girl_2", "Exuberant_Girl"
]

# Define the response schema
class QuestionPair(typing.TypedDict):
    ru: str
    en: str

class ExamContent(typing.TypedDict):
    image_description: str
    questions: list[QuestionPair] # Updated to list of QuestionPair
    helper_phrases: list[str]

def generate_exam_content(topic: str, subtopic: str, vocab_list: list[dict]) -> ExamContent:
    """
    Generates exam content (image description, questions, helper phrases) using Gemini.
    """
    
    # Prepare vocabulary string
    vocab_str = ", ".join([f"{v['russian']} ({v['english']})" for v in vocab_list])
    
    prompt = f"""
    You are an expert Russian GCSE examiner creating a mock "Picture-based task" (Pearson Edexcel style).
    
    **Task Details:**
    - **Theme:** {topic}
    - **Subtopic:** {subtopic}
    
    **Relevant Vocabulary:**
    {vocab_str}
    
    **Instructions:**
    1.  **Image Description:** Create a detailed, vivid, and realistic visual description of a photo in a Russian context that represents this subtopic and would be suitable for the Russian GCSE task. 
        - This description will be used by an AI image generator. Include details about people, setting, actions, colors, and mood.
    2.  **Questions:** Generate 5 questions.
        - Question 1 MUST be exactly: "Опиши эту фотографию." (Describe this photo).
        - Questions 2-5 should be follow-up questions related to the picture or the general topic. They should be appropriate for GCSE level (A1/A2).
        - For each question, provide both the Russian original and its accurate English translation.
    3.  **Helper Phrases:** Provide 4 useful Russian phrases based on questions 2-5 that capture the element of the questions (possibly including key words from the questions). 
    
    **Output Format:**
    Return strictly valid JSON matching this structure:
    {{
        "image_description": "...",
        "questions": [
            {{"ru": "Опиши эту фотографию.", "en": "Describe this photo."}},
            {{"ru": "...?", "en": "...?"}},
            {{"ru": "...?", "en": "...?"}},
            {{"ru": "...?", "en": "...?"}},
            {{"ru": "...?", "en": "...?"}}
        ],
        "helper_phrases": ["...", "...", "...", "..."]
    }}
    """

    try:
        response = genai_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.7,
            )
        )
        content = json.loads(response.text, strict=False)
        return content
    except Exception as e:
        print(f"Error generating content: {e}")
        # Fallback/Error structure
        return {
            "image_description": "Error generating description.",
            "questions": [{"ru": "Опиши эту фотографию.", "en": "Describe this photo."}],
            "helper_phrases": ["Error generating phrases."]
        }

def generate_image(image_description: str) -> Image.Image:
    """
    Generates an image using Replicate (black-forest-labs/flux-schnell) based on the provided description.
    Returns a PIL Image object.
    """
    print(f"Generating image for: {image_description[:50]}...") # Log start
    try:
        output = replicate.run(
            "black-forest-labs/flux-schnell",
            input={
                "prompt": image_description,
                "go_fast": True,
                "megapixels": "1",
                "num_outputs": 1,
                "aspect_ratio": "1:1",
                "output_format": "webp",
                "output_quality": 80,
                "num_inference_steps": 4
            }
        )
        
        # Output is a list of URLs (or FileOutput objects that behave like URLs)
        if output:
            image_url = str(output[0])
            print(f"Image generated successfully at: {image_url}")
            
            # Download the image
            response = requests.get(image_url)
            response.raise_for_status()
            
            image = Image.open(io.BytesIO(response.content))
            return image
        
        print("No image output from Replicate.")
        return None

    except Exception as e:
        print(f"Error generating image: {e}")
        return None

def generate_audio(text: str, voice_id: str = "Deep_Voice_Man") -> bytes:
    """
    Generates audio from text using Replicate's minimax/speech-02-turbo TTS model.
    Returns MP3 audio bytes (Streamlit can play MP3).
    """
    print(f"Generating audio for: {text[:30]}... with voice: {voice_id}")
    
    try:
        output = replicate.run(
            "minimax/speech-02-turbo",
            input={
                "text": text,
                "emotion": "neutral", # Default to neutral for exam context
                "voice_id": voice_id, 
                "language_boost": "Russian",
                "english_normalization": False
            }
        )
        
        if output:
            # Debugging: print the type of output
            print(f"Replicate output type: {type(output)}")
            
            # Convert output to string URL. 
            # If it's a FileOutput object, str() returns the URL.
            # If it's already a string, str() keeps it as is.
            audio_url = str(output)
            print(f"Audio generated successfully at: {audio_url}")
            
            # Download the audio file
            response = requests.get(audio_url)
            response.raise_for_status() # Raise an exception for HTTP errors
            
            # Replicate returns MP3, Streamlit can play MP3. No conversion needed.
            return response.content
        
        print("No audio output from Replicate.")
        return None

    except Exception as e:
        print(f"Error generating audio: {e}")
        return None


class AnalysisResult(typing.TypedDict):
    transcription: str
    translation: str
    score: int
    feedback: str

def analyse_response(question: str, audio_bytes: bytes) -> AnalysisResult:
    """
    Analyzes student's audio response to a specific question using Gemini 2.5 Flash.
    """
    print(f"Analyzing response for question: {question[:30]}...")
    
    prompt = f"""
    You are an expert Russian GCSE examiner.
    
    **Task:**
    1.  **Transcribe** the student's Russian audio response verbatim.
    2.  **Translate** the response into English.
    3.  **Score** the response (0-10) based on GCSE criteria:
        - **Communication:** relevance and clarity.
        - **Accuracy:** grammar and vocabulary.
        - **Pronunciation:** intonation and clarity.
    4.  **Feedback:** Provide constructive feedback (in English) on how to improve. Mention specific errors if any.
    
    **The Question was:** "{question}"
    
    **Output Format:**
    Return strictly valid JSON:
    {{
        "transcription": "...",
        "translation": "...",
        "score": 0,
        "feedback": "..."
    }}
    """
    
    try:
        # Create the content with audio part
        # Assuming audio is WAV/WebM. generic "audio/wav" usually works for PCM/WAV.
        # If it's webm from browser, "audio/webm" is better.
        # Let's try "audio/webm" as streamlit-mic-recorder usually sends that, or just generic "audio/*" if possible (not standard mime).
        # We will default to 'audio/webm' as that's common for browser recording, but 'audio/wav' is safer if we don't know.
        # Actually, for Gemini API, we pass the bytes and mime type.
        
        response = genai_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                prompt,
                types.Part.from_bytes(data=audio_bytes, mime_type="audio/webm") 
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.4,
            )
        )
        
        result = json.loads(response.text, strict=False)
        return result
        
    except Exception as e:
        print(f"Error analyzing response: {e}")
        return {
            "transcription": "Error analyzing audio.",
            "translation": "",
            "score": 0,
            "feedback": f"An error occurred: {e}"
        }
