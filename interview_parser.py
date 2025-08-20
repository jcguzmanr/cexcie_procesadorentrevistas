"""
Interview Transcript Parser - Block Processing Version
Enhanced with visual progress indicators and block-based processing.
"""

import json
import re
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import openai
from dateutil import parser as date_parser
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import time

@dataclass
class TranscriptTurn:
    """Represents a single turn in the transcript with timestamp and speaker info."""
    timestamp: str  # mm:ss format
    speaker: str
    text: str
    line_number: int

class ProgressIndicator:
    """Class to handle visual progress indicators."""
    
    def __init__(self):
        self.current_section = 0
        self.total_sections = 0
        self.current_question = 0
        self.total_questions = 0
        self.start_time = None
        
    def start_processing(self, total_sections: int, total_questions: int):
        """Initialize progress tracking."""
        self.total_sections = total_sections
        self.total_questions = total_questions
        self.start_time = time.time()
        print(f"\n🚀 INICIANDO PROCESAMIENTO POR BLOQUES")
        print(f"📊 {total_sections} secciones | {total_questions} preguntas totales")
        print("="*60)
    
    def update_section(self, section_name: str, section_index: int, questions_in_section: int):
        """Update progress for current section."""
        self.current_section = section_index + 1
        elapsed = time.time() - self.start_time
        
        print(f"\n📁 SECCIÓN {self.current_section}/{self.total_sections}: {section_name}")
        print(f"⏱️  Tiempo transcurrido: {elapsed:.1f}s")
        print(f"🔍 Procesando {questions_in_section} preguntas en bloque...")
        
        # Progress bar for sections
        progress = self.current_section / self.total_sections
        bar_length = 30
        filled = int(bar_length * progress)
        bar = "█" * filled + "░" * (bar_length - filled)
        print(f"📈 Progreso general: [{bar}] {progress*100:.1f}%")
    
    def section_completed(self, section_name: str, processing_time: float, responses_found: int, total_responses: int):
        """Mark section as completed."""
        print(f"✅ COMPLETADO: {section_name}")
        print(f"⚡ Tiempo: {processing_time:.2f}s | Respuestas encontradas: {responses_found}/{total_responses}")
    
    def processing_complete(self):
        """Show final completion message."""
        total_time = time.time() - self.start_time
        print(f"\n🎉 PROCESAMIENTO COMPLETADO")
        print(f"⏱️  Tiempo total: {total_time:.2f} segundos")
        print(f"📊 {self.total_sections} secciones procesadas")
        print("="*60)

class InterviewParser:
    """Main parser class for interview transcripts with block processing."""
    
    def __init__(self, model: str = "gpt-5-mini-2025-08-07"):
        self.model = model
        self.client = None
        self.progress = ProgressIndicator()
        
    def _init_openai_client(self):
        """Initialize OpenAI client if not already done."""
        if self.client is None:
            api_key = os.getenv('OPENAI_API_KEY')
            if not api_key:
                try:
                    from config import OPENAI_API_KEY
                    api_key = OPENAI_API_KEY
                except ImportError:
                    pass
            
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in environment or config")
            
            self.client = openai.OpenAI(api_key=api_key)
    
    def _parse_timestamp_line(self, line: str) -> Optional[Tuple[str, str]]:
        """Parse a timestamp line to extract time and speaker."""
        match = re.match(r'^\s*(\d+):(\d{2})\s*-\s*(.+)$', line.strip())
        if match:
            minutes, seconds = match.groups()[:2]
            speaker = match.group(3).strip()
            return f"{minutes}:{seconds}", speaker
        return None
    
    def _normalize_timestamp(self, timestamp: str, base_hour: int = 0) -> str:
        """Convert mm:ss to hh:mm:ss format."""
        minutes, seconds = map(int, timestamp.split(':'))
        total_minutes = base_hour * 60 + minutes
        hours = total_minutes // 60
        final_minutes = total_minutes % 60
        return f"{hours:02d}:{final_minutes:02d}:{seconds:02d}"
    
    def _parse_date(self, text: str) -> Optional[str]:
        """Parse date from various formats and return YYYY-MM-DD."""
        try:
            parsed_date = date_parser.parse(text, fuzzy=True)
            return parsed_date.strftime('%Y-%m-%d')
        except (ValueError, TypeError):
            return None
    
    def _extract_metadata(self, lines: List[str], filename: str) -> Dict[str, Any]:
        """Extract metadata from transcript header."""
        print("📋 Extrayendo metadatos...")
        
        metadata = {
            "title": filename.replace('.txt', ''),
            "date": None,
            "duration_minutes": None,
            "participants": []
        }
        
        # Extract title from first non-empty line
        for line in lines[:10]:
            line = line.strip()
            if line and not line.startswith('Entrevista'):
                metadata["title"] = line
                break
        
        # Extract date
        for line in lines[:20]:
            line = line.strip()
            if line:
                parsed_date = self._parse_date(line)
                if parsed_date:
                    metadata["date"] = parsed_date
                    break
        
        # Extract participants and timestamps
        timestamps = []
        speakers = set()
        
        for i, line in enumerate(lines):
            timestamp_info = self._parse_timestamp_line(line)
            if timestamp_info:
                timestamp, speaker = timestamp_info
                timestamps.append((timestamp, speaker, i))
                speakers.add(speaker.title())
        
        metadata["participants"] = list(speakers)
        
        # Calculate duration from last timestamp
        if timestamps:
            # Use the last timestamp as the total duration
            # Convert timestamps to seconds for proper comparison
            def timestamp_to_seconds(ts_tuple):
                timestamp_str = ts_tuple[0]
                minutes, seconds = map(int, timestamp_str.split(':'))
                return minutes * 60 + seconds
            
            last_ts = max(timestamps, key=timestamp_to_seconds)
            last_minutes, last_seconds = map(int, last_ts[0].split(':'))
            
            # Convert to total minutes
            total_seconds = last_minutes * 60 + last_seconds
            metadata["duration_minutes"] = round(total_seconds / 60, 1)
        
        print(f"✅ Metadatos extraídos: {len(metadata['participants'])} participantes, {len(timestamps)} turnos")
        return metadata
    
    def _build_transcript_turns(self, lines: List[str]) -> List[TranscriptTurn]:
        """Build structured transcript turns from lines."""
        print("🔨 Construyendo estructura de turnos...")
        
        turns = []
        current_turn = None
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
                
            timestamp_info = self._parse_timestamp_line(line)
            if timestamp_info:
                if current_turn:
                    turns.append(current_turn)
                
                timestamp, speaker = timestamp_info
                current_turn = TranscriptTurn(
                    timestamp=timestamp,
                    speaker=speaker,
                    text="",
                    line_number=i
                )
            elif current_turn:
                if current_turn.text:
                    current_turn.text += " " + line
                else:
                    current_turn.text = line
        
        if current_turn:
            turns.append(current_turn)
        
        print(f"✅ {len(turns)} turnos construidos exitosamente")
        return turns
    
    def _generate_section_responses(self, section: dict, turns: List[TranscriptTurn]) -> List[Dict]:
        """Generate responses for an entire section at once using OpenAI."""
        section_start_time = time.time()
        
        self._init_openai_client()
        
        print(f"🤖 Enviando {len(section['questions'])} preguntas a OpenAI...")
        
        # Prepare full transcript context with timestamps
        full_transcript = "\n\n".join([
            f"[{t.timestamp} - {t.speaker}]: {t.text}"
            for t in turns
        ])
        
        questions = section['questions']
        
        prompt = f"""
Eres un analista experto analizando una transcripción de entrevista completa.

SECCIÓN: {section['title']}
PREGUNTAS DISPONIBLES:
{chr(10).join([f"{i+1}. {q}" for i, q in enumerate(questions)])}

TRANSCRIPCIÓN COMPLETA (con timestamps):
{full_transcript}

INSTRUCCIONES:
1. Analiza TODO el texto para encontrar respuestas a las preguntas de esta sección
2. Identifica CUÁL pregunta se respondió mejor en el texto
3. Proporciona la RESPUESTA TEXTUAL DIRECTA (cita exacta)
4. NO respondas todas las preguntas, solo la que mejor se respondió

Retorna un JSON SIMPLE:
{{
  "question_answered": "Número y texto de la pregunta que se respondió mejor",
  "answer": "CITA TEXTUAL EXACTA de la transcripción (verbatim)"
}}

IMPORTANTE:
- Solo UNA respuesta por sección
- La respuesta debe ser SOLO el texto citado, no interpretes
- Elige la pregunta que mejor se respondió en el texto
- Si no hay respuesta clara, indica "No se encontró respuesta específica"
"""
        
        try:
            print("⏳ Esperando respuesta de OpenAI...")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                response_format={"type": "json_object"},
                max_tokens=9000
            )
            
            content = response.choices[0].message.content
            
            # Debug: print the raw content to see what we're getting
            print(f"🔍 Contenido recibido: {content[:200]}...")
            
            # Check if content is empty or invalid
            if not content or not content.strip():
                print("❌ Contenido vacío recibido de OpenAI")
                raise ValueError("Contenido vacío recibido de OpenAI")
            
            try:
                result = json.loads(content)
            except json.JSONDecodeError as e:
                print(f"❌ Error parsing JSON: {e}")
                print(f"🔍 Contenido problemático: {content}")
                raise ValueError(f"Respuesta no es JSON válido: {e}")
            
            print("✅ Respuesta recibida, procesando...")
            
            # Extract single response for the section
            question_answered = result.get("question_answered", "No se identificó pregunta específica")
            answer = result.get("answer", "No se encontró respuesta específica")
            
            # Create single response for the section
            response = {
                "question_answered": question_answered,
                "answer": answer,
                "found": answer != "No se encontró respuesta específica"
            }
            
            responses_found = 1 if response["found"] else 0
            responses = [response]  # Only one response per section
            
            processing_time = time.time() - section_start_time
            self.progress.section_completed(section['title'], processing_time, responses_found, len(questions))
            
            return responses
            
        except Exception as e:
            print(f"❌ Error procesando sección {section['title']}: {e}")
            
            # Single error response for the section
            response = {
                "question_answered": "Error en procesamiento",
                "answer": f"Error técnico: {str(e)}",
                "found": False
            }
            
            return [response]
    
    def parse_interview_txt(self, path: str, interview_guide: dict, *, model: str = "gpt-4o-mini", concurrent: bool = True) -> dict:
        """Parse interview transcript and map to interview guide."""
        self.model = model
        
        print(f"🎯 PARSER DE ENTREVISTAS - MODO BLOQUES")
        print(f"📄 Archivo: {path}")
        print(f"🤖 Modelo: {model}")
        print(f"⚡ Concurrente: {'Sí' if concurrent else 'No'}")
        
        # Read transcript file
        try:
            with open(path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            print(f"📖 Archivo leído: {len(lines)} líneas")
        except Exception as e:
                    return {
            "file_name": os.path.basename(path),
            "metadata": {"title": "", "date": None, "duration_minutes": None, "participants": []},
            "sections": [],
            "warnings": [f"Failed to read file: {str(e)}"]
        }
        
        # Extract metadata
        filename = os.path.basename(path)
        metadata = self._extract_metadata(lines, filename)
        
        # Build transcript structure
        turns = self._build_transcript_turns(lines)
        
        # Calculate totals for progress
        total_sections = len(interview_guide.get("sections", []))
        total_questions = sum(len(section['questions']) for section in interview_guide['sections'])
        
        # Start progress tracking
        self.progress.start_processing(total_sections, total_questions)
        
        # Process sections
        sections = []
        
        if concurrent:
            print("🔄 Modo concurrente: procesando secciones en paralelo")
            with ThreadPoolExecutor(max_workers=min(3, total_sections)) as executor:
                future_to_section = {
                    executor.submit(self._process_section_with_progress, section, turns, i): section
                    for i, section in enumerate(interview_guide.get("sections", []))
                }
                
                for future in as_completed(future_to_section):
                    section = future_to_section[future]
                    try:
                        section_result = future.result()
                        sections.append(section_result)
                    except Exception as e:
                        print(f"❌ Error en sección {section.get('title', 'Sin título')}: {e}")
                        error_section = {
                            "id": section.get("id", "error"),
                            "title": section.get("title", "Error en procesamiento"),
                            "responses": [],
                            "error": str(e)
                        }
                        sections.append(error_section)
            
            # Sort sections by original order
            section_order = {section["id"]: i for i, section in enumerate(interview_guide.get("sections", []))}
            sections.sort(key=lambda x: section_order.get(x.get("id", ""), 999))
            
        else:
            print("➡️  Modo secuencial: procesando secciones una por una")
            for i, section in enumerate(interview_guide.get("sections", [])):
                section_result = self._process_section_with_progress(section, turns, i)
                sections.append(section_result)
        
        # Complete progress tracking
        self.progress.processing_complete()
        
        # Generate warnings
        warnings = []
        if not turns:
            warnings.append("No timestamped turns found in transcript")
        if not metadata["date"]:
            warnings.append("Could not extract date from transcript")
        if not metadata["participants"]:
            warnings.append("No participants identified")
        
        return {
            "file_name": filename,
            "metadata": metadata,
            "sections": sections,
            "warnings": warnings,
            "processing_mode": "concurrent_blocks" if concurrent else "sequential_blocks"
        }
    
    def _process_section_with_progress(self, section: dict, turns: List[TranscriptTurn], section_index: int) -> Dict:
        """Process a single section with progress updates."""
        section_id = section.get("id", "")
        section_title = section.get("title", "")
        questions = section.get("questions", [])
        
        self.progress.update_section(section_title, section_index, len(questions))
        
        # Process all questions in the section as a block
        responses = self._generate_section_responses(section, turns)
        
        return {
            "id": section_id,
            "title": section_title,
            "responses": responses
        }

def parse_interview_txt(path: str, interview_guide: dict, *, model: str = "gpt-4o-mini", concurrent: bool = True) -> dict:
    """Parse interview transcript and map to interview guide."""
    parser = InterviewParser(model=model)
    return parser.parse_interview_txt(path, interview_guide, model=model, concurrent=concurrent)
