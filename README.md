# ⌨️ Typing Speed Test

A feature-rich typing speed test application built with Python and Tkinter. Test your typing skills, track your progress, and improve your accuracy with detailed analytics and customizable settings.

## ✨ Features

### 🎯 Core Functionality
- **Real-time Accuracy Tracking** - Character-by-character comparison with instant visual feedback
- **Color-Coded Feedback** - Green for correct characters, red for errors
- **Live Statistics** - WPM, accuracy, and word count update in real-time
- **Progress Bar** - Visual indicator of completion with color changes based on accuracy
- **Countdown Animation** - 3-2-1 countdown before each test starts

### 📊 Advanced Analytics
- **Detailed Stats Window** - Comprehensive breakdown after each test
- **Error Analysis** - See exactly which characters you mistype most often
- **Typing Consistency** - Track your speed variations throughout the test
- **WPM Over Time** - Visual chart showing your typing speed progression
- **Personal Bests** - Automatically tracks your highest WPM and best accuracy

### 📈 History & Progress Tracking
- **Persistent History** - All test results saved to JSON file
- **Statistics Dashboard** - View all past tests, averages, and personal records
- **Performance Trends** - Track your improvement over time
- **Clear History Option** - Start fresh when needed

### ⚙️ Customization Options
- **4 Difficulty Levels**:
  - Easy - Simple everyday words
  - Medium - Standard text (default)
  - Hard - Complex vocabulary and technical terms
  - Coding - Programming syntax and code snippets
- **Custom Test Durations** - 30s, 60s, 90s, or 120s tests
- **Custom Text Input** - Practice with your own text
- **Settings Persistence** - Your preferences are saved between sessions

### 🎨 Modern UI Design
- Professional color scheme and card-based layout
- Smooth animations and transitions
- Responsive stat cards with icons
- Clean, intuitive interface
- "Done Early" button when you complete the text before time runs out

## 🚀 Getting Started

### Prerequisites
- Python 3.7 or higher
- Tkinter (usually comes pre-installed with Python)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/typing-speed-test.git
cd typing-speed-test
```

2. Run the application:
```bash
python typing_speed_test.py
```

That's it! No additional dependencies required.

## 📖 How to Use

1. **Start a Test**
   - Click "▶️ Start Test" button
   - Watch the 3-2-1 countdown
   - Type the displayed text as accurately and quickly as possible

2. **During the Test**
   - Correct characters appear in green
   - Errors appear in red
   - Progress bar shows completion percentage
   - Stats update in real-time

3. **Finish Early**
   - If you complete the text before time runs out, click "✓ Done Early"

4. **View Results**
   - Detailed statistics window opens automatically
   - Explore three tabs: Summary, Error Analysis, and Consistency
   - Check if you beat your personal best!

5. **Customize Settings**
   - Click "⚙️ Settings" to adjust difficulty and duration
   - Add custom text for specific practice
   - Settings are saved automatically

6. **Track Progress**
   - Click "📊 History" to view all past tests
   - See your personal bests and averages
   - Track improvement over time

## 📁 Project Structure

```
typing-speed-test/
├── typing_speed_test.py          # Main application file
├── typing_test_history.json      # Test history (auto-generated)
├── typing_test_settings.json     # User settings (auto-generated)
└── README.md                      # This file
```

## 🎯 Development Journey

This project evolved through 6 major enhancement phases:

1. **Basic Functionality** - Timer, WPM calculation, sample texts
2. **Accuracy Tracking** - Character-by-character comparison with color coding
3. **Visual Progress** - Progress bars, speed indicators, enhanced UI
4. **Statistics & History** - Data persistence, personal bests, test history
5. **Error Analysis** - Detailed metrics, consistency tracking, error patterns
6. **Difficulty Levels** - Multiple difficulty modes, custom options, settings persistence
7. **UI Polish** - Modern design, animations, professional styling

## 🛠️ Technical Highlights

- **GUI Framework**: Tkinter with ttk styling
- **Data Persistence**: JSON for settings and history
- **Real-time Processing**: Character-by-character analysis
- **Object-Oriented Design**: Clean class structure
- **Event-Driven Architecture**: Responsive user interactions
- **Statistics Algorithms**: WPM calculation, consistency scoring, error pattern analysis

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests
- Improve documentation

## 📝 License

This project is licensed under the MIT License - see below for details:

```
MIT License

Copyright (c) 2026 [Your Name]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 🙏 Acknowledgments

- Built with Python and Tkinter
- Inspired by popular typing test websites
- Created as a portfolio project to demonstrate GUI development skills

## 📧 Contact

Questions or feedback? Feel free to reach out!

---

⭐ If you find this project helpful, please consider giving it a star!