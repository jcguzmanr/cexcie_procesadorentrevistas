#!/usr/bin/env python3

import json
import pandas as pd
from pathlib import Path

def main():
    outputs_dir = Path('outputs')
    
    if not outputs_dir.exists():
        print("Error: La carpeta 'outputs' no existe.")
        return
    
    json_files = list(outputs_dir.glob('*.json'))
    
    if not json_files:
        print("No se encontraron archivos JSON en la carpeta 'outputs'.")
        return
    
    print(f"Procesando {len(json_files)} archivos JSON...")
    
    # Definir el orden correcto de las secciones basado en los JSONs originales
    section_order = [
        'journey_awareness_decision',
        'journey_application_enrollment', 
        'journey_transition_first_moments',
        'academic_life',
        'services_cas',
        'services_wellbeing',
        'extracurriculars',
        'general_experience',
        'closing'
    ]
    
    # Traducciones de secciones
    translations = {
        'journey_awareness_decision': 'Conocimiento y Decisión UC',
        'journey_application_enrollment': 'Postulación y Matrícula',
        'journey_transition_first_moments': 'Transición y Primeros Momentos',
        'academic_life': 'Vida Académica',
        'services_cas': 'Servicios CAS',
        'services_wellbeing': 'Servicios Bienestar',
        'extracurriculars': 'Actividades Extracurriculares',
        'general_experience': 'Experiencia General',
        'closing': 'Cierre y Recomendaciones'
    }
    
    all_data = []
    
    for json_file in json_files:
        print(f"Procesando: {json_file.name}")
        
        try:
            with open(json_file, 'r', encoding='utf-8') as file:
                data = json.load(file)
            
            filename = json_file.name.replace('.json', '').replace('output_', '').replace('_ Transcript', '')
            
            extracted_data = {
                'Archivo': filename,
                'Fecha': data.get('metadata', {}).get('date', 'N/A'),
                'Duración (min)': data.get('metadata', {}).get('duration_minutes', 'N/A')
            }
            
            # Procesar cada sección en el orden correcto
            for section_id in section_order:
                section_name = translations.get(section_id, section_id.replace('_', ' ').title())
                question_col = f"{section_name} - Pregunta"
                answer_col = f"{section_name} - Respuesta"
                
                # Buscar la sección en los datos del JSON
                section = None
                for s in data.get('sections', []):
                    if s.get('id') == section_id:
                        section = s
                        break
                
                if section and section.get('responses') and len(section['responses']) > 0:
                    first_response = section['responses'][0]
                    question = first_response.get('question_answered', 'N/A')
                    answer = first_response.get('answer', 'N/A')
                    
                    extracted_data[question_col] = question
                    extracted_data[answer_col] = answer
                else:
                    extracted_data[question_col] = 'N/A'
                    extracted_data[answer_col] = 'N/A'
            
            all_data.append(extracted_data)
            
        except Exception as e:
            print(f"Error procesando {json_file}: {e}")
    
    if not all_data:
        print("No se pudo extraer datos de ningún archivo.")
        return
    
    df = pd.DataFrame(all_data)
    
    # Definir el orden correcto de las columnas
    basic_columns = ['Archivo', 'Fecha', 'Duración (min)']
    
    # Crear las columnas de secciones en el orden correcto
    section_columns = []
    for section_id in section_order:
        section_name = translations.get(section_id, section_id.replace('_', ' ').title())
        question_col = f"{section_name} - Pregunta"
        answer_col = f"{section_name} - Respuesta"
        section_columns.extend([question_col, answer_col])
    
    # Reorganizar el DataFrame con el orden correcto
    final_columns = basic_columns + section_columns
    df = df[final_columns]
    
    output_filename = 'tabla_entrevistas_uc_orden_original.xlsx'
    
    df.to_excel(output_filename, index=False)
    
    print(f"\n¡Tabla Excel generada exitosamente!")
    print(f"Archivo: {output_filename}")
    print(f"Filas procesadas: {len(df)}")
    print(f"Columnas generadas: {len(df.columns)}")
    
    print("\nColumnas generadas (en orden original):")
    for i, col in enumerate(df.columns, 1):
        print(f"{i:2d}. {col}")
    
    print(f"\nESTADÍSTICAS DE LA TABLA:")
    print(f"• Total de entrevistas: {len(df)}")
    print(f"• Total de secciones por entrevista: {(len(df.columns) - 3) // 2}")
    print(f"• Columnas de preguntas: {len([col for col in df.columns if 'Pregunta' in col])}")
    print(f"• Columnas de respuestas: {len([col for col in df.columns if 'Respuesta' in col])}")
    
    print(f"\nORDEN DE SECCIONES RESPETADO:")
    for i, section_id in enumerate(section_order, 1):
        section_name = translations.get(section_id, section_id.replace('_', ' ').title())
        print(f"{i}. {section_name}")

if __name__ == "__main__":
    main()
