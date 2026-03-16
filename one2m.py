import sys
from wavtoolkit import WavFile
import re

def get_info(file_path):
    """Минимальная функция для вывода в нужном формате"""
    wav = WavFile(file_path)
    
    author = "Unknown"
    title = "Unknown"
    moods = []
    
    if wav.metadata_info:
        if 'IART' in wav.metadata_info:
            author = wav.metadata_info['IART'].decode('utf-8', errors='ignore').strip()
        if 'INAM' in wav.metadata_info:
            title = wav.metadata_info['INAM'].decode('utf-8', errors='ignore').strip()
        if 'ICMT' in wav.metadata_info:
            comment = wav.metadata_info['ICMT'].decode('utf-8', errors='ignore')
            mood_match = re.search(r'Mood:\s*([^;]+)', comment)
            if mood_match:
                mood_parts = [p.split('/')[0].strip() for p in mood_match.group(1).split(',')]
                moods = [m for m in mood_parts if m]
    
    mood_str = ', '.join(moods)
    print(f"{author} - {title} ({mood_str})" if moods else f"{author} - {title}")

if __name__ == "__main__":
    get_info(sys.argv[1] if len(sys.argv) > 1 else input("Файл: "))
