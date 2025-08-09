import customtkinter
import animeTranslator
from tkinter import filedialog

class MyScrollableCheckboxFrame(customtkinter.CTkScrollableFrame):
    def __init__(self, master, title, values):
        super().__init__(master, label_text=title)
        self.grid_columnconfigure(0, weight=1)
        self.values = values
        self.checkboxes = []

        for i, value in enumerate(self.values):
            checkbox = customtkinter.CTkCheckBox(self, text=value)
            checkbox.grid(row=i, column=0, padx=20, pady=(10, 0), sticky="w")
            self.checkboxes.append(checkbox)

    def get(self):
        checked_checkboxes = []
        for checkbox in self.checkboxes:
            if checkbox.get() == 1:
                checked_checkboxes.append(checkbox.cget("text"))
        return checked_checkboxes
    
class VideoFileSelectionFrame(customtkinter.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.grid_columnconfigure(0, weight=1)
        self.selected_file = None

        self.file_label = customtkinter.CTkLabel(self, text=f"Selected video file: {self.selected_file}", fg_color="lightgray", corner_radius=6)
        self.file_label.grid(row=0, column=0, padx=20, pady=20, columnspan=3, sticky="ew")

        button = customtkinter.CTkButton(self, text="Select video file", command=master.choose_file_callback, hover=True)
        button.grid(row=1, column=0, padx=20, pady=20, sticky="ew")

        button = customtkinter.CTkButton(self, text="Clear selection", command=self.clear_file_selection, hover=True)
        button.grid(row=1, column=1, padx=20, pady=20, sticky="ew")

    def clear_file_selection(self):
        if not self.selected_file:
            return
        self.selected_file = None
        self.master.update_selected_file_label()
        self.master.update_available_subtitles()

class SubtitleSelectionFrame(customtkinter.CTkFrame):
    def __init__(self, master, title, values):
        super().__init__(master)
        self.grid_columnconfigure(0, weight=1)
        self.title = title
        self.values = values
        self.checkboxes = []

        self.title = customtkinter.CTkLabel(self, text=self.title, fg_color="orange", corner_radius=6)
        self.title.grid(row=0, column=0, padx=20, pady=(10, 0), sticky="ew")

        for i, value in enumerate(self.values):
            checkbox = customtkinter.CTkCheckBox(self, text=value)
            checkbox.grid(row=i+1, column=0, padx=20, pady=(10, 0), sticky="w")
            self.checkboxes.append(checkbox)

    def get(self):
        checked_checkboxes = []
        for checkbox in self.checkboxes:
            if checkbox.get() == 1:
                checked_checkboxes.append(checkbox.cget("text"))
        return checked_checkboxes

class MyCheckboxFrame(customtkinter.CTkFrame):
    def __init__(self, master, title, values):
        super().__init__(master)
        self.grid_columnconfigure(0, weight=1)
        self.title = title
        self.values = values
        self.checkboxes = []

        self.title = customtkinter.CTkLabel(self, text=self.title, fg_color="orange", corner_radius=6)
        self.title.grid(row=0, column=0, padx=20, pady=(10, 0), sticky="ew")

        for i, value in enumerate(self.values):
            checkbox = customtkinter.CTkCheckBox(self, text=value)
            checkbox.grid(row=i+1, column=0, padx=20, pady=(10, 0), sticky="w")
            self.checkboxes.append(checkbox)

    def get(self):
        checked_checkboxes = []
        for checkbox in self.checkboxes:
            if checkbox.get() == 1:
                checked_checkboxes.append(checkbox.cget("text"))
        return checked_checkboxes
    
class MyRadioButtonFrame(customtkinter.CTkFrame):
    def __init__(self, master, title, values):
        super().__init__(master)
        self.grid_columnconfigure(0, weight=1)
        self.values = values
        self.title = title
        self.radiobuttons = []
        self.variable = customtkinter.StringVar(value="")

        self.title = customtkinter.CTkLabel(self, text=self.title, fg_color="orange", corner_radius=6)
        self.title.grid(row=0, column=0, padx=10, pady=(10, 0), sticky="ew")

        for i, value in enumerate(self.values):
            if i == 0:
                self.variable.set(value)
            radiobutton = customtkinter.CTkRadioButton(self, text=value, value=value, variable=self.variable)
            radiobutton.grid(row=i+1, column=0, padx=10, pady=(10, 0), sticky="w")
            self.radiobuttons.append(radiobutton)
    
    def get(self):
        return self.variable.get() if self.variable.get() else None
    
    def set(self, value):
        self.variable.set(value)


class App(customtkinter.CTk):
    def __init__(self):
        super().__init__()

        customtkinter.set_widget_scaling(2.0)

        self.title("Automatic Anime Translator")
        self.geometry("2500x1400")
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure((0, 1), weight=1)

        self.selected_file = None
    
        self.scrollable_checkbox_frame = MyScrollableCheckboxFrame(self, "Scrollable Checkboxes", ["Extract English subtitles", "Remove non-jpn audio", "Translate subtitles"])
        self.scrollable_checkbox_frame.grid(row=0, column=0, padx=10, pady=(10, 0), sticky="nsew")

        self.radiobutton_frame = MyRadioButtonFrame(self, "Options", ["Option A", "Option B", "Option C", "Option D"])
        self.radiobutton_frame.grid(row=0, column=1, padx=(0, 10), pady=(10, 0), sticky="nsew")

        self.file_selection_frame = VideoFileSelectionFrame(self)
        self.file_selection_frame.grid(row=1, column=0, padx=10, pady=(10, 0), sticky="new", columnspan=2)

        if self.selected_file:
            subs = animeTranslator.available_subtitles(self.selected_file)
            self.subtitle_selection_frame = SubtitleSelectionFrame(self, "Available Subtitles", subs)
            self.subtitle_selection_frame.grid(row=2, column=0, padx=10, pady=(10, 0), sticky="nsew", columnspan=2)


        button = customtkinter.CTkButton(self, text="Extract Subtitles", command=self.extract_subtitles_callback, hover=True)
        button.grid(row=3, column=0, padx=20, pady=20, sticky="ew", columnspan=2)

    def button_callback(self):
        print("---------------")
        print("Checked checkboxes, frame 1:", self.scrollable_checkbox_frame.get())
        print("Checked radio button, frame 2:", self.radiobutton_frame.get())
        print("Selected file:", self.file_selection_frame.selected_file)
        print("Selected subtitle:", self.subtitle_selection_frame.get())
        print("---------------")

    def extract_subtitles_callback(self):
        if not self.file_selection_frame.selected_file:
            print("No file selected.")
            return
        
        selected_subtitles = self.subtitle_selection_frame.get()
        if not selected_subtitles:
            print("No subtitles selected.")
            return

        if "Remove non-jpn audio" in self.scrollable_checkbox_frame.get():
            self.remove_english_dubs()

        temp_subs = None
        if "Extract English subtitles" in self.scrollable_checkbox_frame.get():
            for subtitle in selected_subtitles:
                subtitle_arr = subtitle.split(" - ")
                if len(subtitle_arr) < 3:
                    print(f"Invalid subtitle format: {subtitle}")
                    continue
                # Assuming the format is "index - title - codec - language"
                index = subtitle_arr[0]
                language = subtitle_arr[-1].strip()
                print(f"Extracting subtitles from {self.file_selection_frame.selected_file} with index {index} and language {language}...")
                try:
                    temp_subs = animeTranslator.extract_subtitles(self.file_selection_frame.selected_file, index, language)
                    print(f"Subtitles extracted successfully for {subtitle}.")
                except Exception as e:
                    print(f"Error extracting subtitles for {subtitle}: {e}")
            
            if "Translate subtitles" in self.scrollable_checkbox_frame.get() and temp_subs:
                print("Translating subtitles...")
                try:
                    animeTranslator.translate_srt_file(temp_subs, "./Active files/translated.srt")
                    print("Subtitles translated successfully.")
                except Exception as e:
                    print(f"Error translating subtitles: {e}")
    
    def remove_english_dubs(self):
        if not self.file_selection_frame.selected_file:
            print("No file selected.")
            return
        
        print(f"Removing English dubs from {self.file_selection_frame.selected_file}...")
        try:
            animeTranslator.remove_english_and_subtitles(self.file_selection_frame.selected_file)
            print("English dubs removed successfully.")
        except Exception as e:
            print(f"Error removing English dubs: {e}")

    def choose_file_callback(self):
        file_path = filedialog.askopenfilename(title="Select a file", filetypes=[("Video files", ('*.mp4', '*.mkv', '*.avi', '*.mov'))])
        if file_path:
            print("Selected file:", file_path)
            self.file_selection_frame.selected_file = file_path
        elif self.file_selection_frame.selected_file:
            return
        self.update_selected_file_label()
        self.update_available_subtitles()

    def update_selected_file_label(self):
        # Only show the last folder and filename
        print("Updating selected file label...")
        filename = (self.file_selection_frame.selected_file.split("/")[-2] + "/" + self.file_selection_frame.selected_file.split("/")[-1]) if self.file_selection_frame.selected_file else "None"
        self.file_selection_frame.file_label.configure(text=f"Selected file: {filename}")
    
    def update_available_subtitles(self):
        print("Updating available subtitles...")
        if self.file_selection_frame.selected_file:
            print("Updating available subtitles for:", self.file_selection_frame.selected_file)
            subs = animeTranslator.available_subtitles(self.file_selection_frame.selected_file)
            print("Available subtitles:", subs)
            if hasattr(self, 'subtitle_selection_frame') and self.subtitle_selection_frame is not None:
                self.subtitle_selection_frame.destroy()
            self.subtitle_selection_frame = SubtitleSelectionFrame(self, "Available Subtitles", subs)
            self.subtitle_selection_frame.grid(row=2, column=0, padx=10, pady=(10, 0), sticky="nsew", columnspan=2)
        else:
            if hasattr(self, 'subtitle_selection_frame') and self.subtitle_selection_frame is not None:
                self.subtitle_selection_frame.destroy()
            self.subtitle_selection_frame = None

app = App()
app.mainloop()