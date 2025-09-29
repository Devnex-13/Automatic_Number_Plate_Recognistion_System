import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

class CameraControlGUI:
    def __init__(self, master):
        self.master = master
        master.title("Camera Control Dashboard")
        master.geometry("800x600")

        # Create a frame for the dashboard (left side)
        self.dashboard = ttk.Frame(master, padding="10")
        self.dashboard.pack(side=tk.LEFT, fill=tk.Y)

        # Create a frame for the output display (right side)
        self.output_frame = ttk.Frame(master, padding="10")
        self.output_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Create buttons for the dashboard
        self.buttons = [
            ("Start Camera", self.start_camera),
            ("Turn Off", self.turn_off),
            ("Insert Dataset", self.insert_dataset),
            ("Process Single Image", self.process_single_image),
            ("Check Database", self.check_database),
            ("Clear Dataset", self.clear_dataset),
            ("Quit", self.quit_app)
        ]

        for text, command in self.buttons:
            ttk.Button(self.dashboard, text=text, command=command).pack(pady=5, fill=tk.X)

        # Create output display
        self.output_display = tk.Text(self.output_frame, wrap=tk.WORD, width=60, height=30)
        self.output_display.pack(fill=tk.BOTH, expand=True)

    def start_camera(self):
        self.update_output("Starting camera...")

    def turn_off(self):
        self.update_output("Turning off camera...")

    def insert_dataset(self):
        self.update_output("Inserting dataset...")

    def process_single_image(self):
        self.update_output("Processing single image...")

    def check_database(self):
        self.update_output("Checking database...")

    def clear_dataset(self):
        self.update_output("Clearing dataset...")

    def quit_app(self):
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            self.master.quit()

    def update_output(self, message):
        self.output_display.insert(tk.END, message + "\n")
        self.output_display.see(tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = CameraControlGUI(root)
    root.mainloop()

print("GUI application has been closed.")