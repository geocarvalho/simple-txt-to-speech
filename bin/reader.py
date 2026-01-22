#!/usr/bin/env python3
"""
Text-to-Speech converter using Microsoft Edge TTS.
Converts text files to MP3 audio files with customizable voice options.
"""

import asyncio
import argparse
import sys
import time
from pathlib import Path
from typing import Optional
import edge_tts

# Default configurations
DEFAULT_INPUT_FILE = "test/text.txt"
DEFAULT_OUTPUT_FILE = "result/result.mp3"
DEFAULT_VOICE = "en-US-GuyNeural"  # High-quality American male voice


async def list_available_voices(locale: Optional[str] = None) -> None:
    """List all available voices, optionally filtered by locale."""
    print("Fetching available voices...")
    voices = await edge_tts.list_voices()
    
    if locale:
        voices = [v for v in voices if locale.lower() in v["Locale"].lower()]
    
    if not voices:
        print(f"No voices found for locale: {locale}")
        return
    
    print(f"\nFound {len(voices)} voice(s):\n")
    for voice in voices:
        print(f"  Name: {voice['ShortName']}")
        print(f"  Locale: {voice['Locale']}")
        print(f"  Gender: {voice['Gender']}")
        print(f"  Description: {voice.get('FriendlyName', 'N/A')}")
        print()


def _format_bytes(bytes_count: int) -> str:
    """Format bytes to human-readable format."""
    for unit in ['B', 'KB', 'MB']:
        if bytes_count < 1024.0:
            return f"{bytes_count:.1f} {unit}"
        bytes_count /= 1024.0
    return f"{bytes_count:.1f} GB"


def _update_progress_bar(
    chunk_count: int, 
    bytes_received: int, 
    estimated_total: int,
    bar_width: int = 40
) -> None:
    """Update and display a progress bar with estimated progress."""
    if estimated_total == 0:
        percentage = 0
    else:
        percentage = min(100, int((bytes_received / estimated_total) * 100))
    
    filled = int(bar_width * percentage / 100)
    bar = "█" * filled + "░" * (bar_width - filled)
    
    bytes_str = _format_bytes(bytes_received)
    print(f"\r[{bar}] {percentage}% ({bytes_str})", end="", flush=True)


async def convert_text_to_mp3(
    input_file: str,
    output_file: str,
    voice: str,
    show_progress: bool = True,
    rate: Optional[int] = None
) -> bool:
    """
    Convert text file to MP3 audio file.
    
    Args:
        input_file: Path to input text file
        output_file: Path to output MP3 file
        voice: Voice name to use (e.g., "en-US-GuyNeural")
        show_progress: Whether to show progress during conversion
        rate: Speech rate as integer (e.g., 20 for 20%% faster, -10 for 10%% slower). Default is normal speed.
        
    Returns:
        True if successful, False otherwise
    """
    input_path = Path(input_file)
    output_path = Path(output_file)
    
    # Validate input file
    if not input_path.exists():
        print(f"Error: Input file '{input_file}' not found.", file=sys.stderr)
        return False
    
    if not input_path.is_file():
        print(f"Error: '{input_file}' is not a file.", file=sys.stderr)
        return False
    
    # Read text file
    try:
        with open(input_path, "r", encoding="utf-8") as f:
            text = f.read()
    except UnicodeDecodeError:
        print(f"Error: Could not decode '{input_file}'. Please ensure it's a UTF-8 text file.", file=sys.stderr)
        return False
    except IOError as e:
        print(f"Error reading file '{input_file}': {e}", file=sys.stderr)
        return False
    
    # Validate text content
    text = text.strip()
    if not text:
        print("Error: Input file is empty.", file=sys.stderr)
        return False
    
    # Create output directory if it doesn't exist
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Display conversion info
    char_count = len(text)
    word_count = len(text.split())
    print(f"Input file: {input_path}")
    print(f"Output file: {output_path}")
    print(f"Voice: {voice}")
    if rate is not None:
        rate_str = f"{rate:+d}%"
        print(f"Speech rate: {rate_str}")
    print(f"Text length: {char_count:,} characters, {word_count:,} words")
    print("Starting conversion...")
    
    # Generate audio
    try:
        if rate is not None:
            # Format rate as string with sign and percentage (e.g., "+20%", "-10%")
            rate_str = f"{rate:+d}%"
            communicate = edge_tts.Communicate(text, voice, rate=rate_str)
        else:
            communicate = edge_tts.Communicate(text, voice)
        
        if show_progress:
            # Use stream() to show progress and save file manually
            total_bytes = 0
            chunk_count = 0
            start_time = time.time()
            last_update_time = start_time
            last_update_bytes = 0
            estimated_total = 0
            
            with open(output_path, "wb") as f:
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        data = chunk["data"]
                        f.write(data)
                        total_bytes += len(data)
                        chunk_count += 1
                        current_time = time.time()
                        
                        # Update progress bar every 0.1 seconds or every 20KB
                        if (current_time - last_update_time >= 0.1 or 
                            total_bytes - last_update_bytes >= 20000 or 
                            chunk_count == 1):
                            
                            # Estimate total based on data rate
                            elapsed = current_time - start_time
                            if elapsed > 0 and total_bytes > 0:
                                # Calculate bytes per second
                                bytes_per_second = total_bytes / elapsed
                                
                                # Estimate total based on text length and current rate
                                # Rough estimate: 1 character ≈ 10-20 bytes of audio
                                # But adjust based on actual rate we're seeing
                                if estimated_total == 0:
                                    # Initial estimate based on text length
                                    estimated_total = char_count * 15
                                else:
                                    # Refine estimate based on actual data rate
                                    # If we're receiving data, project forward
                                    # Use a weighted average of initial estimate and rate-based projection
                                    rate_based_estimate = total_bytes * 1.5  # Conservative multiplier
                                    estimated_total = max(estimated_total, rate_based_estimate)
                            
                            _update_progress_bar(chunk_count, total_bytes, estimated_total)
                            last_update_time = current_time
                            last_update_bytes = total_bytes
            
            # Complete the progress bar
            _update_progress_bar(chunk_count, total_bytes, total_bytes)
            print()  # New line after progress bar
        else:
            # Use save() for simpler path when progress not needed
            await communicate.save(str(output_path))
        
        # Verify output file was created
        if output_path.exists():
            file_size = output_path.stat().st_size / (1024 * 1024)  # Size in MB
            print(f"✓ Success! Audio saved to: {output_path}")
            print(f"  File size: {file_size:.2f} MB")
            return True
        else:
            print("Error: Output file was not created.", file=sys.stderr)
            return False
            
    except Exception as e:
        print(f"Error during conversion: {e}", file=sys.stderr)
        return False


async def validate_voice(voice: str) -> bool:
    """Validate that the specified voice exists."""
    try:
        voices = await edge_tts.list_voices()
        voice_names = [v["ShortName"] for v in voices]
        return voice in voice_names
    except Exception:
        # If we can't check, assume it's valid and let edge_tts handle errors
        return True


def main() -> None:
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Convert text files to MP3 audio using Microsoft Edge TTS",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                                    # Use default settings
  %(prog)s -i input.txt -o output.mp3        # Specify input/output
  %(prog)s -i input.txt -v en-US-AriaNeural  # Use a different voice
  %(prog)s -i input.txt -r 20                 # 20%% faster speech
  %(prog)s -i input.txt -r -10                # 10%% slower speech
  %(prog)s --list-voices                      # List all available voices
  %(prog)s --list-voices --locale en-US      # List voices for a locale
        """
    )
    
    parser.add_argument(
        "-i", "--input",
        default=DEFAULT_INPUT_FILE,
        help=f"Input text file (default: {DEFAULT_INPUT_FILE})"
    )
    
    parser.add_argument(
        "-o", "--output",
        default=DEFAULT_OUTPUT_FILE,
        help=f"Output MP3 file (default: {DEFAULT_OUTPUT_FILE})"
    )
    
    parser.add_argument(
        "-v", "--voice",
        default=DEFAULT_VOICE,
        help=f"Voice to use (default: {DEFAULT_VOICE})"
    )
    
    parser.add_argument(
        "--list-voices",
        action="store_true",
        help="List all available voices and exit"
    )
    
    parser.add_argument(
        "--locale",
        help="Filter voices by locale (use with --list-voices)"
    )
    
    parser.add_argument(
        "--no-progress",
        action="store_true",
        help="Don't show progress dots during conversion"
    )
    
    parser.add_argument(
        "-r", "--rate",
        type=int,
        help="Speech rate as integer (e.g., 20 for 20%% faster, -10 for 10%% slower). Default is normal speed."
    )
    
    args = parser.parse_args()
    
    # Handle list voices request
    if args.list_voices:
        asyncio.run(list_available_voices(args.locale))
        return
    
    # Validate voice if specified
    if not asyncio.run(validate_voice(args.voice)):
        print(f"Warning: Voice '{args.voice}' may not be available.", file=sys.stderr)
        print("Use --list-voices to see available voices.", file=sys.stderr)
        response = input("Continue anyway? (y/N): ")
        if response.lower() != 'y':
            sys.exit(1)
    
    # Perform conversion
    success = asyncio.run(
        convert_text_to_mp3(
            args.input,
            args.output,
            args.voice,
            show_progress=not args.no_progress,
            rate=args.rate
        )
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
