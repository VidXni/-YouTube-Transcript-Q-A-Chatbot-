import pytest
from unittest.mock import patch, MagicMock
from app.services.vector_store import add_chunks, retrieve_similar_chunks

@pytest.fixture
def mock_vector_store():
    with patch('app.services.vector_store.vectorstore') as mock:
        yield mock

def test_add_chunks(mock_vector_store):
    """
    Test that add_chunks calls the vector store's add_texts method with the correct arguments.
    """
    # Arrange
    texts = ["chunk1", "chunk2"]
    metadatas = [{"id": 1}, {"id": 2}]

    # Act
    add_chunks(texts, metadatas)

    # Assert
    mock_vector_store.add_texts.assert_called_once_with(texts=texts, metadatas=metadatas)

def test_retrieve_similar_chunks(mock_vector_store):
    """
    Test that retrieve_similar_chunks calls the vector store's similarity_search method
    and returns the correct documents.
    """
    # Arrange
    query = "test query"
    mock_docs = [MagicMock(page_content="doc1"), MagicMock(page_content="doc2")]
    mock_vector_store.similarity_search.return_value = mock_docs

    # Act
    docs = retrieve_similar_chunks(query)

    # Assert
    assert docs == mock_docs
    mock_vector_store.similarity_search.assert_called_once_with(query=query, k=4, filter=None)
