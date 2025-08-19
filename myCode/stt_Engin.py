#!/usr/bin/env python3
# Filename: stt_engine.py

"""
Speech-to-Text Transcription Engine using Whisper

This module provides a SpeechToTextEngine class that converts spoken audio into written text
using OpenAI's Whisper model. It supports both programmatic and interactive usage with
flexible output options.
"""

import os
import whisper


class SpeechToTextEngine:
    """A class to handle Speech-to-Text transcription using Whisper.
    
    Attributes:
        model_size (str): Size of Whisper model (base, small, medium, large)
        model: Loaded Whisper model instance
    """

    def __init__(self, model_size="base"):
        """Initialize the STT engine and load the Whisper model.
        
        Args:
            model_size (str): Size of Whisper model to load. 
                             Options: 'tiny', 'base', 'small', 'medium', 'large'
                             Default: 'base'
        """
        self.model_size = model_size
        print(f"🧠 Loading Whisper model '{model_size}'...")
        self.model = whisper.load_model(model_size)

    def transcribe_audio(self, audio_path):
        """Transcribe the given audio file into text.
        
        Args:
            audio_path (str): Path to audio file to transcribe
            
        Returns:
            str: Transcribed text from the audio
            
        Raises:
            FileNotFoundError: If audio file doesn't exist
            Exception: For transcription failures
        """
        if not os.path.isfile(audio_path):
            raise FileNotFoundError("❌ Audio file was not found. Please check the path.")

        print("🎙️ Transcribing...")
        result = self.model.transcribe(audio_path)
        print("✅ Transcription Complete!")
        return result["text"]

    def run_interactive(self):
        """Run interactive STT transcription workflow.
        
        Steps:
        1. Prompt user for audio file path
        2. Transcribe audio to text
        3. Offer choice to print or save transcription
        4. Handle output based on user selection
        
        Outputs:
            Either prints to console or saves to text file in Transcriptions/ directory
        """
        audio_path = input("\n📥 Enter reference audio path to be transcribed: ").strip()

        # Transcribe
        text = self.transcribe_audio(audio_path)

        # Choose output method
        print("\n📋 Choose output method:")
        print("1. Print transcription to terminal")
        print("2. Save transcription to a text file")
        choice = input("Enter your choice (1/2): ").strip()

        if choice == "1":
            print("\n📝 Transcribed Text:\n")
            print(text)
        elif choice == "2":
            # Get base name of audio file without extension
            base_name = os.path.splitext(os.path.basename(audio_path))[0]
            first_word = base_name.split("_")[0] if "_" in base_name else base_name.split()[0]
            output_path = f"Transcriptions/{first_word}_transcription.txt"

            os.makedirs("Transcriptions", exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(text)

            print(f"\n✅ Transcription saved at: {output_path}")
        else:
            print("⚠️ Invalid choice. Printing result by default:\n")
            print(text)


# === Entry Point ===
if __name__ == "__main__":
    stt = SpeechToTextEngine(model_size="base")
    try:
        stt.run_interactive()
    except Exception as e:
        print("\n🚨 Error:", e)
    
    
    
        stt.run_interactive()
    except Exception as e:
        print("\n🚨 Error:", e)
