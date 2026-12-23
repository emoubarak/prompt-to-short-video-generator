from elevenlabs import set_api_key, generate
from openai import OpenAI
from moviepy.editor import ImageSequenceClip, AudioFileClip, concatenate_videoclips
import requests
from tempfile import NamedTemporaryFile
import os
import logging
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# API clients
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
set_api_key(os.getenv("ELEVENLABS_API_KEY"))


# Voice and image generation
def generate_voice(text):
    audio = generate(text=text, voice='Adam', model="eleven_multilingual_v2")
    return audio


def generate_image(prompt):
    try:
        response = client.images.generate(
            prompt=prompt, model="dall-e-3", size="1024x1792")
        image_url = response.data[0].url
        return image_url
    except Exception as e:
        print("Image generation failed:", e)
        return None


# Video assembly


def generate_video(title, script):
    logger.info("Starting video generation")
    clips = []

    for item in script:
        logger.info(
            "Generating voice and image for: %s", item["prompt"])
        audio_binary = generate_voice(item["description"])
        image_url = generate_image(item["prompt"])

        with NamedTemporaryFile(delete=False, suffix='.mp3') as audio_file:
            audio_file.write(audio_binary)
            audio_path = audio_file.name

        img_response = requests.get(image_url)
        with NamedTemporaryFile(delete=False, suffix='.png') as img_file:
            img_file.write(img_response.content)
            img_path = img_file.name

        video_clip = ImageSequenceClip([img_path], fps=1)
        audio_clip = AudioFileClip(audio_path)
        video_clip = video_clip.set_audio(
            audio_clip).set_duration(audio_clip.duration)
        clips.append(video_clip)

    logger.info("Concatenating clips")
    final_clip = concatenate_videoclips(clips, method="compose")

    output_dir = 'static/videos'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    output_path = os.path.join(output_dir, f"{title}.mp4")
    final_clip.write_videofile(output_path, codec="libx264")
    logger.info("Video saved: %s", output_path)

    return output_path
