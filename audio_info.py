import sys
import os
import re

def get_audio_info(file_path):
    """
    Минимальная функция для получения информации из аудиофайла (WAV или MP3)
    Возвращает (author, title, moods) или None
    """
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == '.wav':
        try:
            from wavtoolkit import WavFile
            wav = WavFile(file_path)
            
            author = "Unknown"
            title = os.path.splitext(os.path.basename(file_path))[0]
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
                        moods = [p.split('/')[0].strip() for p in mood_match.group(1).split(',')]
            
            return author, title, moods
        except:
            return None
    
    elif ext == '.mp3':
        try:
            from mutagen.easyid3 import EasyID3
            audio = EasyID3(file_path)
            
            author = audio.get('artist', ['Unknown'])[0]
            title = audio.get('title', [os.path.splitext(os.path.basename(file_path))[0]])[0]
            moods = []
            
            comment = audio.get('comment', [''])[0]
            if comment:
                mood_match = re.search(r'Mood:\s*([^;]+)', comment)
                if mood_match:
                    moods = [p.split('/')[0].strip() for p in mood_match.group(1).split(',')]
            else:
                moods = get_mp3_mood(file_path)
    
            return author, title, moods
        except:
            return None
    
    return None

def get_mp3_mood(file_path):
    """Специально для MP3 - извлекает Mood"""
    try:
        from mutagen import File
        audio = File(file_path)
        
        if audio is None:
            return None
        
        # Собираем все текстовые данные
        all_text = ""
        
        if hasattr(audio, 'tags') and audio.tags:
            for tag in audio.tags.values():
                all_text += str(tag) + " "
        
        # Ищем Mood
        mood_match = re.search(r'Mood:\s*([^;]+)', all_text, re.IGNORECASE)
        if mood_match:
            moods = [p.split('/')[0].strip() for p in mood_match.group(1).split(',')]
            return moods
        
        return []
        
    except Exception as e:
        print(f"Ошибка: {e}")
        return None

def print_audio_info(file_path):
    """Выводит информацию одной строкой"""
    info = get_audio_info(file_path)
    if info:
        author, title, moods = info
        mood_str = ', '.join(moods) if moods else ""
        print(f"{author} - {title} ({mood_str})" if moods else f"{author} - {title}")
    else:
        print(f"Ошибка: {file_path}")

if __name__ == "__main__":
    for f in sys.argv[1:]:
        print_audio_info(f)
