#!/usr/bin/env python3
# Filename: tts_engine.py

"""
Text-to-Speech (TTS) Engine using Coqui TTS.

This module provides a TextToSpeechEngine class that converts input text into speech
(audio files). It supports multiple languages (English and Arabic by default),
detects the input text language automatically, and generates audio output using
the appropriate TTS model.
"""

import os
import sys
from langdetect import detect
from TTS.api import TTS


class TextToSpeechEngine:
    """A class to handle Text-to-Speech (TTS) generation using Coqui TTS.

    Attributes:
        model_en (str): Model name/path for English TTS.
        model_ar (str): Model name/path for Arabic TTS.
        tts (TTS): Loaded TTS model instance.
        language (str): Detected language of the input text.
    """

    def __init__(self,
                 model_en="tts_models/multilingual/multi-dataset/your_tts",
                 model_ar="tts_models/multilingual/multi-dataset/xtts_v2"):
        """Initialize the TTS engine with default English and Arabic models.

        Args:
            model_en (str, optional): Path or name of English TTS model.
                                      Defaults to "tts_models/multilingual/multi-dataset/your_tts".
            model_ar (str, optional): Path or name of Arabic TTS model.
                                      Defaults to "tts_models/multilingual/multi-dataset/xtts_v2".
        """
        self.model_en = model_en
        self.model_ar = model_ar
        self.tts = None
        self.language = None

    def detect_language(self, text):
        """Detect the language of the given text.

        Args:
            text (str): Input text to analyze.

        Returns:
            str: Detected language code (e.g., 'en' for English, 'ar' for Arabic).
        """
        self.language = detect(text)
        print(f"🌐 Detected language: {self.language}")
        return self.language

    def load_model(self):
        """Load the appropriate TTS model based on the detected language.

        Raises:
            ValueError: If the detected language is not supported.
        """
        if self.language == "en":
            print("🧠 English detected → Using YourTTS model.")
            self.tts = TTS(model_name=self.model_en)
        elif self.language == "ar":
            print("🧠 Arabic detected → Using XTTS v2 model.")
            self.tts = TTS(model_name=self.model_ar, progress_bar=False)
        else:
            raise ValueError(f"⚠️ Unsupported language detected: {self.language}")

    def generate(self, text, output_path):
        """Generate speech audio from input text and save as a WAV file.

        Args:
            text (str): Input text to convert into speech.
            output_path (str): Path where the output WAV file will be saved.

        Returns:
            str: Path to the generated audio file.

        Raises:
            RuntimeError: If TTS generation fails.
        """
        self.detect_language(text)
        self.load_model()

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        print("🔈 Generating speech audio (no voice cloning)...")
        try:
            self.tts.tts_to_file(
                text=text,
                speaker=self.tts.speakers[0],
                language=self.language,
                file_path=output_path
            )
            print("✅ TTS completed successfully.")
            print(f"📁 Output saved at: {output_path}")
            return output_path
        except Exception as e:
            raise RuntimeError(f"❌ TTS generation failed: {e}")

    def run_interactive(self):
        """Run interactive TTS workflow.

        Steps:
            1. Ask user to choose input method (manual text or file).
            2. Read and validate input text.
            3. Generate speech and save as a WAV file.

        Raises:
            ValueError: If input text is empty or invalid choice is provided.
            FileNotFoundError: If the provided text file does not exist.
        """
        print("\n📘 Choose input method:")
        print("1. Type text manually")
        print("2. Load text from a file")
        choice = input("Enter your choice (1/2): ").strip()

        if choice == "1":
            text = input("\n📝 Enter the text you want to convert to speech:\n> ").strip()
            if not text:
                raise ValueError("❌ No text provided.")
            base_name = text.split()[0] if text.split() else "output"
        elif choice == "2":
            file_path = input("📄 Enter the path to the text file: ").strip()
            if not os.path.exists(file_path):
                raise FileNotFoundError("❌ Text file not found.")
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read().strip()
            if not text:
                raise ValueError("❌ The text file is empty.")
            base_name = os.path.splitext(os.path.basename(file_path))[0]
        else:
            raise ValueError("❌ Invalid choice. Must be 1 or 2.")
            
            
        output_dir = "TTS_Output"
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"{base_name}_tts.wav")       
        self.generate(text, output_path)


# ==== Entry Point ====

if __name__ == "__main__":
    tts = TextToSpeechEngine()
    try:
        tts.run_interactive()
    except Exception as e:
        print(f"\n🚨 Error: {e}")

