# Documentación del Proceso de Procesamiento de Entrevistas UC

## Resumen del Sistema

Este sistema procesa transcripciones de entrevistas de estudiantes de la Universidad Continental (UC) utilizando inteligencia artificial para extraer respuestas estructuradas a preguntas específicas. El proceso transforma archivos de texto sin formato en datos JSON estructurados y luego genera tablas Excel para análisis.

## Arquitectura del Sistema

### Componentes Principales

1. **`interview_parser.py`** - Parser principal con procesamiento por bloques
2. **`process_all_transcripts.py`** - Script de procesamiento en lote
3. **`interviewguide.json`** - Guía estructurada de preguntas por sección
4. **`create_excel_correct_order.py`** - Generador de tablas Excel

## Flujo de Procesamiento Detallado

### 1. Preparación de Datos de Entrada

#### Estructura de Transcripciones
- **Formato**: Archivos `.txt` con timestamps y texto de entrevistas
- **Ubicación**: Carpeta `transcripts/`
- **Estructura esperada**:
  ```
  mm:ss - Nombre del Hablante
  Texto de la respuesta...
  
  mm:ss - Otro Hablante
  Otra respuesta...
  ```

#### Guía de Entrevista (`interviewguide.json`)
- **9 secciones** con IDs únicos y títulos descriptivos
- **Preguntas múltiples** por sección (2-9 preguntas)
- **Orden lógico** del journey del estudiante:
  1. Conocimiento y Decisión UC
  2. Postulación y Matrícula
  3. Transición y Primeros Momentos
  4. Vida Académica
  5. Servicios CAS
  6. Servicios Bienestar
  7. Actividades Extracurriculares
  8. Experiencia General
  9. Cierre y Recomendaciones

### 2. Procesamiento Individual por Archivo

#### Fase 1: Extracción de Metadatos
```python
def _extract_metadata(self, lines: List[str], filename: str) -> Dict[str, Any]:
    # Extrae título, fecha, duración y participantes
    # Parsea timestamps para calcular duración total
    # Identifica participantes únicos
```

**Proceso**:
1. **Análisis de líneas iniciales** para título y fecha
2. **Parsing de timestamps** con regex `^\s*(\d+):(\d{2})\s*-\s*(.+)$`
3. **Cálculo de duración** basado en el último timestamp
4. **Identificación de participantes** únicos

#### Fase 2: Construcción de Estructura de Turnos
```python
def _build_transcript_turns(self, lines: List[str]) -> List[TranscriptTurn]:
    # Convierte líneas en objetos TranscriptTurn estructurados
    # Mantiene timestamps, hablantes y texto asociado
```

**Estructura de Datos**:
```python
@dataclass
class TranscriptTurn:
    timestamp: str      # Formato mm:ss
    speaker: str        # Nombre del hablante
    text: str          # Texto completo del turno
    line_number: int   # Número de línea en archivo original
```

#### Fase 3: Procesamiento por Secciones (Procesamiento por Bloques)

**Innovación Clave**: En lugar de procesar pregunta por pregunta, se procesa toda la sección de una vez.

```python
def _generate_section_responses(self, section: dict, turns: List[TranscriptTurn]) -> List[Dict]:
    # Procesa TODAS las preguntas de una sección en una sola llamada a OpenAI
    # Retorna solo la MEJOR respuesta encontrada para esa sección
```

**Prompt de OpenAI**:
```
Eres un analista experto analizando una transcripción de entrevista completa.

SECCIÓN: [Nombre de la sección]
PREGUNTAS DISPONIBLES:
1. [Pregunta 1]
2. [Pregunta 2]
...

TRANSCRIPCIÓN COMPLETA (con timestamps):
[Texto completo con formato [mm:ss - Hablante]: Respuesta]

INSTRUCCIONES:
1. Analiza TODO el texto para encontrar respuestas a las preguntas de esta sección
2. Identifica CUÁL pregunta se respondió mejor en el texto
3. Proporciona la RESPUESTA TEXTUAL DIRECTA (cita exacta)
4. NO respondas todas las preguntas, solo la que mejor se respondió

Retorna un JSON SIMPLE:
{
  "question_answered": "Número y texto de la pregunta que se respondió mejor",
  "answer": "CITA TEXTUAL EXACTA de la transcripción (verbatim)"
}
```

**Configuración de OpenAI**:
- **Modelo**: `gpt-5-mini-2025-08-07` (configurable)
- **Temperatura**: 0 (determinístico)
- **Formato de respuesta**: JSON obligatorio
- **Max tokens**: 9000
- **Timeout**: Configurado por defecto

### 3. Procesamiento en Lote

#### Script Principal: `process_all_transcripts.py`

**Flujo de Ejecución**:
1. **Configuración inicial**:
   - Carga configuración desde `config.py`
   - Verifica existencia de carpeta `transcripts/`
   - Carga `interviewguide.json`

2. **Procesamiento secuencial**:
   - Itera sobre cada archivo `.txt`
   - Llama a `parse_interview_txt()` para cada archivo
   - Guarda resultado en `outputs/output_[nombre].json`

3. **Manejo de errores**:
   - Continúa procesamiento aunque falle un archivo
   - Registra errores y estadísticas
   - Genera resumen final

#### Modos de Procesamiento

**Modo Concurrente** (por defecto):
```python
with ThreadPoolExecutor(max_workers=min(3, total_sections)) as executor:
    # Procesa hasta 3 secciones en paralelo
    # Mantiene orden original de secciones
```

**Modo Secuencial**:
```python
for i, section in enumerate(interview_guide.get("sections", [])):
    section_result = self._process_section_with_progress(section, turns, i)
```

### 4. Generación de Tablas Excel

#### Script: `create_excel_correct_order.py`

**Proceso de Transformación**:
1. **Lectura de archivos JSON**: Procesa todos los archivos en `outputs/`
2. **Extracción de datos**: Metadatos + respuestas por sección
3. **Traducción de IDs**: Convierte IDs técnicos a nombres legibles
4. **Preservación de orden**: Mantiene el orden original de las secciones
5. **Generación de Excel**: Crea tabla con formato y columnas ajustadas

**Estructura de Salida**:
- **Columnas básicas**: Archivo, Fecha, Duración (min)
- **Columnas de secciones**: Pregunta + Respuesta por cada sección
- **Orden respetado**: Exactamente como aparecen en los JSONs originales

## Lógica de Procesamiento por Bloques

### Ventajas del Enfoque por Bloques

1. **Eficiencia**: Una llamada a OpenAI por sección vs. una por pregunta
2. **Contexto completo**: AI analiza toda la transcripción para cada sección
3. **Calidad de respuesta**: Mejor selección de la pregunta más respondida
4. **Costo reducido**: Menos llamadas a la API de OpenAI
5. **Velocidad**: Procesamiento más rápido por archivo

### Algoritmo de Selección de Respuestas

```python
# Para cada sección:
# 1. Envía TODAS las preguntas + transcripción completa
# 2. OpenAI analiza y selecciona la MEJOR pregunta respondida
# 3. Retorna SOLO esa respuesta (no todas)
# 4. Marca si se encontró respuesta o no
```

## Configuración del Sistema

### Variables de Entorno
```bash
OPENAI_API_KEY=tu_api_key_aqui
```

### Archivo de Configuración (`config.py`)
```python
# Configuración de OpenAI
OPENAI_API_KEY = "tu_api_key"
MODEL = "gpt-5-mini-2025-08-07"
CONCURRENT = True

# Directorios
TRANSCRIPTS_DIR = "transcripts/"
OUTPUTS_DIR = "outputs/"
INTERVIEW_GUIDE_FILE = "interviewguide.json"
```

## Manejo de Errores y Robustez

### Estrategias de Recuperación
1. **Fallback de API**: Si OpenAI falla, se marca como "Error en procesamiento"
2. **Validación de JSON**: Verificación de respuestas válidas de OpenAI
3. **Continuación en lote**: Un archivo fallido no detiene el procesamiento
4. **Logging detallado**: Registro de errores para debugging

### Validaciones Implementadas
- **Archivos de entrada**: Verificación de existencia y formato
- **Respuestas de OpenAI**: Validación de JSON y contenido
- **Metadatos**: Verificación de campos requeridos
- **Estructura de secciones**: Validación de formato esperado

## Métricas y Monitoreo

### Indicadores de Progreso
```python
class ProgressIndicator:
    # Muestra progreso en tiempo real:
    # - Sección actual / total
    # - Tiempo transcurrido
    # - Barra de progreso visual
    # - Estadísticas por sección
```

### Estadísticas de Salida
- **Tiempo total de procesamiento**
- **Archivos procesados exitosamente**
- **Archivos con errores**
- **Respuestas encontradas por sección**
- **Porcentaje de éxito general**

## Optimizaciones Implementadas

### 1. Procesamiento Concurrente
- **ThreadPoolExecutor** para procesar múltiples secciones en paralelo
- **Límite de workers**: Máximo 3 secciones simultáneas
- **Preservación de orden**: Las secciones se reordenan al final

### 2. Procesamiento por Bloques
- **Una llamada por sección** vs. una por pregunta
- **Reducción de 9 llamadas a 1** por archivo
- **Ahorro de costos** significativo en API

### 3. Manejo Eficiente de Memoria
- **Streaming de archivos**: No se cargan todos en memoria
- **Procesamiento incremental**: Se procesa archivo por archivo
- **Limpieza automática**: Variables temporales se liberan

## Casos de Uso y Escenarios

### Escenario 1: Procesamiento Inicial
```bash
# 1. Colocar archivos .txt en transcripts/
# 2. Ejecutar: python3 process_all_transcripts.py
# 3. Revisar archivos JSON generados en outputs/
```

### Escenario 2: Generación de Tabla Excel
```bash
# 1. Asegurar que outputs/ contenga archivos JSON
# 2. Ejecutar: python3 create_excel_correct_order.py
# 3. Abrir tabla_entrevistas_uc_orden_original.xlsx
```

### Escenario 3: Reprocesamiento Selectivo
```bash
# 1. Modificar interviewguide.json si es necesario
# 2. Ejecutar process_all_transcripts.py para archivos específicos
# 3. Regenerar Excel con create_excel_correct_order.py
```

## Consideraciones de Escalabilidad

### Límites Actuales
- **Archivos por lote**: Sin límite teórico
- **Tamaño de archivo**: Limitado por tokens de OpenAI (9000)
- **Concurrencia**: Máximo 3 secciones simultáneas
- **API Rate Limits**: Depende del plan de OpenAI

### Posibles Mejoras
1. **Procesamiento distribuido**: Múltiples instancias
2. **Queue de procesamiento**: Redis/RabbitMQ para colas
3. **Caching de respuestas**: Evitar reprocesamiento
4. **Monitoreo en tiempo real**: Dashboard de progreso

## Troubleshooting Común

### Error: "OPENAI_API_KEY not found"
```bash
# Solución: Configurar variable de entorno
export OPENAI_API_KEY="tu_api_key"
# O crear archivo config.py con la clave
```

### Error: "Respuesta no es JSON válido"
- **Causa**: OpenAI retornó texto no-JSON
- **Solución**: Verificar modelo y configuración
- **Workaround**: El sistema marca como error y continúa

### Archivos JSON vacíos o corruptos
- **Verificar**: Permisos de escritura en carpeta outputs/
- **Revisar**: Logs de error en consola
- **Solución**: Reprocesar archivo específico

## Contribuciones y Desarrollo

### Estructura del Código
- **Modular**: Cada funcionalidad en clase separada
- **Configurable**: Parámetros centralizados en config.py
- **Extensible**: Fácil agregar nuevas funcionalidades
- **Testeable**: Funciones puras y separación de responsabilidades

### Agregar Nuevas Funcionalidades
1. **Nuevas secciones**: Modificar interviewguide.json
2. **Nuevos campos**: Extender estructura de metadatos
3. **Nuevos formatos**: Implementar nuevos parsers
4. **Nuevas salidas**: Crear generadores adicionales

Esta documentación proporciona una visión completa del sistema de procesamiento de entrevistas, desde la entrada de datos hasta la generación de tablas Excel, explicando cada paso del proceso y las decisiones técnicas implementadas.
