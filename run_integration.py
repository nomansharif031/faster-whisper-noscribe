# -*- coding: utf-8 -*-
"""
Enhanced integration script with batch processing and progress tracking.
"""

import os
import json
import yaml
import time
from datetime import datetime
from src.faster_whisper import FasterWhisper
from src.noscribe_integration import NoScribeIntegration, export_transcription, export_transcription_text
from src.wer_calculation import evaluate_transcriptions, generate_report
from src.batch_processor import BatchProcessor
from src.progress_tracker import ProgressTracker

def main():
    """Main function for enhanced testing."""
    print("=" * 60)
    print("Faster Whisper Integration for noScribe - Day 4 Test")
    print("=" * 60)
    
    # Load configuration
    try:
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
    except:
        print("Config file not found, using defaults")
        config = {
            "model": {"size": "base", "language": "de"},
            "paths": {"data_dir": "data/sample_data", "results_dir": "results"},
            "processing": {"max_workers": 4}
        }
    
    # Create results directory
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_dir = f"results/day4_test_{timestamp}"
    os.makedirs(output_dir, exist_ok=True)
    
    # Initialize progress tracker
    progress_tracker = ProgressTracker(output_dir=os.path.join(output_dir, "progress"))
    
    # Find audio files
    sample_dir = config['paths']['data_dir']
    audio_files = [f for f in os.listdir(sample_dir) if f.endswith(('.mp3', '.wav', '.txt'))]
    
    if not audio_files:
        print("No audio files found. Using mock mode.")
        audio_files = ["sample1_de.mp3"]  # Mock file
    
    # Option 1: Process files individually with progress tracking
    print("\n1. Processing files with progress tracking...")
    results = {}
    
    for use_crisper in [True, False]:
        model_type = "CrisperWhisper" if use_crisper else "Standard Whisper"
        print(f"\nTesting with {model_type}...")
        
        model = NoScribeIntegration(
            model_size=config['model']['size'],
            use_crisper=use_crisper
        )
        
        for audio_file in audio_files:
            audio_path = os.path.join(sample_dir, audio_file)
            print(f"  Transcribing {audio_file}...")
            
            start_time = time.time()
            result = model.transcribe_audio_file(
                audio_path, 
                language=config['model']['language']
            )
            processing_time = time.time() - start_time
            
            # Record progress
            progress_tracker.record_progress(
                audio_path=audio_path,
                processing_time=processing_time,
                success=True,
                model_type=model_type,
                model_size=config['model']['size']
            )
            
            # Save results
            base_name = os.path.splitext(audio_file)[0]
            result_key = f"{base_name}_{'crisper' if use_crisper else 'standard'}"
            results[result_key] = result
            
            # Export results
            transcription_dir = os.path.join(output_dir, 'transcriptions')
            text_dir = os.path.join(output_dir, 'text_files')
            os.makedirs(transcription_dir, exist_ok=True)
            os.makedirs(text_dir, exist_ok=True)
            
            export_transcription(
                result, 
                os.path.join(transcription_dir, f"{result_key}_transcription.json")
            )
            
            export_transcription_text(
                result,
                os.path.join(text_dir, f"{result_key}.txt")
            )
    
    # Save all results
    with open(os.path.join(output_dir, 'all_transcriptions.json'), 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # Option 2: Process files in batch
    print("\n2. Processing files in batch...")
    batch_processor = BatchProcessor(
        model_size=config['model']['size'],
        max_workers=config['processing'].get('max_workers', 4)
    )
    
    batch_results = batch_processor.process_directory(
        input_dir=sample_dir,
        output_dir=os.path.join(output_dir, "batch_results"),
        language=config['model']['language']
    )
    
    # Calculate WER if transcripts are available
    print("\n3. Calculating WER...")
    ground_truth_dir = sample_dir
    hypothesis_dir = os.path.join(output_dir, 'text_files')
    
    evaluation_results = evaluate_transcriptions(ground_truth_dir, hypothesis_dir)
    
    if evaluation_results:
        # Generate and save evaluation report
        report_path = os.path.join(output_dir, 'evaluation_report.json')
        report = generate_report(evaluation_results, report_path)
        
        # Print summary
        avg_wer = report['summary']['average_wer']
        avg_cer = report['summary']['average_cer']
        print(f"Average WER: {avg_wer:.3f}")
        print(f"Average CER: {avg_cer:.3f}")
        print(f"Files evaluated: {report['summary']['total_files']}")
    else:
        print("No transcript files found for WER calculation.")
    
    # Generate progress report
    print("\n4. Generating progress report...")
    progress_summary = progress_tracker.generate_report()
    
    # Benchmark different model sizes
    if audio_files and not audio_files[0].endswith('.txt'):
        print("\n5. Running benchmark...")
        audio_path = os.path.join(sample_dir, audio_files[0])
        
        benchmark_model = FasterWhisper(model_size="tiny")
        benchmark_results = benchmark_model.benchmark_models(audio_path, ["tiny", "base", "small"])
        
        with open(os.path.join(output_dir, 'benchmark_results.json'), 'w', encoding='utf-8') as f:
            json.dump(benchmark_results, f, ensure_ascii=False, indent=2)
        
        print("\nBenchmark Results:")
        for model_size, result in benchmark_results.items():
            rt_factor = result['realtime_factor']
            print(f"{model_size}: {result['inference_time']:.2f}s (RTF: {rt_factor:.2f})")
    
    print(f"\nAll results saved to: {output_dir}/")

if __name__ == "__main__":
    main()