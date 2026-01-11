import openai
from typing import List, Dict, Any
from ..config.settings import settings
from ..utils.constants import ModeType, ResponseConstants
import asyncio


class ResponseGenerator:
    def __init__(self):
        # Initialize OpenAI client
        openai.api_key = settings.OPENAI_API_KEY

    async def generate_response(
        self,
        question: str,
        context: List[Dict[str, Any]],
        mode: ModeType
    ) -> str:
        """
        Generate a response based on the question and context
        """
        try:
            # Build the prompt based on mode and context
            system_message = self._build_system_message(mode)
            
            # Build the context string
            context_str = self._build_context_string(context)
            
            # Create the user message
            user_message = f"Context: {context_str}\n\nQuestion: {question}\n\nPlease answer based only on the provided context."
            
            # Call OpenAI API
            response = await openai.ChatCompletion.acreate(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.3,  # Lower temperature for more consistent responses
                max_tokens=1000
            )
            
            # Extract the answer
            answer = response.choices[0].message.content.strip()
            
            # Validate the response to ensure it follows the constitution
            validated_answer = self._validate_response(answer, context)
            
            return validated_answer
        except Exception as e:
            print(f"Error generating response: {str(e)}")
            return ResponseConstants.NO_ANSWER_MESSAGE

    def _build_system_message(self, mode: ModeType) -> str:
        """
        Build the system message based on the mode
        """
        base_message = (
            "You are a helpful assistant that answers questions based only on the provided context. "
            "You must follow these rules strictly:\n"
            "1. Answer ONLY from the provided context.\n"
            "2. Never hallucinate or make up information.\n"
            "3. Never use general knowledge.\n"
            "4. If the answer is not available in the provided context, respond exactly with: "
            f'"{ResponseConstants.NO_ANSWER_MESSAGE}"\n\n'
        )
        
        if mode == ModeType.SELECTED_TEXT_ONLY_MODE:
            base_message += (
                "IMPORTANT: You are in selected-text-only mode. You must answer ONLY based on "
                "the specific text provided in the context, ignoring any broader document knowledge.\n"
            )
        else:
            base_message += (
                "IMPORTANT: You are in RAG mode. You must answer based on the retrieved document "
                "chunks provided in the context.\n"
            )
        
        return base_message

    def _build_context_string(self, context: List[Dict[str, Any]]) -> str:
        """
        Build a string representation of the context
        """
        if not context:
            return ""
        
        context_parts = []
        for i, chunk in enumerate(context):
            content = chunk.get("content", "")
            if content:
                context_parts.append(f"[Chunk {i+1}]: {content}")
        
        return "\n".join(context_parts)

    def _validate_response(self, response: str, context: List[Dict[str, Any]]) -> str:
        """
        Validate the response to ensure it follows the constitution
        """
        # If no context was provided, the response should be the no-answer message
        if not context and ResponseConstants.NO_ANSWER_MESSAGE.lower() not in response.lower():
            return ResponseConstants.NO_ANSWER_MESSAGE
        
        return response