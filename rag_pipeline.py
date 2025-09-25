import os
from typing import Dict, List, Optional
from google import genai
from google.genai import types
from vector_store import VectorStore
from intent_classifier import IntentClassifier

class RAGPipeline:
    def __init__(self, vector_store: VectorStore, intent_classifier: IntentClassifier):
        """
        Initialize RAG pipeline
        
        Args:
            vector_store: Vector store for document retrieval
            intent_classifier: Intent classifier for query routing
        """
        self.vector_store = vector_store
        self.intent_classifier = intent_classifier
        
        # Initialize Gemini client
        # IMPORTANT: Using Gemini integration from blueprint:python_gemini
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        self.gemini_client = genai.Client(api_key=api_key)
    
    def generate_response(self, query: str, chat_history: Optional[List[Dict]] = None) -> Dict:
        """
        Generate response using RAG pipeline
        
        Args:
            query: User query
            chat_history: Previous conversation messages
            
        Returns:
            Dictionary with response and metadata
        """
        try:
            # Classify intent
            intent_result = self.intent_classifier.classify_intent(query)
            intent = intent_result["intent"]
            
            # Retrieve relevant documents
            search_filter = self.intent_classifier.get_search_filter(intent)
            relevant_docs = self.vector_store.similarity_search(
                query, 
                k=5, 
                source_filter=search_filter
            )
            
            # Generate response
            if relevant_docs and intent in ["NEC", "Wattmonk"]:
                # Use RAG for domain-specific queries
                response = self._generate_rag_response(query, relevant_docs, intent, chat_history)
            else:
                # Use general conversation for other queries
                response = self._generate_general_response(query, chat_history)
            
            response["intent"] = intent
            response["intent_confidence"] = intent_result["confidence"]
            
            return response
            
        except Exception as e:
            return {
                "answer": f"I apologize, but I encountered an error while processing your question: {str(e)}",
                "source": "Error",
                "confidence": 0.0,
                "intent": "Error"
            }
    
    def _generate_rag_response(self, query: str, relevant_docs: List, intent: str, chat_history: Optional[List[Dict]] = None) -> Dict:
        """
        Generate response using retrieved documents
        
        Args:
            query: User query
            relevant_docs: Retrieved relevant documents
            intent: Classified intent
            chat_history: Previous conversation
            
        Returns:
            Response dictionary
        """
        # Prepare context from retrieved documents
        context_parts = []
        sources = set()
        
        for doc, score in relevant_docs:
            context_parts.append(doc["content"])
            source_type = doc["metadata"].get("source_type", "Unknown")
            sources.add(source_type)
            
            # Stop adding context if we have enough
            if len(" ".join(context_parts)) > 3000:
                break
        
        context = "\n\n".join(context_parts)
        source_info = ", ".join(sources)
        
        # Prepare chat history context
        history_context = ""
        if chat_history:
            recent_history = chat_history[-6:]  # Last 3 exchanges
            for msg in recent_history:
                role = msg.get("role", "")
                content = msg.get("content", "")
                if role and content:
                    history_context += f"{role.title()}: {content}\n"
        
        # Create prompt based on intent
        if intent == "NEC":
            system_prompt = """You are an expert electrical engineer specializing in the National Electrical Code (NEC). 
            Answer questions about electrical codes, standards, safety requirements, and installation practices.
            Use the provided NEC context to give accurate, code-compliant answers.
            Always cite specific NEC sections when applicable.
            If the information isn't in the provided context, say so and provide general guidance based on standard electrical practices."""
            
        elif intent == "Wattmonk":
            system_prompt = """You are a knowledgeable representative of Wattmonk, a solar engineering company.
            Answer questions about Wattmonk's services, capabilities, processes, and company information.
            Use the provided company context to give accurate information about services and offerings.
            Be helpful and informative about solar engineering and design services."""
        
        else:
            system_prompt = """You are a helpful assistant with expertise in electrical engineering and solar technology.
            Use the provided context to answer questions accurately and helpfully."""
        
        user_prompt = f"""
        Context from knowledge base:
        {context}
        
        {"Previous conversation:" + history_context if history_context else ""}
        
        User question: {query}
        
        Please provide a comprehensive answer based on the context provided. If the context doesn't contain enough information to fully answer the question, please indicate what information is available and what might be missing.
        """
        
        try:
            # Using newest Gemini model from blueprint:python_gemini
            # The newest Gemini model series is "gemini-2.5-flash" or "gemini-2.5-pro"
            response = self.gemini_client.models.generate_content(
                model="gemini-2.5-pro",
                contents=[
                    types.Content(role="user", parts=[types.Part(text=f"{system_prompt}\n\n{user_prompt}")])
                ],
                config=types.GenerateContentConfig(
                    max_output_tokens=1000
                )
            )
            
            answer = response.text
            if answer is None:
                raise Exception("Empty response from model")
            
            # Calculate confidence based on context relevance
            confidence = min(relevant_docs[0][1] if relevant_docs else 0.5, 0.95)
            
            return {
                "answer": answer,
                "source": source_info,
                "confidence": confidence,
                "context_used": len(context_parts)
            }
            
        except Exception as e:
            raise Exception(f"Error generating RAG response: {str(e)}")
    
    def _generate_general_response(self, query: str, chat_history: Optional[List[Dict]] = None) -> Dict:
        """
        Generate general conversational response
        
        Args:
            query: User query
            chat_history: Previous conversation
            
        Returns:
            Response dictionary
        """
        # Prepare chat history
        messages = [
            {
                "role": "system", 
                "content": """You are a helpful assistant with expertise in electrical engineering, solar technology, and general knowledge. 
                Provide informative and accurate responses. If asked about specific codes or company information that you don't have access to, 
                suggest that the user might want to ask more specific questions about NEC codes or Wattmonk services."""
            }
        ]
        
        # Add recent chat history
        if chat_history:
            recent_history = chat_history[-6:]  # Last 3 exchanges
            for msg in recent_history:
                if msg.get("role") in ["user", "assistant"] and msg.get("content"):
                    messages.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })
        
        # Add current query
        messages.append({"role": "user", "content": query})
        
        try:
            # Using newest Gemini model from blueprint:python_gemini  
            # The newest Gemini model series is "gemini-2.5-flash" or "gemini-2.5-pro"
            # Convert messages to Gemini format
            combined_messages = ""
            for msg in messages:
                if msg["role"] == "system":
                    combined_messages += f"System: {msg['content']}\n\n"
                elif msg["role"] == "user":
                    combined_messages += f"User: {msg['content']}\n\n"
                elif msg["role"] == "assistant":
                    combined_messages += f"Assistant: {msg['content']}\n\n"
            
            response = self.gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[
                    types.Content(role="user", parts=[types.Part(text=combined_messages)])
                ],
                config=types.GenerateContentConfig(
                    max_output_tokens=800
                )
            )
            
            answer = response.text
            if answer is None:
                raise Exception("Empty response from model")
            
            return {
                "answer": answer,
                "source": "General Knowledge",
                "confidence": 0.7,
                "context_used": 0
            }
            
        except Exception as e:
            raise Exception(f"Error generating general response: {str(e)}")
