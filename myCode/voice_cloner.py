#!/usr/bin/env python3
# Filename: voice_cloner.py

"""
Voice Cloning Engine using Coqui TTS.

This module provides the VoiceCloner class, which enables speech synthesis
from text with optional voice cloning. It supports English, French, and Arabic,
and automatically converts input audio to WAV format if needed.
"""

import os
import sys
import subprocess
from langdetect import detect
from TTS.api import TTS


class VoiceCloner:
    """A class to perform Text-to-Speech (TTS) synthesis with voice cloning using Coqui TTS.

    Attributes:
        model_en (str): Model name/path for English/French TTS.
        model_ar (str): Model name/path for Arabic TTS.
        tts (TTS): Loaded TTS model instance.
    """

    def __init__(self,
                 model_en="tts_models/multilingual/multi-dataset/your_tts",
                 model_ar="tts_models/multilingual/multi-dataset/xtts_v2"):
        """Initialize the VoiceCloner with default models.

        Args:
            model_en (str, optional): Path or name of the English/French TTS model.
                                      Defaults to "tts_models/multilingual/multi-dataset/your_tts".
            model_ar (str, optional): Path or name of the Arabic TTS model.
                                      Defaults to "tts_models/multilingual/multi-dataset/xtts_v2".
        """
        self.model_en = model_en
        self.model_ar = model_ar
        self.tts = None

    def detect_language(self, text):
        """Detect the language of the given text.

        Args:
            text (str): Input text to analyze.

        Returns:
            str: Detected language code (e.g., 'en', 'fr', 'ar').
        """
        return detect(text)

    def load_model(self, language_code):
        """Load the appropriate TTS model based on detected language.

        Args:
            language_code (str): The ISO code of the detected language.

        Raises:
            ValueError: If the detected language is unsupported.
        """
        if language_code in ["en", "fr"]:
            print("\n🔤 English/French detected → Using YourTTS model.")
            self.tts = TTS(model_name=self.model_en)
        elif language_code == "ar":
            print("\n🔠 Arabic detected → Using XTTS v2 model.")
            self.tts = TTS(model_name=self.model_ar, progress_bar=False)
        else:
            raise ValueError(f"\n❌ Unsupported language: {language_code}")

    def convert_to_wav(self, input_audio_path):
        """Convert an audio file to WAV format using ffmpeg if necessary.

        Args:
            input_audio_path (str): Path to the input audio file.

        Returns:
            str: Path to the WAV file (original if already .wav, or converted file).

        Raises:
            RuntimeError: If ffmpeg conversion fails.
        """
        if input_audio_path.lower().endswith(".wav"):
            return input_audio_path

        wav_path = os.path.splitext(input_audio_path)[0] + ".wav"
        print(f"\n🔄 Converting {input_audio_path} to {wav_path} using ffmpeg...")

        try:
            subprocess.run(
                ["ffmpeg", "-y", "-i", input_audio_path, wav_path],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print("\n✅ Conversion completed.")
            return wav_path
        except subprocess.CalledProcessError:
            raise RuntimeError("\n❌ ffmpeg conversion failed.")

    def get_input_text(self):
        """Prompt the user to provide input text.

        Returns:
            str: The text to synthesize.

        Raises:
            FileNotFoundError: If the specified text file does not exist.
            ValueError: If no valid option is selected.
        """
        print("\n📋 Choose input method:")
        print("1. Type text manually")
        print("2. Load text from a file")
        choice = input("Enter choice (1/2): ")

        if choice == "1":
            return input("\n📝 Enter the text you want to synthesize:\n> ").strip()
        elif choice == "2":
            path = input("\n📄 Enter path to the text file: ").strip()
            if not os.path.exists(path):
                raise FileNotFoundError("\n❌ Text file not found.")
            with open(path, "r", encoding="utf-8") as f:
                return f.read().strip()
        else:
            raise ValueError("\n❌ Invalid choice. Must be 1 or 2.")

    def clone_voice_interactive(self):
        """Run interactive voice cloning workflow.

        Steps:
            1. Prompt user for reference audio path.
            2. Prompt user for input text (manual or from file).
            3. Detect text language and load appropriate model.
            4. Convert reference audio to WAV (if needed).
            5. Generate cloned voice and save output audio.

        Raises:
            FileNotFoundError: If reference audio does not exist.
            ValueError: If input text or choice is invalid.
            RuntimeError: If TTS synthesis fails.
        """
        print("\n🔊 Voice Cloning with Coqui TTS")

        # Get reference audio
        ref_audio = input("\n🎤 Enter the path to reference audio : ").strip()
        if not os.path.isfile(ref_audio):
            raise FileNotFoundError("\n❌ Reference audio file not found.")

        # Get text
        text = self.get_input_text()

        # Detect language
        lang = self.detect_language(text)
        print(f"\n🧠 Detected language: {lang}")

        # Load model
        self.load_model(lang)

        # Convert reference audio to WAV if needed
        ref_wav = self.convert_to_wav(ref_audio)

        # Generate output path
        basename = os.path.splitext(os.path.basename(ref_audio))[0]
        output_path = f"GeneratedAudio/{basename}_cloned.wav"

        # Synthesize voice
        print("\n🎧 Generating voice...")
        try:
            os.makedirs("GeneratedAudio", exist_ok=True)
            with open("generation_log.txt", "w", encoding="utf-8") as log_file:
                original_stdout = sys.stdout
                sys.stdout = log_file

                self.tts.tts_to_file(
                    text=text,
                    speaker_wav=ref_wav,
                    language=lang,
                    file_path=output_path
                )

                sys.stdout = original_stdout

            print(f"\n✅ Cloning completed. Output saved at: {output_path}")
        except Exception as e:
            print(f"\n❌ Voice generation failed: {e}")


# ==== Entry Point ====

if __name__ == "__main__":
    vc = VoiceCloner()
    try:
        vc.clone_voice_interactive()
    except Exception as e:
        print(f"\n🚨 Error: {e}")

