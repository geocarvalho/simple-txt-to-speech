# Simple Text-to-Speech

A simple and powerful command-line tool for converting text files to MP3 audio files using Microsoft Edge TTS (Text-to-Speech). This tool provides high-quality neural voices with customizable speech rate and progress tracking.

## Features

- 🎙️ **High-quality neural voices** from Microsoft Edge TTS
- 📝 **Convert text files to MP3** audio format
- ⚡ **Customizable speech rate** (faster or slower)
- 📊 **Progress bar** with real-time conversion status
- 🌍 **Multi-language support** with various voice options
- 🔍 **Voice discovery** - list all available voices
- 🎯 **Simple command-line interface**

## Requirements

- Python 3.7 or higher
- `edge-tts` package

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd simple-txt-to-speech
```

2. Install the required dependency:
```bash
pip install edge-tts
```

## Usage

### Basic Usage

Convert a text file using default settings:
```bash
python bin/reader.py
```

This will:
- Read from `test/text.txt`
- Output to `result/result.mp3`
- Use the default voice: `en-US-GuyNeural`

### Specify Input and Output Files

```bash
python bin/reader.py -i input.txt -o output.mp3
```

### Use a Different Voice

```bash
python bin/reader.py -i input.txt -v en-US-AriaNeural
```

### Adjust Speech Rate

Make speech 20% faster:
```bash
python bin/reader.py -i input.txt -r 20
```

Make speech 10% slower:
```bash
python bin/reader.py -i input.txt -r -10
```

### List Available Voices

List all available voices:
```bash
python bin/reader.py --list-voices
```

Filter voices by locale:
```bash
python bin/reader.py --list-voices --locale en-US
```

### Disable Progress Bar

```bash
python bin/reader.py --no-progress
```

## Command-Line Options

| Option | Short | Description |
|--------|-------|-------------|
| `--input` | `-i` | Input text file path (default: `test/text.txt`) |
| `--output` | `-o` | Output MP3 file path (default: `result/result.mp3`) |
| `--voice` | `-v` | Voice name to use (default: `en-US-GuyNeural`) |
| `--rate` | `-r` | Speech rate as integer (positive for faster, negative for slower) |
| `--list-voices` | | List all available voices and exit |
| `--locale` | | Filter voices by locale (use with `--list-voices`) |
| `--no-progress` | | Don't show progress bar during conversion |

## Examples

### Example 1: Quick conversion with defaults
```bash
python bin/reader.py
```

### Example 2: Custom input/output with faster speech
```bash
python bin/reader.py -i mytext.txt -o audio.mp3 -r 25
```

### Example 3: Use a female voice with slower speech
```bash
python bin/reader.py -i document.txt -v en-US-AriaNeural -r -15
```

### Example 4: Find voices for a specific language
```bash
python bin/reader.py --list-voices --locale pt-BR
```

## Output

The script provides detailed information during conversion:

```
Input file: test/text.txt
Output file: result/result.mp3
Voice: en-US-GuyNeural
Speech rate: +20%
Text length: 1,234 characters, 234 words
Starting conversion...
[████████████████████░░░░░░░░░░░░░░░░░░] 60% (1.2 MB)
✓ Success! Audio saved to: result/result.mp3
  File size: 2.45 MB
```

## Voice Selection

Microsoft Edge TTS provides a wide variety of neural voices in multiple languages. To find the perfect voice for your needs:

1. List all voices: `python bin/reader.py --list-voices`
2. Filter by locale: `python bin/reader.py --list-voices --locale en-US`
3. Use the `ShortName` from the output with the `-v` option

Popular voice examples:
- `en-US-GuyNeural` - American English, Male
- `en-US-AriaNeural` - American English, Female
- `en-GB-SoniaNeural` - British English, Female
- `pt-BR-FranciscaNeural` - Brazilian Portuguese, Female
- `es-ES-ElviraNeural` - Spanish, Female

## Project Structure

```
simple-txt-to-speech/
├── bin/
│   └── reader.py      # Text-to-Speech converter script
├── test/
│   └── text.txt       # Default input file
├── result/            # Output directory (ignored by git)
│   └── *.mp3          # Generated audio files
├── .gitignore         # Git ignore rules
├── LICENSE            # License file
└── README.md          # This file
```

## License

See the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.

## Notes

- The script requires an internet connection to use Microsoft Edge TTS
- Input files must be UTF-8 encoded text files
- Output files are saved in MP3 format
- Speech rate values are percentages (e.g., `20` = 20% faster, `-10` = 10% slower)
