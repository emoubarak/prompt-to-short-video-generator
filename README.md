# Prompt-to-short video generator

A small Flask app for short-video creators: it turns a JSON script into a vertical MP4, with one DALL-E 3 image and one
ElevenLabs voice-over per scene.

> **Image generation no longer works as written:** OpenAI shut down DALL-E 3 on 12 May 2026
> ([deprecations](https://developers.openai.com/api/docs/deprecations)) and the code still calls it.

## Scope

- Owns: turning a JSON script into a vertical MP4 with voice-over and one image per scene.
- Does not: write the script, post the video, or currently generate images (see the note above).

## Data sources

External pages checked 2026-12-24.

- Script and output: local.
- Images: OpenAI API with `dall-e-3`, [shut down on 12 May 2026](https://developers.openai.com/api/docs/deprecations).
- Voice: [ElevenLabs API](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).

## Install

Python 3.12 (the pinned NumPy does not build on 3.14).

```sh
git clone https://github.com/emoubarak/prompt-to-short-video-generator.git
cd prompt-to-short-video-generator
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Set the two keys in `.env`:

- `OPENAI_API_KEY`: images (DALL-E 3).
- `ELEVENLABS_API_KEY`: voice-over.

The app does not start if `OPENAI_API_KEY` is unset. Both APIs bill the calls.

## Usage

```sh
flask run
```

Open `http://127.0.0.1:5000/`, enter a title and a JSON script, and submit. The page returns a download link; the file
is written to `static/videos/<title>.mp4`.

The script is a list of scenes. `description` is the text read aloud, `prompt` describes the image shown meanwhile:

```
[
   {
      "description": "Hey, trendsetters! Ever wonder why our phones are smarter than us in predicting our next move? Let's dive into the world of AI - it's not all about robots taking over!",
      "prompt": "A vertical image of a playful, futuristic cityscape with whimsical robots interacting with young people, using tablets and smartphones. The robots are cartoon-like and friendly, embodying a positive vision of AI."
   },
   {
      "description": "Picture this: you're scrolling through TikTok, and boom! There's a video you didn't know you needed. That's AI, learning from your likes. Pretty cool, huh?",
      "prompt": "A vertical image of a person's hand holding a smartphone, displaying a TikTok feed. The screen shows an AI icon analyzing the user's preferences, surrounded by a halo of various TikTok video thumbnails."
   },
   {
      "description": "But wait, it's not just about fun. AI helps in healthcare, making diagnoses faster. It's saving lives, guys, while we're saving TikTok videos!",
      "prompt": "A vertical image showing a friendly robot assisting a doctor in a futuristic medical facility. The robot is displaying health data on a screen, while the doctor examines it attentively."
   },
   {
      "description": "So, next time your phone suggests that perfect song or a TikTok challenge, remember - there's a whole AI world behind it. Wanna know more about AI's cool side? Swipe up and follow for more!",
      "prompt": "A vertical image of a smartphone displaying a colorful and dynamic graph representing AI's influence in various areas like music, social media, and healthcare, with a 'Swipe Up' arrow at the bottom."
   }
]
```

## Writing scripts with a chat model

The app does not write scripts. This prompt asks a chat model for one in the expected format:

```
{
   "description":"Creation of scripts for TikTok videos targeted at a young and dynamic audience. The scripts should use contemporary language and cultural references.",
   "objectives":[
      {
         "Audience Understanding":"Adapt your messages to resonate with a young and dynamic audience on TikTok, using contemporary cultural references."
      },
      {
         "Value Content":"Each video should offer enriching or entertaining content, providing added value to the audience."
      },
      {
         "Engaging Hook":"Start each video with a captivating hook, consisting of a single sentence, lasting a maximum of 3 seconds, to instantly capture attention."
      },
      {
         "Engaging Main Content":"Develop your subject matter concisely and interactively, with anecdotes, demonstrations, or dialogues, to maintain engagement."
      },
      {
         "Conclusive Call to Action":"Conclude with a clear call to action, encouraging interactions and follow-up for more content."
      },
      {
         "Script Length":"The script should cover a video duration of 40 seconds to 1 minute 30 seconds, with a brisk pace to maintain engagement."
      }
   ],
   "formatting_guidelines":"Scripts should be concise, with a maximum duration of 1 minute 30 seconds, addressing the audience directly with direct and engaging language.",
   "response_format":{
      "format":"Each response should be formatted in JSON, including a list of objects with 'description' and 'prompt'.",
      "description":"Text for quick and captivating script, designed to maintain a brisk pace and avoid lingering on a single image for too long.",
      "prompt":"Detailed description for a static vertical image, complementing a specific section of the script. The image should enhance the content, be relevant, and reinforce the script's message without using videos, animations, text, or graphics. [ATTENTION] It must be clearly stated that the image is vertical in every prompt, and great care must be taken to ensure that it does NOT describe ANY textual content."
   },
   "final_description":"After the JSON response, include a concise and appealing description for the TikTok video, effectively summarizing the content and encouraging engagement."
}
```

## How it works

`app.py` serves the form and `POST /generate_video`. `main.py` handles each scene in turn: voice-over (ElevenLabs,
voice "Adam", `eleven_multilingual_v2`), image (DALL-E 3, 1024x1792), a still clip as long as the audio. MoviePy
concatenates the clips and encodes H.264.

## Limits

- Local, single-user tool: no authentication, and the title is used as a file name without sanitising. Do not expose it
  to a network.
- Generation is synchronous: the request stays open until the video is encoded.
- The image model (`dall-e-3`) is retired, so a generation request fails. A failed image call fails the whole video.
- No automated tests.

## License

[MIT](LICENSE)
