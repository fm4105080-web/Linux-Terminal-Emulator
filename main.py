import customtkinter as ctk
from logic import FileSystem
from PIL import Image
import os

class PyOSApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PyOS - Linux Simulator (Fixed)")
        self.geometry("950x850")
        self.fs = FileSystem()

        curr_dir = os.path.dirname(os.path.abspath(__file__))
        self.folder_icon = self.load_icon(curr_dir, "folder")
        self.file_icon = self.load_icon(curr_dir, "file")

        self.path_label = ctk.CTkLabel(self, text=f"Path: {self.fs.pwd()}", font=("Arial", 22, "bold"))
        self.path_label.pack(pady=15)

        self.files_frame = ctk.CTkScrollableFrame(self, width=850, height=350, fg_color="#0f172a")
        self.files_frame.pack(pady=10)

        self.terminal = ctk.CTkTextbox(self, width=850, height=280, fg_color="#1e293b", text_color="#10b981", font=("Consolas", 14))
        self.terminal.pack(pady=10)

        self.cmd_entry = ctk.CTkEntry(self, placeholder_text="ls -l, rm, cat, nano, chmod...", width=750, height=45)
        self.cmd_entry.pack(pady=15)
        self.cmd_entry.bind("<Return>", self.execute_command)

        self.update_display()

    def load_icon(self, d, n):
        for e in [".png", ".jpg"]:
            p = os.path.join(d, n + e)
            if os.path.exists(p): return ctk.CTkImage(Image.open(p), size=(60, 60))
        return None

    def open_nano_editor(self, filename):
        editor = ctk.CTkToplevel(self)
        editor.title(f"Nano - {filename}")
        editor.geometry("400x450")
        editor.attributes("-topmost", True)
        text_area = ctk.CTkTextbox(editor, width=380, height=350)
        text_area.pack(pady=10)
        curr_content = self.fs.get_current_dir().get(filename, "")
        if isinstance(curr_content, str): text_area.insert("0.0", curr_content)

        def save_and_close():
            content = text_area.get("0.0", "end").strip()
            msg = self.fs.nano(filename, content)
            self.terminal.insert("end", f"\n[Nano] {msg}")
            editor.destroy()
            self.update_display()

        ctk.CTkButton(editor, text="Save", command=save_and_close).pack(pady=5)

    def update_display(self):
        for w in self.files_frame.winfo_children(): w.destroy()
        self.path_label.configure(text=f"Path: {self.fs.pwd()}")
        curr_data = self.fs.get_current_dir()
        for item in self.fs.ls():
            icon = self.folder_icon if isinstance(curr_data[item], dict) else self.file_icon
            ctk.CTkButton(self.files_frame, text=item, image=icon, compound="top", fg_color="transparent").pack(side="left", padx=20, pady=20)

    def execute_command(self, e):
        raw_input = self.cmd_entry.get().strip()
        args = raw_input.split()
        if not args: return
        cmd = args[0].lower()
        output = ""

        try:
            if cmd == "rm":
                target = args[-1]
                flag = "-d" if "-d" in args else None
                res = self.fs.rm(target, flag=flag)
                output = f"Deleted {target}" if res else f"rm: cannot remove '{target}': No such file or directory"
            elif cmd == "chmod" and len(args) > 2: output = self.fs.chmod(args[1], args[2])
            elif cmd == "ls":
                if "-l" in args: output = self.fs.ls_l()
                else: output = "  ".join(self.fs.ls())
            elif cmd == "cat" and len(args) > 1: output = self.fs.cat(args[1])
            elif cmd == "nano" and len(args) > 1: self.open_nano_editor(args[1]); output = "Nano opened."
            elif cmd == "mkdir": self.fs.mkdir(args[1]); output = f"Folder created."
            elif cmd == "touch": output = self.fs.touch(args[1])
            elif cmd == "cd": self.fs.cd(args[1] if len(args)>1 else "~"); output = f"Moved to {self.fs.pwd()}"
            elif cmd == "clear": self.terminal.delete("0.0", "end"); self.cmd_entry.delete(0, "end"); return
            else: output = f"Command '{cmd}' not found."
        except Exception as ex: output = f"Error: {ex}"

        self.terminal.insert("end", f"\n$ {raw_input}\n{output}")
        self.terminal.see("end")
        self.cmd_entry.delete(0, "end")
        self.update_display()

if __name__ == "__main__":
    PyOSApp().mainloop()