#!/usr/bin/env python3
"""
Script para procesar todos los archivos TXT de la carpeta transcripts/
Genera archivos JSON de salida con el prefijo "output_"
"""

import os
import glob
import time
from pathlib import Path
from interview_parser import parse_interview_txt
import json
from config import get_openai_api_key, get_model, get_concurrent, TRANSCRIPTS_DIR, OUTPUTS_DIR, INTERVIEW_GUIDE_FILE

def process_all_transcripts():
    """Procesa todos los archivos TXT en la carpeta transcripts/"""
    
    # Configuración
    transcripts_dir = TRANSCRIPTS_DIR
    output_dir = OUTPUTS_DIR
    
    # Crear directorio de salida si no existe
    os.makedirs(output_dir, exist_ok=True)
    
    # Buscar todos los archivos TXT
    txt_files = glob.glob(os.path.join(transcripts_dir, "*.txt"))
    
    if not txt_files:
        print("❌ No se encontraron archivos TXT en la carpeta 'transcripts/'")
        print("   Coloca tus archivos de transcripción en esa carpeta y ejecuta de nuevo")
        return
    
    print(f"🚀 PROCESANDO {len(txt_files)} ARCHIVOS DE TRANSCRIPCIÓN")
    print("=" * 60)
    
    # Cargar la guía de entrevista
    try:
        with open(INTERVIEW_GUIDE_FILE, "r", encoding="utf-8") as f:
            interview_guide = json.load(f)
        print(f"✅ Guía de entrevista cargada: {len(interview_guide['sections'])} secciones")
    except Exception as e:
        print(f"❌ Error cargando {INTERVIEW_GUIDE_FILE}: {e}")
        return
    
    # Procesar cada archivo
    successful = 0
    failed = 0
    total_start_time = time.time()
    
    for i, txt_file in enumerate(txt_files, 1):
        filename = os.path.basename(txt_file)
        name_without_ext = os.path.splitext(filename)[0]
        output_file = os.path.join(output_dir, f"output_{name_without_ext}.json")
        
        print(f"\n📁 ARCHIVO {i}/{len(txt_files)}: {filename}")
        print("-" * 40)
        
        try:
            # Procesar el archivo
            print(f"🔄 Procesando {filename}...")
            start_time = time.time()
            
            result = parse_interview_txt(
                path=txt_file,
                interview_guide=interview_guide,
                model=get_model(),
                concurrent=get_concurrent()
            )
            
            processing_time = time.time() - start_time
            
            # Guardar resultado
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            
            # Mostrar estadísticas
            sections = result.get('sections', [])
            responses_found = sum(1 for section in sections 
                               if section.get('responses') and section['responses'][0].get('found', False))
            
            print(f"✅ COMPLETADO en {processing_time:.2f}s")
            print(f"   📊 Secciones: {len(sections)}")
            print(f"   🎯 Respuestas encontradas: {responses_found}/{len(sections)} ({responses_found/len(sections)*100:.1f}%)")
            print(f"   💾 Guardado en: {output_file}")
            
            successful += 1
            
        except Exception as e:
            print(f"❌ ERROR procesando {filename}: {str(e)}")
            failed += 1
    
    # Resumen final
    total_time = time.time() - total_start_time
    
    print("\n" + "=" * 60)
    print("🎉 PROCESAMIENTO COMPLETADO")
    print("=" * 60)
    print(f"📊 RESUMEN FINAL:")
    print(f"   • Archivos procesados: {successful + failed}")
    print(f"   • Exitosos: {successful} ✅")
    print(f"   • Fallidos: {failed} ❌")
    print(f"   • Tiempo total: {total_time:.2f} segundos")
    print(f"   • Promedio por archivo: {total_time/(successful + failed):.2f} segundos")
    
    if successful > 0:
        print(f"\n📁 Archivos de salida guardados en la carpeta: {output_dir}/")
        print("   Cada archivo tiene el formato: output_[nombre_original].json")
    
    if failed > 0:
        print(f"\n⚠️  {failed} archivo(s) fallaron. Revisa los errores arriba.")

if __name__ == "__main__":
    # Verificar que existe la API key
    api_key = get_openai_api_key()
    if not api_key:
        print("❌ OPENAI_API_KEY no está configurada")
        print("   Verifica el archivo config.py o ejecuta: export OPENAI_API_KEY='tu-api-key'")
        exit(1)
    
    # Configurar la API key para esta sesión
    os.environ['OPENAI_API_KEY'] = api_key
    
    print(f"🔑 API Key configurada automáticamente desde config.py")
    print(f"🤖 Modelo por defecto: {get_model()}")
    print(f"⚡ Concurrencia: {'Sí' if get_concurrent() else 'No'}")
    print()
    
    process_all_transcripts()
