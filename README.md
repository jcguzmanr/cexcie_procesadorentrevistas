# Sistema de Procesamiento de Entrevistas UC

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--5--Mini-green.svg)](https://openai.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Sistema inteligente para procesar transcripciones de entrevistas de estudiantes de la Universidad Continental (UC) utilizando OpenAI GPT-5 Mini. Transforma archivos de texto sin formato en datos estructurados JSON y genera tablas Excel para análisis.

## 🚀 Características Principales

- **Procesamiento por Bloques**: Analiza secciones completas en una sola llamada a OpenAI
- **Extracción Inteligente**: Identifica automáticamente la mejor pregunta respondida por sección
- **Procesamiento en Lote**: Maneja múltiples archivos de transcripción simultáneamente
- **Generación de Excel**: Crea tablas estructuradas con orden original respetado
- **Procesamiento Concurrente**: Optimiza velocidad con ThreadPoolExecutor
- **Manejo Robusto de Errores**: Continúa procesamiento aunque fallen archivos individuales

## 📊 Resultados Generados

- **Archivos JSON estructurados** con metadatos y respuestas por sección
- **Tablas Excel** con preguntas y respuestas organizadas cronológicamente
- **Estadísticas detalladas** de procesamiento y calidad de datos
- **Métricas de rendimiento** por archivo y sección

## 🏗️ Arquitectura del Sistema

```
transcripts/ → interview_parser.py → outputs/ → create_excel_correct_order.py → Excel
     ↓              ↓                    ↓              ↓
  Archivos      Procesamiento      JSONs        Tabla Excel
   .txt         por Bloques      Estructurados   Final
```

## 📋 Requisitos

- Python 3.9+
- OpenAI API Key
- Dependencias: `pandas`, `openpyxl`, `openai`, `python-dateutil`

## 🛠️ Instalación

1. **Clonar el repositorio**:
```bash
git clone https://github.com/tu-usuario/entrevistas-uc.git
cd entrevistas-uc
```

2. **Instalar dependencias**:
```bash
pip install -r requirements.txt
```

3. **Configurar OpenAI API Key**:
```bash
export OPENAI_API_KEY="tu_api_key_aqui"
# O crear archivo config.py
```

## 🚀 Uso Rápido

### 1. Procesar Transcripciones
```bash
# Colocar archivos .txt en carpeta transcripts/
python3 process_all_transcripts.py
```

### 2. Generar Tabla Excel
```bash
# Generar tabla con orden original respetado
python3 create_excel_correct_order.py
```

### 3. Ver Resultados
- **JSONs**: Carpeta `outputs/`
- **Excel**: `tabla_entrevistas_uc_orden_original.xlsx`

## 📁 Estructura del Proyecto

```
entrevistas-uc/
├── transcripts/                    # Archivos de entrada (.txt)
├── outputs/                       # Archivos JSON generados
├── interview_parser.py            # Parser principal con IA
├── process_all_transcripts.py     # Script de procesamiento en lote
├── create_excel_correct_order.py  # Generador de Excel
├── interviewguide.json            # Guía de preguntas por sección
├── config.py                      # Configuración del sistema
└── README_PROCESS_DOCUMENTATION.md # Documentación técnica completa
```

## 🔍 Proceso de Procesamiento

### Fase 1: Análisis de Transcripciones
- **Parsing de timestamps** con regex avanzado
- **Extracción de metadatos**: fecha, duración, participantes
- **Construcción de turnos** estructurados

### Fase 2: Procesamiento con IA
- **Envío por bloques** a OpenAI GPT-5 Mini
- **Análisis contextual** de toda la transcripción
- **Selección inteligente** de la mejor pregunta respondida

### Fase 3: Generación de Datos
- **Estructuración JSON** con metadatos y respuestas
- **Validación de calidad** de respuestas
- **Manejo de errores** y recuperación

### Fase 4: Exportación a Excel
- **Preservación de orden** original de secciones
- **Traducción de IDs** a nombres legibles
- **Formato profesional** con columnas ajustadas

## 🎯 Lógica de Procesamiento por Bloques

**Innovación Clave**: En lugar de procesar pregunta por pregunta, se procesa toda la sección de una vez.

### Ventajas:
- ✅ **Eficiencia**: 1 llamada a OpenAI por sección vs. 1 por pregunta
- ✅ **Contexto**: AI analiza toda la transcripción para cada sección
- ✅ **Calidad**: Mejor selección de la pregunta más respondida
- ✅ **Costo**: Reducción significativa en llamadas a la API
- ✅ **Velocidad**: Procesamiento más rápido por archivo

### Algoritmo:
```python
# Para cada sección:
# 1. Envía TODAS las preguntas + transcripción completa
# 2. OpenAI analiza y selecciona la MEJOR pregunta respondida
# 3. Retorna SOLO esa respuesta (no todas)
# 4. Marca si se encontró respuesta o no
```

## 📊 Estructura de Salida

### Archivos JSON
```json
{
  "file_name": "Entrevista UC - Estudiante.txt",
  "metadata": {
    "title": "Título de la entrevista",
    "date": "2025-06-26",
    "duration_minutes": 45.2,
    "participants": ["Estudiante", "Entrevistador"]
  },
  "sections": [
    {
      "id": "journey_awareness_decision",
      "title": "Conocimiento y Decisión UC",
      "responses": [
        {
          "question_answered": "¿Cómo te enteraste de la UC?",
          "answer": "Cita textual exacta de la transcripción",
          "found": true
        }
      ]
    }
  ]
}
```

### Tabla Excel
- **Columnas básicas**: Archivo, Fecha, Duración (min)
- **Columnas de secciones**: Pregunta + Respuesta por cada sección
- **Orden respetado**: Exactamente como aparecen en los JSONs originales

## ⚙️ Configuración

### Variables de Entorno
```bash
OPENAI_API_KEY=tu_api_key_aqui
```

### Archivo de Configuración (`config.py`)
```python
OPENAI_API_KEY = "tu_api_key"
MODEL = "gpt-5-mini-2025-08-07"
CONCURRENT = True
TRANSCRIPTS_DIR = "transcripts/"
OUTPUTS_DIR = "outputs/"
```

## 🔧 Optimizaciones Implementadas

### 1. Procesamiento Concurrente
- **ThreadPoolExecutor** para múltiples secciones en paralelo
- **Límite de workers**: Máximo 3 secciones simultáneas
- **Preservación de orden**: Las secciones se reordenan al final

### 2. Manejo Eficiente de Memoria
- **Streaming de archivos**: No se cargan todos en memoria
- **Procesamiento incremental**: Se procesa archivo por archivo
- **Limpieza automática**: Variables temporales se liberan

### 3. Robustez y Recuperación
- **Fallback de API**: Si OpenAI falla, se marca como error
- **Validación de JSON**: Verificación de respuestas válidas
- **Continuación en lote**: Un archivo fallido no detiene el procesamiento

## 📈 Métricas y Monitoreo

### Indicadores en Tiempo Real
- **Progreso por sección** con barras visuales
- **Tiempo transcurrido** y estimado
- **Estadísticas por archivo** procesado
- **Calidad de respuestas** encontradas

### Estadísticas Finales
- **Tiempo total** de procesamiento
- **Archivos exitosos** vs. fallidos
- **Porcentaje de éxito** general
- **Respuestas encontradas** por sección

## 🚨 Troubleshooting

### Error: "OPENAI_API_KEY not found"
```bash
export OPENAI_API_KEY="tu_api_key"
# O crear archivo config.py
```

### Error: "Respuesta no es JSON válido"
- Verificar modelo y configuración de OpenAI
- El sistema marca como error y continúa

### Archivos JSON vacíos
- Verificar permisos de escritura en `outputs/`
- Revisar logs de error en consola

## 🔮 Casos de Uso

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

## 📚 Documentación Técnica

Para información detallada sobre el proceso de procesamiento, arquitectura del sistema y decisiones técnicas implementadas, consulta:

**[📖 README_PROCESS_DOCUMENTATION.md](README_PROCESS_DOCUMENTATION.md)**

## 🤝 Contribuciones

### Estructura del Código
- **Modular**: Cada funcionalidad en clase separada
- **Configurable**: Parámetros centralizados en config.py
- **Extensible**: Fácil agregar nuevas funcionalidades
- **Testeable**: Funciones puras y separación de responsabilidades

### Agregar Nuevas Funcionalidades
1. **Nuevas secciones**: Modificar `interviewguide.json`
2. **Nuevos campos**: Extender estructura de metadatos
3. **Nuevos formatos**: Implementar nuevos parsers
4. **Nuevas salidas**: Crear generadores adicionales

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo [LICENSE](LICENSE) para más detalles.

## 📞 Soporte

Para preguntas o problemas:
1. Revisar la [documentación técnica](README_PROCESS_DOCUMENTATION.md)
2. Verificar la sección de [Troubleshooting](#-troubleshooting)
3. Abrir un issue en GitHub con detalles del problema

---

**Desarrollado con ❤️ para la Universidad Continental**
