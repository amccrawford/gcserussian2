import pytest
from unittest.mock import patch, MagicMock
import data_manager
import ai_service
import json

def test_data_manager_selection():
    """Test that data manager returns a valid selection structure."""
    selection = data_manager.get_random_selection()
    assert 'theme' in selection
    assert 'topic' in selection
    assert 'subtopic' in selection
    assert 'vocab_categories' in selection
    
    vocab = data_manager.get_vocab_for_categories(selection['vocab_categories'])
    assert isinstance(vocab, list)
    if vocab:
        assert 'russian' in vocab[0]
        assert 'english' in vocab[0]

@patch('ai_service.genai_client')
def test_generate_exam_content(mock_genai):
    """Test content generation with mocked Gemini API."""
    # Mock response
    mock_response = MagicMock()
    expected_content = {
        "image_description": "A test image description",
        "questions": ["Опиши эту фотографию.", "Question 2?", "Question 3?", "Question 4?", "Question 5?"],
        "helper_phrases": ["Phrase 1", "Phrase 2", "Phrase 3", "Phrase 4"]
    }
    mock_response.text = json.dumps(expected_content)
    mock_genai.models.generate_content.return_value = mock_response

    topic = "Holiday"
    subtopic = "Hotel"
    vocab = [{"russian": "отель", "english": "hotel"}]
    
    content = ai_service.generate_exam_content(topic, subtopic, vocab)
    
    assert content['image_description'] == "A test image description"
    assert len(content['questions']) == 5
    assert content['questions'][0] == "Опиши эту фотографию."
    assert len(content['helper_phrases']) == 4

@patch('ai_service.genai_client')
def test_analyse_response(mock_genai):
    """Test response analysis with mocked Gemini API."""
    mock_response = MagicMock()
    expected_result = {
        "transcription": "Я вижу отель.",
        "translation": "I see a hotel.",
        "score": 8,
        "feedback": "Good job."
    }
    mock_response.text = json.dumps(expected_result)
    mock_genai.models.generate_content.return_value = mock_response

    question = "Опиши эту фотографию."
    audio_bytes = b"fake_audio_data"
    
    result = ai_service.analyse_response(question, audio_bytes)
    
    assert result['score'] == 8
    assert result['transcription'] == "Я вижу отель."
    assert result['feedback'] == "Good job."
