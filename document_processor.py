import PyPDF2
import re
from typing import List, Dict
import tiktoken

class DocumentProcessor:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        """
        Initialize document processor
        
        Args:
            chunk_size: Maximum number of tokens per chunk
            chunk_overlap: Number of tokens to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.encoding = tiktoken.get_encoding("cl100k_base")
    
    def process_pdf(self, file_path: str, source_type: str = "PDF") -> List[Dict]:
        """
        Process PDF file and extract text chunks
        
        Args:
            file_path: Path to PDF file
            source_type: Type of document (NEC, Wattmonk, etc.)
            
        Returns:
            List of document chunks with metadata
        """
        chunks = []  # Initialize chunks here
        
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                # Extract text from all pages
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text.strip():  # Only add non-empty pages
                            text += f"\n--- Page {page_num + 1} ---\n"
                            text += page_text
                    except Exception as e:
                        print(f"Error extracting text from page {page_num + 1}: {str(e)}")
                        continue
                
                if text.strip():
                    # Clean and chunk the text
                    cleaned_text = self._clean_text(text)
                    chunks = self._create_chunks(cleaned_text, source_type, file_path)
                
        except Exception as e:
            print(f"Error processing PDF {file_path}: {str(e)}")
            
        return chunks
    
    def process_text_file(self, file_path: str, source_type: str = "Text") -> List[Dict]:
        """
        Process text file and create chunks
        
        Args:
            file_path: Path to text file
            source_type: Type of document
            
        Returns:
            List of document chunks with metadata
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()
            
            if text.strip():
                cleaned_text = self._clean_text(text)
                return self._create_chunks(cleaned_text, source_type, file_path)
                
        except Exception as e:
            print(f"Error processing text file {file_path}: {str(e)}")
            
        return []
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize text
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep important punctuation
        text = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)\[\]\"\'\/\%\$\&\@\#]', ' ', text)
        
        # Remove page numbers and headers/footers (common patterns)
        text = re.sub(r'--- Page \d+ ---', '', text)
        text = re.sub(r'Page \d+ of \d+', '', text)
        
        # Normalize multiple spaces
        text = re.sub(r' +', ' ', text)
        
        return text.strip()
    
    def _create_chunks(self, text: str, source_type: str, file_path: str) -> List[Dict]:
        """
        Create text chunks with metadata
        
        Args:
            text: Text to chunk
            source_type: Type of document
            file_path: Path to source file
            
        Returns:
            List of chunks with metadata
        """
        chunks = []
        
        # Split text into sentences first
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        current_chunk = ""
        current_tokens = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            sentence_tokens = len(self.encoding.encode(sentence))
            
            # If adding this sentence would exceed chunk size, save current chunk
            if current_tokens + sentence_tokens > self.chunk_size and current_chunk:
                chunks.append(self._create_chunk_dict(
                    current_chunk.strip(), 
                    source_type, 
                    file_path, 
                    len(chunks)
                ))
                
                # Start new chunk with overlap
                overlap_text = self._get_overlap_text(current_chunk)
                current_chunk = overlap_text + " " + sentence if overlap_text else sentence
                current_tokens = len(self.encoding.encode(current_chunk))
            else:
                # Add sentence to current chunk
                current_chunk += " " + sentence if current_chunk else sentence
                current_tokens += sentence_tokens
        
        # Add the last chunk if it has content
        if current_chunk.strip():
            chunks.append(self._create_chunk_dict(
                current_chunk.strip(), 
                source_type, 
                file_path, 
                len(chunks)
            ))
        
        return chunks
    
    def _get_overlap_text(self, text: str) -> str:
        """
        Get overlap text for the next chunk
        
        Args:
            text: Current chunk text
            
        Returns:
            Overlap text
        """
        tokens = self.encoding.encode(text)
        if len(tokens) <= self.chunk_overlap:
            return text
        
        overlap_tokens = tokens[-self.chunk_overlap:]
        return self.encoding.decode(overlap_tokens)
    
    def _create_chunk_dict(self, text: str, source_type: str, file_path: str, chunk_id: int) -> Dict:
        """
        Create chunk dictionary with metadata
        
        Args:
            text: Chunk text
            source_type: Type of document
            file_path: Path to source file
            chunk_id: Unique chunk identifier
            
        Returns:
            Chunk dictionary
        """
        return {
            "content": text,
            "metadata": {
                "source_type": source_type,
                "file_path": file_path,
                "chunk_id": chunk_id,
                "token_count": len(self.encoding.encode(text)),
                "char_count": len(text)
            }
        }
