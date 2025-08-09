import chardet
import json
import os
import subprocess
import re
import requests

def extract_subtitles(video_file, index, language):
    # This function will extract subtitles from the given video file using ffmpeg
    # using the specified index.

    suffix = f"_{language}.srt"
    output_file = get_output_file(video_file, directory="./Active files", suffix=suffix)

    # Extract command for ffmpeg
    command = [
        "ffmpeg",
        "-i", video_file,
        "-map", f"0:{index}",  # Using the specified index for the subtitle stream
        "-c:s", "srt",
        "-metadata:s:s:0", f"language={language}",
        output_file
    ]

    print(f"Command:\n{' '.join(command)}\n")
    subprocess.run(command, check=True)

    # Return the output file path
    return output_file

def available_subtitles(video_file):
    # This function will output the available subtitles in the video file.
    command = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "s",
        "-show_entries", "stream=index:stream_tags=language,title:stream=codec_name",
        "-of", "json",
        video_file
    ]

    print(f"Command:\n{' '.join(command)}\n")
    result = subprocess.run(command, capture_output=True, text=True)

    if not result.stdout:
        return []
    
    try:
        info = json.loads(result.stdout)
        subtitles = []

        for stream in info.get('streams', []):
            index = stream.get('index')
            codec = stream.get('codec_name')
            tags = stream.get('tags', {})
            language = tags.get('language', 'unknown')
            title = tags.get('title', '')
            subtitles.append(f"{index} - {title} - {codec.upper()} - {language}")

        return subtitles
    except Exception as e:
        print(f"Error parsing ffprobe output: {e}")
        return []
    
def get_streams(video_file):
    result = subprocess.run([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", video_file
    ], capture_output=True, text=True)

    return json.loads(result.stdout).get("streams", [])

def remove_english_and_subtitles(video_file):
    video_suffix = os.path.splitext(video_file)[1]
    output_file = get_output_file(video_file, directory="./Active files", suffix="_no_english" + video_suffix)
    print(f"Output file: {output_file}")

    streams = get_streams(video_file)
    map_args = []
    has_audio = False

    for stream in streams:
        index = stream["index"]
        codec_type = stream["codec_type"]
        tags = stream.get("tags", {})
        lang = tags.get("language", "und").lower()

        if codec_type == "video":
            map_args += ["-map", f"0:{index}"]
        if codec_type == "audio" and (not lang or lang != "eng"):
            map_args += ["-map", f"0:{index}"]
            has_audio = True
        elif codec_type == "attachment":
            continue
            # if tags.get("filename", "").strip():
            #     map_args += ["-map", f"0:{index}"]

    if not has_audio:
        raise Exception("No non-English audio streams found.")

    command = [
        "ffmpeg",
        "-i", video_file,
        *map_args,
        # "-map_metadata", "-1",
        "-c", "copy",
        output_file
    ]

    print("Command:\n" + " ".join(command) + "\n")
    subprocess.run(command, check=True)


def get_output_file(file, directory="./Active files", suffix="_en.srt"):
    # Make sure output directory exists
    output_dir = directory
    os.makedirs(output_dir, exist_ok=True)

    # Create a safe base name from the video file
    base_name = os.path.splitext(os.path.basename(file))[0]
    safe_base_name = re.sub(r'[^\w\d_\-]', '_', base_name)

    # Create full output path
    output_file = os.path.join(output_dir, f"{safe_base_name}{suffix}")
    return output_file

def get_non_english_audio_indices(video_file):
    command = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "a",
        "-show_entries", "stream=index:stream_tags=language",
        "-of", "json",
        video_file
    ]

    result = subprocess.run(command, capture_output=True, text=True)
    audio_streams = json.loads(result.stdout).get("streams", [])

    non_eng_indices = []
    for stream in audio_streams:
        lang = stream.get("tags", {}).get("language", "und").lower()
        if lang != "eng":
            non_eng_indices.append(stream["index"])
    
    return non_eng_indices

def parse_srt(file_path):
    print(f"Opening file: {file_path}", flush=True)
    encoding = detect_encoding(file_path)
    print(f"Detected encoding: {encoding}", flush=True)
    with open(file_path, 'r', encoding=encoding) as f:
        block = []
        for line_num, line in enumerate(f, start=1):
            print(f"Reading line {line_num}: {line.strip()}")
            line = line.strip()
            if line == "":
                if block:
                    print(f"Yielding block: {block}")
                    yield parse_block(block)
                    block = []
            else:
                block.append(line)
        if block:
            print(f"Yielding final block: {block}")
            yield parse_block(block)

def parse_block(lines):
    index = int(lines[0])
    start_time, end_time = lines[1].split(" --> ")
    text = "\n".join(lines[2:])
    return {
        "index": index,
        "start": start_time.strip(),
        "end": end_time.strip(),
        "text": text
    }

def translate_text(text):
    print("Translating text:", text)
    response = requests.post("http://127.0.0.1:8000/translate", json={"text": text})
    response.raise_for_status()
    print("Translation response:", response.json()['translation'])
    return response.json()["translation"]

def write_srt(blocks, output_file_path):
    with open(output_file_path, 'w', encoding='utf-8') as f:
        for block in blocks:
            f.write(f"{block['index']}\n")
            f.write(f"{block['start']} --> {block['end']}\n")
            f.write(block['text'] + "\n\n")

def translate_srt_file(input_path, output_path):
    translated_blocks = []
    i = 0
    for block in parse_srt(input_path):
        translated_text = translate_text(block['text'])
        block['text'] = translated_text
        translated_blocks.append(block)
        i += 1

    write_srt(translated_blocks, output_path)

def detect_encoding(file_path):
    with open(file_path, 'rb') as f:
        raw_data = f.read()
        result = chardet.detect(raw_data)
        return result['encoding']