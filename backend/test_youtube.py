import pytest
from unittest.mock import MagicMock, patch
from app.services.youtube import fetch_split_and_embed

@pytest.fixture
def mock_embedding_service():
    with patch('app.services.youtube.EmbeddingService') as mock:
        mock_instance = mock.return_value
        mock_instance.embed_documents.return_value = [[0.1, 0.2, 0.3]]
        yield mock_instance

def test_fetch_split_and_embed_with_transcript(mock_embedding_service):
    """
    Test that the function successfully fetches and processes a transcript
    when the transcript is available directly from YoutubeLoader.
    """
    # Arrange
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    mock_doc = MagicMock()
    mock_doc.page_content = "This is a test transcript."
    mock_doc.metadata = {}
    mock_docs = [mock_doc]


    with patch('app.services.youtube.YoutubeLoader.from_youtube_url') as mock_from_youtube_url:
        mock_loader = mock_from_youtube_url.return_value
        mock_loader.load.return_value = mock_docs

        # Act
        chunks, embeddings = fetch_split_and_embed(url)

        # Assert
        assert chunks == ["This is a test transcript."]
        assert embeddings == [[0.1, 0.2, 0.3]]
        mock_from_youtube_url.assert_called_once()
        mock_loader.load.assert_called_once()
        mock_embedding_service.embed_documents.assert_called_once_with(["This is a test transcript."])

def test_fetch_split_and_embed_with_audio_fallback(mock_embedding_service):
    """
    Test that the function successfully falls back to audio extraction
    when the transcript is not available from YoutubeLoader.
    """
    # Arrange
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    mock_audio_doc = MagicMock()
    mock_audio_doc.page_content = "This is a test audio transcript."
    mock_audio_doc.metadata = {}
    mock_audio_docs = [mock_audio_doc]

    with patch('app.services.youtube.YoutubeLoader.from_youtube_url') as mock_from_youtube_url, \
         patch('app.services.youtube.GenericLoader') as mock_generic_loader:

        # Simulate YoutubeLoader failing
        mock_youtube_loader = mock_from_youtube_url.return_value
        mock_youtube_loader.load.return_value = []

        # Mock the audio extraction process
        mock_audio_loader_instance = mock_generic_loader.return_value
        mock_audio_loader_instance.load.return_value = mock_audio_docs

        # Act
        chunks, embeddings = fetch_split_and_embed(url)

        # Assert
        assert chunks == ["This is a test audio transcript."]
        assert embeddings == [[0.1, 0.2, 0.3]]
        mock_from_youtube_url.assert_called_once()
        mock_youtube_loader.load.assert_called_once()
        mock_generic_loader.assert_called_once()
        mock_audio_loader_instance.load.assert_called_once()
        mock_embedding_service.embed_documents.assert_called_once_with(["This is a test audio transcript."])

def test_fetch_split_and_embed_no_transcript_or_audio(mock_embedding_service):
    """
    Test that the function raises a ValueError when neither a transcript
    nor an audio transcription can be fetched.
    """
    # Arrange
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

    with patch('app.services.youtube.YoutubeLoader.from_youtube_url') as mock_from_youtube_url, \
         patch('app.services.youtube.GenericLoader') as mock_generic_loader:

        # Simulate both loaders failing
        mock_youtube_loader = mock_from_youtube_url.return_value
        mock_youtube_loader.load.return_value = []

        mock_audio_loader_instance = mock_generic_loader.return_value
        mock_audio_loader_instance.load.return_value = []

        # Act & Assert
        with pytest.raises(ValueError, match="Could not retrieve transcript from YouTube."):
            fetch_split_and_embed(url)
