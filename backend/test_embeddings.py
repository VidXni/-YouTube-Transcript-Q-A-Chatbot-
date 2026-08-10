import pytest
from unittest.mock import patch
from app.services.embeddings import EmbeddingService

def test_embedding_service_embed_query():
    """
    Test that the EmbeddingService.embed_query method returns a vector of the correct length.
    """
    # Arrange
    with patch('app.services.embeddings.OpenAIEmbeddings') as mock_openai_embeddings:
        mock_instance = mock_openai_embeddings.return_value
        mock_instance.embed_query.return_value = [0.1] * 1536

        # Act
        embedder = EmbeddingService()
        vec = embedder.embed_query("Hello world")

        # Assert
        assert len(vec) == 1536
        assert vec[0] == 0.1
