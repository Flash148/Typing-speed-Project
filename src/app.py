import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import random
import json
import os
from datetime import datetime
import time


TEST_DURATION_SECONDS = 60
HISTORY_FILE = "typing_test_history.json"
SETTINGS_FILE = "typing_test_settings.json"

# Text samples organized by difficulty
SAMPLE_TEXTS = {
    'easy': [
        "The quick brown fox jumps over the lazy dog. This classic sentence contains every letter of the English alphabet at least once, making it perfect for testing typing skills across all keys.",
        "Typing speed tests are a great way to improve your keyboard skills. Regular practice can help you type faster and more accurately, which is valuable for both professional and personal tasks.",
        "The sun rises in the east and sets in the west. Every day brings new opportunities to learn and grow. Simple sentences help build confidence and speed.",
        "Cats and dogs are popular pets around the world. They bring joy and companionship to millions of families. Taking care of pets teaches responsibility.",
        "Coffee and tea are enjoyed by people everywhere. A warm drink can make any day feel more comfortable and relaxing."
    ],
    'medium': [
        "Python and Tkinter make it easy to build small desktop apps quickly. With just a few lines of code, you can create graphical user interfaces that run on multiple platforms without any additional dependencies.",
        "In the digital age, the ability to type efficiently has become an essential skill. Whether you're writing emails, coding programs, or composing documents, faster typing means greater productivity.",
        "Practice makes perfect when it comes to typing. The more you practice, the more your fingers memorize the keyboard layout, allowing you to type without looking at the keys. This muscle memory develops over time with consistent effort.",
        "Good posture is important for typing. Sit up straight with your feet flat on the floor, and position your keyboard so your elbows are at a ninety-degree angle. This ergonomic setup helps prevent strain and fatigue during long typing sessions.",
        "Touchtyping requires dedication and patience. Start by learning the home row keys, then gradually expand to other rows. Focus on accuracy first, then work on building speed naturally."
    ],
    'hard': [
        "The implementation of asynchronous programming paradigms necessitates comprehensive understanding of event-driven architectures, callback mechanisms, and promise-based patterns that facilitate non-blocking I/O operations in modern JavaScript applications.",
        "Quantum entanglement, a phenomenon Einstein famously called 'spooky action at a distance,' represents one of the most counterintuitive aspects of quantum mechanics, where particles remain instantaneously correlated regardless of the spatial separation between them.",
        "The juxtaposition of postmodernist literary techniques with traditional narrative structures creates a fascinating dialectic that challenges readers' preconceptions about authorial intent, textual interpretation, and the very nature of storytelling itself.",
        "Cryptocurrency blockchain technology utilizes cryptographic hash functions and distributed consensus algorithms to maintain immutable ledgers of transactions, fundamentally disrupting conventional centralized financial intermediation paradigms.",
        "Neuroplasticity research demonstrates that synaptic connections continuously reorganize throughout life in response to environmental stimuli, experiential learning, and cognitive rehabilitation interventions, challenging previous assumptions about fixed neural architecture."
    ],
    'coding': [
        "function calculateTotal(items) { return items.reduce((sum, item) => sum + item.price * item.quantity, 0); }",
        "const apiEndpoint = 'https://api.example.com/v1/users'; async function fetchData() { const response = await fetch(apiEndpoint); return await response.json(); }",
        "for (let i = 0; i < array.length; i++) { if (array[i] !== null && array[i] !== undefined) { result.push(array[i].toString()); } }",
        "class UserManager { constructor(database) { this.db = database; } async createUser(email, password) { return await this.db.insert({ email, password }); } }",
        "import React, { useState, useEffect } from 'react'; export default function Counter() { const [count, setCount] = useState(0); return <button onClick={() => setCount(count + 1)}>{count}</button>; }"
    ]
}


class TypingSpeedTestApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Typing Speed Test")
        self.root.geometry("900x750")  # Increased from 850x520

        # Load settings
        self.settings = self._load_settings()
        self.test_duration = self.settings.get('duration', 60)
        self.difficulty = self.settings.get('difficulty', 'medium')
        self.custom_text = self.settings.get('custom_text', '')

        self.running = False
        self.remaining = self.test_duration
        self.timer_job = None
        self.current_sample = ""
        self.correct_chars = 0
        self.total_chars = 0
        
        # Keystroke tracking for detailed analysis
        self.keystroke_data = []  # List of (timestamp, char_index, correct/error)
        self.error_map = {}  # Track expected -> typed errors
        self.wpm_over_time = []  # Track WPM at different intervals
        
        # Load history from file
        self.history = self._load_history()

        #UI
        self._build_ui()
        self._set_initial_state()


    def _build_ui(self):
        # Configure comprehensive styling
        style = ttk.Style()
        style.theme_use('clam')  # Modern theme base
        
        # Color scheme
        self.colors = {
            'bg': '#f5f7fa',
            'card_bg': '#ffffff',
            'primary': '#4a90e2',
            'success': '#5cb85c',
            'warning': '#f0ad4e',
            'danger': '#d9534f',
            'text': '#2c3e50',
            'text_light': '#7f8c8d',
            'border': '#dfe6e9',
            'accent': '#9b59b6'
        }
        
        # Configure root window
        self.root.configure(bg=self.colors['bg'])
        
        # Configure styles for progress bar colors
        style.configure("red.Horizontal.TProgressbar", 
                       foreground=self.colors['danger'], 
                       background=self.colors['danger'],
                       troughcolor=self.colors['border'],
                       borderwidth=0,
                       thickness=20)
        style.configure("yellow.Horizontal.TProgressbar", 
                       foreground=self.colors['warning'], 
                       background=self.colors['warning'],
                       troughcolor=self.colors['border'],
                       borderwidth=0,
                       thickness=20)
        style.configure("green.Horizontal.TProgressbar", 
                       foreground=self.colors['success'], 
                       background=self.colors['success'],
                       troughcolor=self.colors['border'],
                       borderwidth=0,
                       thickness=20)
        
        # Configure button styles
        style.configure("Primary.TButton",
                       padding=(20, 10),
                       font=("Helvetica", 10, "bold"))
        style.configure("Secondary.TButton",
                       padding=(15, 8),
                       font=("Helvetica", 9))
        
        # Configure frame style
        style.configure("Card.TFrame", 
                       background=self.colors['card_bg'],
                       relief="flat")
        
        main = ttk.Frame(self.root, padding="20", style="Card.TFrame")
        main.pack(fill="both", expand=True, padx=10, pady=10)

        # Title with icon and styled background
        title_frame = tk.Frame(main, bg=self.colors['primary'], pady=15)
        title_frame.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(title_frame, text="⌨️ Typing Speed Test", 
                        font=("Helvetica", 20, "bold"),
                        bg=self.colors['primary'],
                        fg="white")
        title.pack()
        
        subtitle = tk.Label(title_frame, text="Test your typing skills and track improvement", 
                           font=("Helvetica", 9),
                           bg=self.colors['primary'],
                           fg="white")
        subtitle.pack()

        #sample text
        sample_label_frame = tk.Frame(main, bg=self.colors['card_bg'])
        sample_label_frame.pack(fill="x", pady=(0, 5))
        
        tk.Label(sample_label_frame, text="📝 Type the following text:", 
                font=("Helvetica", 10, "bold"),
                bg=self.colors['card_bg'],
                fg=self.colors['text']).pack(anchor="w")
        
        # Create frame for sample box with border
        sample_frame = tk.Frame(main, bg=self.colors['border'], padx=2, pady=2)
        sample_frame.pack(fill="x", pady=(0, 12))
        
        self.sample_box = tk.Text(sample_frame, height=6, wrap="word",
                                 font=("Georgia", 11),
                                 bg="#f8f9fa",
                                 fg=self.colors['text'],
                                 relief="flat",
                                 padx=10,
                                 pady=10,
                                 highlightthickness=0)
        self.sample_box.pack(fill="x")

        #typing box
        typing_label_frame = tk.Frame(main, bg=self.colors['card_bg'])
        typing_label_frame.pack(fill="x", pady=(0, 5))
        
        tk.Label(typing_label_frame, text="✍️ Type here:", 
                font=("Helvetica", 10, "bold"),
                bg=self.colors['card_bg'],
                fg=self.colors['text']).pack(anchor="w")
        
        # Create frame for input box with border
        input_frame = tk.Frame(main, bg=self.colors['primary'], padx=2, pady=2)
        input_frame.pack(fill="x", pady=(0, 12))
        
        self.input_box = tk.Text(input_frame, height=6, wrap="word",
                                font=("Georgia", 11),
                                bg="white",
                                fg=self.colors['text'],
                                relief="flat",
                                padx=10,
                                pady=10,
                                highlightthickness=0,
                                insertwidth=3,
                                insertbackground=self.colors['primary'])
        self.input_box.pack(fill="x")

        #configure tags for coloring text
        self.input_box.tag_config("correct", foreground=self.colors['success'], font=("Georgia", 11, "bold"))
        self.input_box.tag_config("error", foreground=self.colors['danger'], font=("Georgia", 11, "bold"))

        #block copy/paste in typing box
        self.input_box.bind("<Control-v>", lambda e: "break")
        self.input_box.bind("<Control-V>", lambda e: "break")
        self.input_box.bind("<<Paste>>", lambda e: "break") 
        self.input_box.bind("<KeyRelease>", self._on_typing)

        #progress bar section
        progress_container = tk.Frame(main, bg=self.colors['card_bg'])
        progress_container.pack(fill="x", pady=(0, 15))
        
        progress_label_frame = tk.Frame(progress_container, bg=self.colors['card_bg'])
        progress_label_frame.pack(fill="x", pady=(0, 5))
        
        tk.Label(progress_label_frame, text="📊 Progress:", 
                font=("Helvetica", 9, "bold"),
                bg=self.colors['card_bg'],
                fg=self.colors['text']).pack(side="left")
        
        self.progress_percent = tk.Label(progress_label_frame, text="0%",
                                         font=("Helvetica", 9, "bold"),
                                         bg=self.colors['card_bg'],
                                         fg=self.colors['primary'])
        self.progress_percent.pack(side="right")
        
        self.progress_bar = ttk.Progressbar(
            progress_container, 
            length=400, 
            mode='determinate',
            maximum=100,
            style="green.Horizontal.TProgressbar"
        )
        self.progress_bar.pack(fill="x")


        #status + buttons row
        bottom = tk.Frame(main, bg=self.colors['card_bg'])
        bottom.pack(fill="x", pady=(10, 0))
        
        # Stats cards
        stats_frame = tk.Frame(bottom, bg=self.colors['card_bg'])
        stats_frame.pack(side="left", fill="x", expand=True)
        
        # Helper function to create stat cards
        def create_stat_card(parent, icon, label, value):
            card = tk.Frame(parent, bg=self.colors['bg'], relief="flat", padx=10, pady=8)
            card.pack(side="left", padx=(0, 10))
            
            tk.Label(card, text=icon, font=("Helvetica", 14),
                    bg=self.colors['bg']).pack(side="left", padx=(0, 5))
            
            info_frame = tk.Frame(card, bg=self.colors['bg'])
            info_frame.pack(side="left")
            
            tk.Label(info_frame, text=label, font=("Helvetica", 7),
                    bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor="w")
            value_label = tk.Label(info_frame, text=value, font=("Helvetica", 10, "bold"),
                                  bg=self.colors['bg'], fg=self.colors['text'])
            value_label.pack(anchor="w")
            
            return value_label
        
        self.time_label = create_stat_card(stats_frame, "⏱️", "TIME", f"{self.test_duration}s")
        self.wpm_label = create_stat_card(stats_frame, "⚡", "WPM", "-")
        self.accuracy_label = create_stat_card(stats_frame, "🎯", "ACCURACY", "-")
        self.words_label = create_stat_card(stats_frame, "📝", "WORDS", "0")
        
        # Speed indicator (below stats)
        indicator_frame = tk.Frame(main, bg=self.colors['card_bg'], pady=10)
        indicator_frame.pack(fill="x")
        self.speed_indicator = tk.Label(indicator_frame, text="", font=("Helvetica", 11, "bold"),
                                       bg=self.colors['card_bg'])
        self.speed_indicator.pack()
        
        # Button container
        button_container = tk.Frame(main, bg=self.colors['card_bg'], pady=10)
        button_container.pack(fill="x")

        self.start_btn = ttk.Button(button_container, text="▶️ Start Test", 
                                    command=self.start_test,
                                    style="Primary.TButton")
        self.start_btn.pack(side="left", padx=(0, 10))
        
        self.done_btn = ttk.Button(button_container, text="✓ Done Early", 
                                   command=self.finish_test,
                                   style="Primary.TButton")
        # Don't pack it yet - it will be shown when user completes the text
        
        self.reset_btn = ttk.Button(button_container, text="🔄 Reset", 
                                    command=self.reset_test,
                                    style="Secondary.TButton")
        self.reset_btn.pack(side="left", padx=(0, 10))
        
        self.history_btn = ttk.Button(button_container, text="📊 History", 
                                      command=self._show_history_window,
                                      style="Secondary.TButton")
        self.history_btn.pack(side="left", padx=(0, 10))
        
        self.settings_btn = ttk.Button(button_container, text="⚙️ Settings", 
                                       command=self._show_settings_window,
                                       style="Secondary.TButton")
        self.settings_btn.pack(side="left")

    def _set_initial_state(self):

        #make sample box read-only
        self.sample_box.delete("1.0", tk.END)
        self.sample_box.insert(tk.END, "Click 'Start Test' to begin.")
        self.sample_box.config(state="disabled")

        #disable typing until Start
        self.input_box.delete("1.0", tk.END)
        self.input_box.config(state="disabled")
        
        # Update time label with current duration setting
        self.time_label.config(text=f"Time: {self.test_duration}s")

    
    def start_test(self):
        if self.running:
            return
        
        self.running = True
        self.remaining = self.test_duration  # Use custom duration
        self.correct_chars = 0
        self.total_chars = 0
        self.keystroke_data = []
        self.error_map = {}
        self.wpm_over_time = []
        self.test_start_time = time.time()
        self.wpm_label.config(text="-")
        self.accuracy_label.config(text="-")
        self.speed_indicator.config(text="")
        self.progress_bar['value'] = 0
        self.progress_percent.config(text="0%")
        self.time_label.config(text=f"{self.remaining}s")
        

        #pick and display sample text based on difficulty
        if self.custom_text:
            self.current_sample = self.custom_text
        else:
            text_pool = SAMPLE_TEXTS.get(self.difficulty, SAMPLE_TEXTS['medium'])
            self.current_sample = random.choice(text_pool)

        self.sample_box.config(state="normal")
        self.sample_box.delete("1.0", tk.END)
        self.sample_box.insert(tk.END, self.current_sample)
        self.sample_box.config(state="disabled")

        #enable typing box
        self.input_box.config(state="normal", bg="white")
        self.input_box.delete("1.0", tk.END)
        
        # Add a nice visual countdown
        self._show_countdown(3)
    
    def _show_countdown(self, count):
        """Show a countdown before starting the test"""
        if count > 0:
            # Show countdown in the input box
            self.input_box.delete("1.0", tk.END)
            self.input_box.insert("1.0", f"\n\n\n                    {count}", "countdown")
            self.input_box.tag_config("countdown", 
                                     font=("Helvetica", 48, "bold"),
                                     foreground=self.colors['primary'],
                                     justify="center")
            self.root.after(800, lambda: self._show_countdown(count - 1))
        else:
            # Clear countdown and start test
            self.input_box.delete("1.0", tk.END)
            self.input_box.tag_delete("countdown")
            self.input_box.focus_set()
            
            #disable start button
            self.start_btn.config(state="disabled")
            
            #start timer
            self._tick()

    def _tick(self):
        self.time_label.config(text=f"Time: {self.remaining}s")

        if self.remaining <= 0:
            self.finish_test()
            return
        
        self.remaining -= 1
        self._update_live_stats()
        self.timer_job = self.root.after(1000, self._tick)

    
    def _count_words(self, text):
        #simple word count by splitting on whitespace
        return len(text.split())
    
    
    def _on_typing(self, event):
        if not self.running:
            return
        
        typed_text = self.input_box.get("1.0", "end-1c")
        word_count = self._count_words(typed_text)
        self.words_label.config(text=str(word_count))
        
        # Character-by-character comparison for coloring
        self._color_text(typed_text)

    def _color_text(self, typed_text):
        """Compare typed text with sample and color characters accordingly"""
        # Remove all existing tags first
        self.input_box.tag_remove("correct", "1.0", tk.END)
        self.input_box.tag_remove("error", "1.0", tk.END)
        
        self.correct_chars = 0
        self.total_chars = len(typed_text)
        
        # Record timestamp for keystroke analysis
        current_time = time.time() - self.test_start_time
        
        # Compare character by character
        for i, char in enumerate(typed_text):
            if i < len(self.current_sample):
                # Create position strings for Tkinter (format: "line.column")
                start_pos = f"1.{i}"
                end_pos = f"1.{i+1}"
                
                expected_char = self.current_sample[i]
                is_correct = (char == expected_char)
                
                if is_correct:
                    self.input_box.tag_add("correct", start_pos, end_pos)
                    self.correct_chars += 1
                else:
                    self.input_box.tag_add("error", start_pos, end_pos)
                    
                    # Track error pattern (what was expected vs what was typed)
                    error_key = f"{expected_char} → {char}"
                    self.error_map[error_key] = self.error_map.get(error_key, 0) + 1
                
                # Record keystroke data (only record once per character)
                if i >= len(self.keystroke_data):
                    self.keystroke_data.append({
                        'time': current_time,
                        'index': i,
                        'correct': is_correct,
                        'expected': expected_char,
                        'typed': char
                    })
            else:
                # Typed beyond the sample text - mark as error
                start_pos = f"1.{i}"
                end_pos = f"1.{i+1}"
                self.input_box.tag_add("error", start_pos, end_pos)
        
        # Update accuracy display
        if self.total_chars > 0:
            accuracy = (self.correct_chars / self.total_chars) * 100
            self.accuracy_label.config(text=f"{accuracy:.1f}%")
        else:
            self.accuracy_label.config(text="-")
        
        # Update progress bar
        if len(self.current_sample) > 0:
            progress = min((self.total_chars / len(self.current_sample)) * 100, 100)
            self.progress_bar['value'] = progress
            self.progress_percent.config(text=f"{progress:.0f}%")
            
            # Change progress bar color based on accuracy
            if self.total_chars > 0:
                accuracy = (self.correct_chars / self.total_chars) * 100
                if accuracy >= 90:
                    self.progress_bar.config(style="green.Horizontal.TProgressbar")
                elif accuracy >= 75:
                    self.progress_bar.config(style="yellow.Horizontal.TProgressbar")
                else:
                    self.progress_bar.config(style="red.Horizontal.TProgressbar")
            
            # Show "Done" button if user has typed the entire sample text
            if self.total_chars >= len(self.current_sample) and self.running:
                self.done_btn.pack(side="left", padx=(0, 10))
                self.speed_indicator.config(text="✨ Sample Complete! Click 'Done Early' to finish.", 
                                          foreground=self.colors['success'])
            else:
                self.done_btn.pack_forget()  # Hide the button if not complete

    def _update_live_stats(self):
        """Update WPM calculation during the test"""
        if not self.running:
            return
        
        typed_text = self.input_box.get("1.0", "end-1c")
        word_count = self._count_words(typed_text)
        
        # Calculate WPM based on elapsed time
        elapsed_seconds = self.test_duration - self.remaining
        if elapsed_seconds > 0:
            wpm = int((word_count / elapsed_seconds) * 60)
            self.wpm_label.config(text=str(wpm))
            
            # Track WPM over time for consistency analysis
            self.wpm_over_time.append({
                'time': elapsed_seconds,
                'wpm': wpm
            })
            
            # Update speed indicator with color coding
            if wpm < 30:
                self.speed_indicator.config(text="🐢 Slow", foreground="orange")
            elif wpm < 50:
                self.speed_indicator.config(text="🚶 Medium", foreground="blue")
            elif wpm < 70:
                self.speed_indicator.config(text="🏃 Fast", foreground="green")
            else:
                self.speed_indicator.config(text="🚀 Very Fast!", foreground="purple")

    def finish_test(self):
        self.running = False
        
        typed_text = self.input_box.get("1.0", "end-1c")
        word_count = len(typed_text.split())
        
        # Calculate accuracy
        if self.total_chars > 0:
            accuracy = (self.correct_chars / self.total_chars) * 100
            self.accuracy_label.config(text=f"{accuracy:.1f}%")
            
            # Correct WPM accounts for errors
            correct_wpm = int(word_count * (accuracy / 100))
        else:
            accuracy = 0
            correct_wpm = 0
        
        self.wpm_label.config(text=f"{word_count}")
        self.speed_indicator.config(text=f"✨ Correct WPM: {correct_wpm}", foreground=self.colors['success'])
        
        # Save result to history
        self._add_result(word_count, accuracy, word_count, self.correct_chars, self.total_chars)
        
        #lock typing again
        self.input_box.config(state="disabled")

        #re-enable start 
        self.start_btn.config(state="normal")
        
        # Hide done button
        self.done_btn.pack_forget()

        self.timer_job = None
        
        # Show detailed stats window
        self._show_detailed_stats(word_count, accuracy, word_count)
        
        # Check for personal bests and show notification
        best_wpm, best_accuracy = self._get_personal_bests()
        if len(self.history) > 1:  # Only show if not first test
            if best_wpm and word_count >= best_wpm['wpm']:
                messagebox.showinfo("🎉 New Record!", 
                                  f"New Personal Best WPM: {word_count}!\n\nPrevious best: {self.history[-2].get('wpm', 0)}")
            elif best_accuracy and accuracy >= best_accuracy['accuracy']:
                messagebox.showinfo("🎯 New Record!", 
                                  f"New Personal Best Accuracy: {accuracy:.1f}%!\n\nPrevious best: {self.history[-2].get('accuracy', 0):.1f}%")


    def reset_test(self):
        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

        self.running = False
        self.remaining = self.test_duration

        self.time_label.config(text=f"{self.test_duration}s")
        self.wpm_label.config(text="-")
        self.accuracy_label.config(text="-")
        self.speed_indicator.config(text="")
        self.progress_bar['value'] = 0
        self.progress_percent.config(text="0%")
        self.words_label.config(text="0")
        self.correct_chars = 0
        self.total_chars = 0
        

        self.sample_box.config(state="normal")
        self.sample_box.delete("1.0", tk.END)
        self.sample_box.insert("1.0", "Click 'Start Test' to begin")
        self.sample_box.config(state="disabled")

        self.input_box.config(state="normal")
        self.input_box.delete("1.0", tk.END)
        self.input_box.config(state="disabled")

        self.start_btn.config(state="normal")
        
        # Hide done button
        self.done_btn.pack_forget()


    def _load_history(self):
        """Load test history from JSON file"""
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []
    
    def _save_history(self):
        """Save test history to JSON file"""
        try:
            with open(HISTORY_FILE, 'w') as f:
                json.dump(self.history, f, indent=2)
        except IOError as e:
            messagebox.showerror("Error", f"Could not save history: {e}")
    
    def _add_result(self, wpm, accuracy, words_typed, correct_chars, total_chars):
        """Add a test result to history"""
        result = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'wpm': wpm,
            'accuracy': accuracy,
            'words_typed': words_typed,
            'correct_chars': correct_chars,
            'total_chars': total_chars
        }
        self.history.append(result)
        self._save_history()
    
    def _get_personal_bests(self):
        """Calculate personal best scores"""
        if not self.history:
            return None, None
        
        best_wpm = max(self.history, key=lambda x: x['wpm'])
        best_accuracy = max(self.history, key=lambda x: x['accuracy'])
        
        return best_wpm, best_accuracy
    
    def _show_detailed_stats(self, wpm, accuracy, word_count):
        """Show detailed statistics window after test completion"""
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Detailed Test Statistics")
        stats_window.geometry("650x600")
        
        # Create notebook (tabbed interface)
        notebook = ttk.Notebook(stats_window)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Tab 1: Summary
        summary_frame = ttk.Frame(notebook, padding="10")
        notebook.add(summary_frame, text="📊 Summary")
        
        ttk.Label(summary_frame, text="Test Summary", 
                 font=("Helvetica", 14, "bold")).pack(pady=(0, 10))
        
        summary_text = f"""
WPM: {wpm}
Accuracy: {accuracy:.1f}%
Words Typed: {word_count}
Characters Typed: {self.total_chars}
Correct Characters: {self.correct_chars}
Errors: {self.total_chars - self.correct_chars}
        """
        
        ttk.Label(summary_frame, text=summary_text, 
                 font=("Courier", 11), justify="left").pack(anchor="w", padx=20)
        
        # Tab 2: Error Analysis
        errors_frame = ttk.Frame(notebook, padding="10")
        notebook.add(errors_frame, text="❌ Error Analysis")
        
        ttk.Label(errors_frame, text="Most Common Mistakes", 
                 font=("Helvetica", 12, "bold")).pack(pady=(0, 10))
        
        if self.error_map:
            # Sort errors by frequency
            sorted_errors = sorted(self.error_map.items(), key=lambda x: x[1], reverse=True)
            
            error_text = tk.Text(errors_frame, height=15, wrap="word", font=("Courier", 10))
            error_text.pack(fill="both", expand=True)
            
            error_text.insert("1.0", f"{'Expected':<12} {'Typed':<12} {'Count':<8}\n")
            error_text.insert(tk.END, "-" * 40 + "\n")
            
            for error, count in sorted_errors[:20]:  # Show top 20 errors
                parts = error.split(" → ")
                expected = parts[0] if parts[0] != ' ' else '[space]'
                typed = parts[1] if parts[1] != ' ' else '[space]'
                error_text.insert(tk.END, f"{expected:<12} {typed:<12} {count:<8}\n")
            
            error_text.config(state="disabled")
            
            # Show recommendations
            ttk.Separator(errors_frame, orient='horizontal').pack(fill='x', pady=10)
            ttk.Label(errors_frame, text="💡 Tip: Practice these specific character combinations!", 
                     foreground="blue", font=("Helvetica", 9, "italic")).pack()
        else:
            ttk.Label(errors_frame, text="Perfect typing! No errors detected! 🎉", 
                     font=("Helvetica", 12), foreground="green").pack(pady=50)
        
        # Tab 3: Typing Consistency
        consistency_frame = ttk.Frame(notebook, padding="10")
        notebook.add(consistency_frame, text="📈 Consistency")
        
        ttk.Label(consistency_frame, text="Typing Speed Over Time", 
                 font=("Helvetica", 12, "bold")).pack(pady=(0, 10))
        
        if len(self.wpm_over_time) > 1:
            # Calculate consistency metrics
            wpm_values = [point['wpm'] for point in self.wpm_over_time]
            avg_wpm = sum(wpm_values) / len(wpm_values)
            max_wpm = max(wpm_values)
            min_wpm = min(wpm_values)
            
            # Calculate standard deviation for consistency score
            variance = sum((x - avg_wpm) ** 2 for x in wpm_values) / len(wpm_values)
            std_dev = variance ** 0.5
            consistency_score = max(0, 100 - (std_dev * 2))
            
            stats_text = f"""
Average WPM: {avg_wpm:.1f}
Peak WPM: {max_wpm}
Lowest WPM: {min_wpm}
Consistency Score: {consistency_score:.1f}/100

{"⭐" * int(consistency_score / 20)} {"🌟" if consistency_score >= 80 else ""}
            """
            
            ttk.Label(consistency_frame, text=stats_text, 
                     font=("Courier", 11), justify="left").pack(anchor="w", padx=20)
            
            # Simple ASCII chart
            ttk.Label(consistency_frame, text="WPM Progress:", 
                     font=("Helvetica", 10, "bold")).pack(anchor="w", padx=20, pady=(10, 5))
            
            chart_text = tk.Text(consistency_frame, height=10, wrap="none", 
                               font=("Courier", 8))
            chart_text.pack(fill="both", expand=True, padx=20)
            
            # Create simple text-based chart
            max_chart_wpm = max(wpm_values) if wpm_values else 100
            for point in self.wpm_over_time[::5]:  # Sample every 5th point
                bar_length = int((point['wpm'] / max_chart_wpm) * 40)
                chart_text.insert(tk.END, f"{point['time']:>3}s | {'█' * bar_length} {point['wpm']}\n")
            
            chart_text.config(state="disabled")
            
            if consistency_score >= 80:
                ttk.Label(consistency_frame, text="🎯 Excellent consistency! Very steady typing.", 
                         foreground="green", font=("Helvetica", 9, "italic")).pack(pady=5)
            elif consistency_score >= 60:
                ttk.Label(consistency_frame, text="👍 Good consistency. Try to maintain steady speed.", 
                         foreground="blue", font=("Helvetica", 9, "italic")).pack(pady=5)
            else:
                ttk.Label(consistency_frame, text="💪 Work on maintaining steady speed throughout.", 
                         foreground="orange", font=("Helvetica", 9, "italic")).pack(pady=5)
        else:
            ttk.Label(consistency_frame, text="Not enough data for consistency analysis.", 
                     font=("Helvetica", 11)).pack(pady=50)
        
        # Close button
        ttk.Button(stats_window, text="Close", 
                  command=stats_window.destroy).pack(pady=10)
    
    def _show_history_window(self):
        """Open a new window showing test history"""
        history_window = tk.Toplevel(self.root)
        history_window.title("Test History")
        history_window.geometry("700x600")  # Increased from 500
        
        # Title
        title_frame = ttk.Frame(history_window, padding="10")
        title_frame.pack(fill="x")
        ttk.Label(title_frame, text="Your Typing Test History", 
                 font=("Helvetica", 16, "bold")).pack()
        
        # Personal bests section
        best_wpm, best_accuracy = self._get_personal_bests()
        if best_wpm and best_accuracy:
            bests_frame = ttk.Frame(history_window, padding="10")
            bests_frame.pack(fill="x")
            
            ttk.Label(bests_frame, text="🏆 Personal Bests", 
                     font=("Helvetica", 12, "bold")).pack(anchor="w")
            
            ttk.Label(bests_frame, 
                     text=f"Best WPM: {best_wpm['wpm']} ({best_wpm['timestamp']})",
                     foreground="green").pack(anchor="w", padx=20)
            
            ttk.Label(bests_frame, 
                     text=f"Best Accuracy: {best_accuracy['accuracy']:.1f}% ({best_accuracy['timestamp']})",
                     foreground="blue").pack(anchor="w", padx=20)
            
            # Calculate average
            avg_wpm = sum(r['wpm'] for r in self.history) / len(self.history)
            avg_accuracy = sum(r['accuracy'] for r in self.history) / len(self.history)
            
            ttk.Label(bests_frame, 
                     text=f"Average WPM: {avg_wpm:.1f}",
                     foreground="purple").pack(anchor="w", padx=20)
            
            ttk.Label(bests_frame, 
                     text=f"Average Accuracy: {avg_accuracy:.1f}%",
                     foreground="purple").pack(anchor="w", padx=20)
            
            ttk.Separator(history_window, orient='horizontal').pack(fill='x', pady=10)
        
        # History list
        list_frame = ttk.Frame(history_window, padding="10")
        list_frame.pack(fill="both", expand=True)
        
        ttk.Label(list_frame, text="Test Results:", 
                 font=("Helvetica", 11, "bold")).pack(anchor="w")
        
        # Create scrollable text widget for history
        scroll_frame = ttk.Frame(list_frame)
        scroll_frame.pack(fill="both", expand=True, pady=(5, 0))
        
        scrollbar = ttk.Scrollbar(scroll_frame)
        scrollbar.pack(side="right", fill="y")
        
        history_text = tk.Text(scroll_frame, height=15, wrap="none", 
                              yscrollcommand=scrollbar.set, font=("Courier", 10))
        history_text.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=history_text.yview)
        
        # Display history (most recent first)
        if self.history:
            # Header
            header = f"{'Date & Time':<20} {'WPM':<8} {'Accuracy':<10} {'Words':<8}\n"
            header += "-" * 60 + "\n"
            history_text.insert("1.0", header)
            
            for result in reversed(self.history):
                line = f"{result['timestamp']:<20} {result['wpm']:<8} {result['accuracy']:>6.1f}%   {result['words_typed']:<8}\n"
                history_text.insert(tk.END, line)
        else:
            history_text.insert("1.0", "No test history yet. Complete a test to see your results here!")
        
        history_text.config(state="disabled")
        
        # Close button
        button_frame = ttk.Frame(history_window, padding="10")
        button_frame.pack(fill="x")
        
        ttk.Button(button_frame, text="Clear History", 
                  command=lambda: self._clear_history(history_window)).pack(side="left")
        ttk.Button(button_frame, text="Close", 
                  command=history_window.destroy).pack(side="right")
    
    def _clear_history(self, window):
        """Clear all test history after confirmation"""
        if messagebox.askyesno("Confirm", "Are you sure you want to clear all test history?"):
            self.history = []
            self._save_history()
            messagebox.showinfo("Success", "History cleared!")
            window.destroy()

    def _load_settings(self):
        """Load settings from JSON file"""
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}
    
    def _save_settings(self):
        """Save settings to JSON file"""
        try:
            with open(SETTINGS_FILE, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except IOError as e:
            messagebox.showerror("Error", f"Could not save settings: {e}")
    
    def _show_settings_window(self):
        """Open settings configuration window"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Test Settings")
        settings_window.geometry("550x650")  # Increased size
        
        main_frame = ttk.Frame(settings_window, padding="20")
        main_frame.pack(fill="both", expand=True)
        
        ttk.Label(main_frame, text="⚙ Test Settings", 
                 font=("Helvetica", 16, "bold")).pack(pady=(0, 20))
        
        # Difficulty setting
        diff_frame = ttk.LabelFrame(main_frame, text="Difficulty Level", padding="10")
        diff_frame.pack(fill="x", pady=(0, 15))
        
        difficulty_var = tk.StringVar(value=self.difficulty)
        
        ttk.Radiobutton(diff_frame, text="Easy - Simple everyday words", 
                       variable=difficulty_var, value='easy').pack(anchor="w", pady=2)
        ttk.Radiobutton(diff_frame, text="Medium - Standard text (default)", 
                       variable=difficulty_var, value='medium').pack(anchor="w", pady=2)
        ttk.Radiobutton(diff_frame, text="Hard - Complex vocabulary & technical terms", 
                       variable=difficulty_var, value='hard').pack(anchor="w", pady=2)
        ttk.Radiobutton(diff_frame, text="Coding - Programming syntax & code", 
                       variable=difficulty_var, value='coding').pack(anchor="w", pady=2)
        
        # Duration setting
        dur_frame = ttk.LabelFrame(main_frame, text="Test Duration", padding="10")
        dur_frame.pack(fill="x", pady=(0, 15))
        
        duration_var = tk.IntVar(value=self.test_duration)
        
        ttk.Radiobutton(dur_frame, text="30 seconds - Quick test", 
                       variable=duration_var, value=30).pack(anchor="w", pady=2)
        ttk.Radiobutton(dur_frame, text="60 seconds - Standard (default)", 
                       variable=duration_var, value=60).pack(anchor="w", pady=2)
        ttk.Radiobutton(dur_frame, text="90 seconds - Extended", 
                       variable=duration_var, value=90).pack(anchor="w", pady=2)
        ttk.Radiobutton(dur_frame, text="120 seconds - Long test", 
                       variable=duration_var, value=120).pack(anchor="w", pady=2)
        
        # Custom text setting
        custom_frame = ttk.LabelFrame(main_frame, text="Custom Text (Optional)", padding="10")
        custom_frame.pack(fill="x", pady=(0, 15))  # Changed from fill="both", expand=True
        
        ttk.Label(custom_frame, text="Enter your own text to practice:", 
                 font=("Helvetica", 9)).pack(anchor="w", pady=(0, 5))
        
        custom_text_widget = tk.Text(custom_frame, height=6, wrap="word", font=("Arial", 10))
        custom_text_widget.pack(fill="x")  # Changed from fill="both", expand=True
        
        if self.custom_text:
            custom_text_widget.insert("1.0", self.custom_text)
        
        ttk.Label(custom_frame, text="(Leave empty to use random texts)", 
                 font=("Helvetica", 8, "italic"), foreground="gray").pack(anchor="w", pady=(5, 0))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=(10, 0))
        
        def save_and_close():
            # Update settings
            self.difficulty = difficulty_var.get()
            self.test_duration = duration_var.get()
            self.custom_text = custom_text_widget.get("1.0", "end-1c").strip()
            
            self.settings['difficulty'] = self.difficulty
            self.settings['duration'] = self.test_duration
            self.settings['custom_text'] = self.custom_text
            
            self._save_settings()
            
            # Update UI
            self.time_label.config(text=f"Time: {self.test_duration}s")
            
            messagebox.showinfo("Settings Saved", 
                              f"Settings updated!\n\nDifficulty: {self.difficulty.title()}\nDuration: {self.test_duration}s")
            settings_window.destroy()
        
        ttk.Button(button_frame, text="Save Settings", 
                  command=save_and_close).pack(side="right")
        ttk.Button(button_frame, text="Cancel", 
                  command=settings_window.destroy).pack(side="right", padx=(0, 8))


                               


if __name__ == "__main__":
    root = tk.Tk()
    app = TypingSpeedTestApp(root)
    root.mainloop()