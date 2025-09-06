# -*- coding: utf-8 -*-
"""
Mock implementation of CrisperWhisper for testing.
"""

import time
import os

class CrisperWhisper:
    def __init__(self, model_size="base", device="cpu"):
        self.model_size = model_size
        self.device = device
        print(f"Mock CrisperWhisper initialized with {model_size} model on {device}")
    
    def transcribe(self, audio_path, language="de", **kwargs):
        """Mock transcription that returns sample German text."""
        print(f"Mock transcription of {audio_path} in {language}")
        
        # Simulate processing time
        time.sleep(1.5)
        
        # Sample German text based on file name
        if "sample1" in audio_path:
            text = "Guten Tag. Mein Name ist Anna Müller."
        elif "sample2" in audio_path:
            text = "Ich arbeite als Softwareentwicklerin."
        elif "sample3" in audio_path:
            text = "Das Wetter ist heute schön."
        else:
            text = "Dies ist ein Test der Spracherkennung. Das Wetter ist heute schön."
        
        return {
            "text": text,
            "language": language
        }

# Test the mock
if __name__ == "__main__":
    model = CrisperWhisper("tiny")
    result = model.transcribe("test.mp3", language="de")
    print("Result:", result["text"])