from fastapi import APIRouter, HTTPException, Depends
from typing import List
import asyncio
import time

from src.models.search import SearchRequest, SearchResponse, SearchResult
from src.services.cohere_service import CohereService
from src.services.vector_db_service import VectorDBService
from src.config.settings import settings
from src.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)

@router.post("/search", response_model=SearchResponse)
async def semantic_search(request: SearchRequest):
    """
    Perform semantic search on indexed documents
    """
    start_time = time.time()
    try:
        logger.info(f"Received search request for query: '{request.query[:50]}...' with top_k={request.top_k}")
        
        # Initialize services
        cohere_service = CohereService()
        vector_db_service = VectorDBService()
        
        # Generate embedding for the query
        query_embedding = await cohere_service.embed_single_text(request.query)
        
        # Search for similar documents
        search_results = await vector_db_service.search_similar(
            query_embedding=query_embedding,
            top_k=request.top_k,
            filters=request.filters
        )
        
        # Format results
        formatted_results = []
        for idx, result in enumerate(search_results):
            formatted_result = SearchResult(
                id=result["id"],
                document_id=result["payload"]["document_id"],
                filename=result["payload"]["filename"],
                content=result["payload"]["content"][:500] + "..." if len(result["payload"]["content"]) > 500 else result["payload"]["content"],
                similarity_score=result["similarity_score"],
                rank=idx + 1
            )
            formatted_results.append(formatted_result)
        
        execution_time = round((time.time() - start_time) * 1000, 2)  # Convert to milliseconds
        
        response = SearchResponse(
            success=True,
            query=request.query,
            results=formatted_results,
            total_results=len(formatted_results),
            execution_time_ms=execution_time
        )
        
        logger.info(f"Search completed successfully in {execution_time}ms, found {len(formatted_results)} results")
        return response
        
    except Exception as e:
        execution_time = round((time.time() - start_time) * 1000, 2)
        logger.error(f"Search failed after {execution_time}ms: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.post("/embeddings")
async def generate_embeddings(texts: List[str]):
    """
    Generate embeddings for a list of texts
    """
    try:
        logger.info(f"Received request to generate embeddings for {len(texts)} texts")
        
        cohere_service = CohereService()
        embeddings = await cohere_service.batch_embed_texts(texts)
        
        logger.info(f"Successfully generated embeddings for {len(embeddings)} texts")
        return {
            "success": True,
            "count": len(embeddings),
            "embeddings": embeddings
        }
    except Exception as e:
        logger.error(f"Embedding generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Embedding generation failed: {str(e)}")