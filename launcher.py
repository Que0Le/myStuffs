import tkinter as tk
from tkinter import ttk, filedialog
import json

# Example command data for CommandFrame
cmd_data = {
    "name": "Deploy Web App",
    "template": (
        "scp -r {{source:dir}} {{user:text}}@{{host:dropdown}}:{{target_dir:dir}} && "
        "ssh {{user:text}}@{{host:dropdown}} 'cd {{target_dir:dir}} && docker-compose up -d'"
    ),
    "placeholders": {
        "source": {"type": "dir", "label": "Source Folder"},
        "user": {"type": "text", "label": "Username", "default": "ubuntu"},
        "host": {
            "type": "dropdown",
            "label": "Server Host",
            "choices": ["prod.example.com", "staging.example.com", "local.test"],
        },
        "target_dir": {
            "type": "dir",
            "label": "Remote Path",
            "default": "/var/www/app",
        },
    },
    "p123": {}
}

cmd_db = [
    {
        "name": "Deploy Web App",
        "description": "A long description",
        "template": (
            "scp -r {{source:dir}} {{user:text}}@{{host:dropdown}}:{{target_dir:dir}} && "
            "ssh {{user:text}}@{{host:dropdown}} 'cd {{target_dir:dir}} && docker-compose up -d'"
        ),
        "placeholders": {
            "source": {"type": "dir", "label": "Source Folder"},
            "user": {"type": "text", "label": "Username", "default": "ubuntu"},
            "host": {
                "type": "dropdown",
                "label": "Server Host",
                "choices": ["prod.example.com", "staging.example.com", "local.test"],
            },
            "target_dir": {
                "type": "dir",
                "label": "Remote Path",
                "default": "/var/www/app",
            },
        },
    },
    {
        "name": "Some command",
        "description": "Another long description",
        "template": ("scp -r  {{target_dir:dir}} && docker-compose up -d'"),
        "placeholders": {
            "target_dir": {
                "type": "dir",
                "label": "Remote Path",
                "default": "/var/www/app",
            }
        },
    },
        {
        "name": "Fixed command",
        "description": "Another long description",
        "template": "scp -r  {{target_dir:dir}} && docker-compose up -d'",
        "placeholders": {},
    },
]

# ---------------------------------------------------------------------
# Simplified CommandFrame using grid layout internally
# ---------------------------------------------------------------------
class CommandFrame(ttk.Frame):
    def __init__(self, parent, command_data, **kwargs):
        super().__init__(parent, **kwargs)
        self.configure(borderwidth=2, relief="ridge", padding=10)
        self.template = command_data["template"]
        self.placeholders = command_data["placeholders"]
        self.inputs = {}

        # Title
        ttk.Label(self, text=command_data["name"], font=("Segoe UI", 12, "bold")).grid(
            row=0, column=0, columnspan=3, sticky="w", pady=(0, 10)
        )

        # Create input rows
        if command_data["type"] == "builder":
            self._create_input_fields()

        # Live preview
        ttk.Label(self, text="Snippet:", font=("Segoe UI", 10, "bold")).grid(
            row=len(self.placeholders) + 1, column=0, sticky="w", pady=(10, 2)
        )
        self.snippet_var = tk.StringVar()
        ttk.Label(
            self, textvariable=self.snippet_var, wraplength=700, justify="left"
        ).grid(row=len(self.placeholders) + 2, column=0, columnspan=3, sticky="w")
        self._update_preview()

        # Configure grid expansion
        self.columnconfigure(1, weight=1)

    def _create_input_fields(self):
        for row, (name, meta) in enumerate(self.placeholders.items(), start=1):
            ttk.Label(self, text=meta.get("label", name)).grid(
                row=row, column=0, sticky="w", padx=5, pady=3
            )
            ptype = meta["type"]
            default = meta.get("default", "")
            var = tk.StringVar(value=default)

            if ptype == "text":
                entry = ttk.Entry(self, textvariable=var, width=30)
                entry.grid(row=row, column=1, sticky="ew", padx=5)
                var.trace_add("write", lambda *_: self._update_preview())

            elif ptype == "dropdown":
                combo = ttk.Combobox(
                    self,
                    textvariable=var,
                    values=meta["choices"],
                    width=30,
                    state="normal",
                )
                combo.grid(row=row, column=1, sticky="ew", padx=5)
                combo.bind("<<ComboboxSelected>>", lambda *_: self._update_preview())

            elif ptype in ("file", "dir"):
                entry = ttk.Entry(self, textvariable=var, width=30)
                entry.grid(row=row, column=1, sticky="ew", padx=5)
                var.trace_add("write", lambda *_: self._update_preview())
                browse_btn = ttk.Button(
                    self,
                    text="Browse",
                    command=lambda v=var, t=ptype: self._browse(v, t),
                )
                browse_btn.grid(row=row, column=2, padx=5)

            self.inputs[name] = var

    def _browse(self, var, ptype):
        path = (
            filedialog.askdirectory()
            if ptype == "dir"
            else filedialog.askopenfilename()
        )
        if path:
            var.set(path)
            self._update_preview()

    def _update_preview(self):
        import re

        rendered = self.template
        for name, var in self.inputs.items():
            rendered = re.sub(rf"{{{{{name}:\w+}}}}", var.get().strip(), rendered)
        self.snippet_var.set(rendered)


# ---------------------------------------------------------------------
# Main App class
# ---------------------------------------------------------------------
class App:
    def __init__(self, root):
        self.root = root
        self.root.title("List Manager")
        self.root.geometry("800x600")
        self.root.bind("<Escape>", lambda e: self.root.destroy())

        # --- Top scrollable frame ---
        self.top_frame = tk.Frame(self.root, bd=2, relief="sunken")
        self.top_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.canvas = tk.Canvas(self.top_frame, bg="#f9f9f9")
        self.scrollbar = tk.Scrollbar(
            self.top_frame, orient="vertical", command=self.canvas.yview
        )
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        # Create scrollable container
        ######
        self.scrollable_outer = tk.Frame(self.canvas, bg="red", bd=2, relief="solid")
        self.scrollable_frame = tk.Frame(self.scrollable_outer, bg="#f0f0f0")

        # pack the inner frame inside the bordered outer frame
        self.scrollable_frame.pack(fill="both", expand=True, padx=2, pady=2)

        self.canvas.create_window((0, 0), window=self.scrollable_outer, anchor="nw")
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.scrollable_frame.columnconfigure(0, weight=1)
        #######

        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        # --- Bottom control buttons ---
        self.bottom_frame = tk.Frame(self.root, bg="#e9e9e9", bd=2, relief="groove")
        self.bottom_frame.pack(fill="x", padx=10, pady=5)

        self.add_button = tk.Button(
            self.bottom_frame, text="Add New", command=self.add_line
        )
        self.add_button.pack(side="left", padx=5, pady=5, expand=True, fill="x")

        self.add_cmd_button = tk.Button(
            self.bottom_frame, text="Add Command", command=self.add_cmd_frame
        )
        self.add_cmd_button.pack(side="left", padx=5, pady=5, expand=True, fill="x")

        self.close_button = tk.Button(
            self.bottom_frame, text="Close", command=self.root.destroy
        )
        self.close_button.pack(side="right", padx=5, pady=5, expand=True, fill="x")

        # Track lines
        self.lines = []
        self.line_index = 0

    # --- Simple text entry line ---
    def create_line_frame(self, parent):
        frame = tk.Frame(parent, bd=1, relief="groove", bg="#ffffff")
        frame.columnconfigure(0, weight=1)

        entry = tk.Entry(frame)
        entry.grid(row=0, column=0, sticky="ew", padx=5, pady=5)

        copy_btn = tk.Button(frame, text="Copy", command=lambda: self.copy_text(entry))
        copy_btn.grid(row=0, column=1, padx=5)

        del_btn = tk.Button(
            frame, text="Delete", command=lambda: self.delete_line(frame)
        )
        del_btn.grid(row=0, column=2, padx=5)

        return frame

    def add_line(self):
        frame = self.create_line_frame(self.scrollable_frame)
        frame.grid(row=self.line_index, column=0, sticky="ew", padx=4, pady=4)
        self.lines.append(frame)
        self.line_index += 1

    def add_cmd_frame(self):
        for cmd in cmd_db:
            cmd_frame = CommandFrame(self.scrollable_frame, cmd)
            cmd_frame.grid(row=self.line_index, column=0, sticky="ew", padx=4, pady=4)
            self.lines.append(cmd_frame)
            self.line_index += 1

    def create_cmd_frames(self, cmds: dict):
        for cmd in cmds:
            # construction fields
            cmd_frame = CommandFrame(self.scrollable_frame, cmd)
            cmd_frame.grid(row=self.line_index, column=0, sticky="ew", padx=4, pady=4)
            self.lines.append(cmd_frame)
            self.line_index += 1

    def copy_text(self, entry):
        text = entry.get()
        self.root.clipboard_clear()
        self.root.clipboard_append(text)

    def delete_line(self, frame):
        frame.destroy()
        self.lines.remove(frame)
        self.reorder_lines()

    def reorder_lines(self):
        for i, frame in enumerate(self.lines):
            frame.grid_configure(row=i)


# ---------------------------------------------------------------------
# Run app
# ---------------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    with open('data.json') as f:
        d = json.load(f)
        app.create_cmd_frames(d["commands"])
    root.mainloop()
