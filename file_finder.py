import os
import string
import threading
import tkinter as tk
from tkinter import ttk, messagebox

PHOTO_EXTS = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp")
SONG_EXTS = (".mp3", ".wav", ".m4a", ".flac", ".aac", ".ogg")
PDF_EXTS = (".pdf",)
WORD_EXTS = (".doc", ".docx", ".odt", ".rtf")

SKIP_DIRS = {
    "$recycle.bin",
    "system volume information",
    "windows",
    "program files",
    "program files (x86)",
    "programdata",
    "appdata",
    "node_modules",
    ".git",
    "__pycache__",
    "androidstudio",
    "venv",
    ".venv",
    "site-packages",
}


def get_available_drives():
    drives = []
    for letter in string.ascii_uppercase:
        drive_path = f"{letter}:\\"
        if os.path.exists(drive_path):
            drives.append(drive_path)
    return drives


class UniversalFinderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Universal File & Folder Finder")
        self.root.geometry("980x610")
        self.root.minsize(820, 500)

        # (item_type, name, full_path)
        self.indexed_items = []
        self.is_indexing = False

        # Sort state: False = Relevance, True + False = A->Z, True + True = Z->A
        self.sort_by_name = False
        self.sort_descending = False
        

        self._setup_styles()
        self._build_ui()

        # Start indexing drives in the background when the app opens
        self.start_indexing()

    def _setup_styles(self):
        bg_main = "#0f172a"
        bg_card = "#1e293b"
        bg_input = "#0b1120"
        fg_text = "#f8fafc"
        fg_muted = "#94a3b8"
        accent = "#3b82f6"
        accent_hover = "#2563eb"

        self.root.configure(bg=bg_main)

        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Main.TFrame", background=bg_main)
        style.configure("Card.TFrame", background=bg_card)

        style.configure(
            "Title.TLabel",
            background=bg_main,
            foreground=fg_text,
            font=("Segoe UI", 16, "bold"),
        )
        style.configure(
            "Sub.TLabel",
            background=bg_main,
            foreground=fg_muted,
            font=("Segoe UI", 9),
        )
        style.configure(
            "CardLabel.TLabel",
            background=bg_card,
            foreground=fg_text,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Status.TLabel",
            background=bg_card,
            foreground=fg_muted,
            font=("Segoe UI", 9),
        )

        style.configure(
            "Search.TEntry",
            fieldbackground=bg_input,
            foreground=fg_text,
            insertcolor=fg_text,
            borderwidth=1,
            relief="flat",
            font=("Segoe UI", 11),
            padding=8,
        )

        style.configure(
            "Accent.TButton",
            background=accent,
            foreground="#ffffff",
            font=("Segoe UI", 10, "bold"),
            padding=(14, 7),
            borderwidth=0,
        )
        style.map(
            "Accent.TButton",
            background=[("active", accent_hover)],
        )

        style.configure(
            "Secondary.TButton",
            background="#334155",
            foreground=fg_text,
            font=("Segoe UI", 9, "bold"),
            padding=(12, 7),
            borderwidth=0,
        )
        style.map(
            "Secondary.TButton",
            background=[("active", "#475569")],
        )

        style.configure(
            "Filter.TRadiobutton",
            background=bg_card,
            foreground=fg_text,
            font=("Segoe UI", 9),
        )
        style.map(
            "Filter.TRadiobutton",
            background=[("active", bg_card)],
        )

        style.configure(
            "Treeview",
            background=bg_input,
            foreground=fg_text,
            fieldbackground=bg_input,
            borderwidth=0,
            rowheight=28,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Treeview.Heading",
            background="#1e293b",
            foreground=fg_text,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
        )
        style.map(
            "Treeview",
            background=[("selected", "#1d4ed8")],
            foreground=[("selected", "#ffffff")],
        )

    def _build_ui(self):
        main = ttk.Frame(self.root, style="Main.TFrame", padding=16)
        main.pack(fill="both", expand=True)

        # Header
        header = ttk.Frame(main, style="Main.TFrame")
        header.pack(fill="x", pady=(0, 12))

        ttk.Label(
            header,
            text="Universal File & Folder Finder",
            style="Title.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            header,
            text="Search files and folders across all drives and show their locations",
            style="Sub.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        # Search & Controls Card
        search_card = ttk.Frame(main, style="Card.TFrame", padding=14)
        search_card.pack(fill="x", pady=(0, 12))

        row1 = ttk.Frame(search_card, style="Card.TFrame")
        row1.pack(fill="x")

        self.query_var = tk.StringVar()
        self.search_entry = ttk.Entry(
            row1,
            textvariable=self.query_var,
            style="Search.TEntry",
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.search_entry.bind("<Return>", lambda _e: self.perform_search())
        self.search_entry.focus_set()

        ttk.Button(
            row1,
            text="Search",
            style="Accent.TButton",
            command=self.perform_search,
        ).pack(side="left", padx=(0, 8))

        self.refresh_btn = ttk.Button(
            row1,
            text="Re-Index Drives",
            style="Secondary.TButton",
            command=self.start_indexing,
        )
        self.refresh_btn.pack(side="left")

        # Filter & Sort Row
        row2 = ttk.Frame(search_card, style="Card.TFrame")
        row2.pack(fill="x", pady=(10, 0))

        ttk.Label(row2, text="Type:", style="CardLabel.TLabel").pack(
            side="left", padx=(0, 8)
        )

        self.filter_var = tk.StringVar(value="All")
        for f_name in [
            "All",
            "Files",
            "Folders",
            "Photos",
            "Songs",
            "PDF",
            "Words",
        ]:
            ttk.Radiobutton(
                row2,
                text=f_name,
                value=f_name,
                variable=self.filter_var,
                style="Filter.TRadiobutton",
                command=self.perform_search,
            ).pack(side="left", padx=(0, 10))

        self.sort_btn = ttk.Button(
            row2,
            text="Sort Name: Relevance",
            style="Secondary.TButton",
            command=self.toggle_name_sort,
        )
        self.sort_btn.pack(side="right")

        # Results Table
        table_frame = ttk.Frame(main, style="Card.TFrame", padding=8)
        table_frame.pack(fill="both", expand=True)

        columns = ("type", "name", "location")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )
        self.tree.heading("type", text="Type")
        self.tree.heading(
            "name",
            text="Name (Click to Sort)",
            command=self.toggle_name_sort,
        )
        self.tree.heading("location", text="Location")

        self.tree.column("type", width=85, anchor="center", stretch=False)
        self.tree.column("name", width=260, anchor="w")
        self.tree.column("location", width=580, anchor="w")

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", self.open_selected_item)

        # Bottom Action & Status Bar
        bottom = ttk.Frame(main, style="Card.TFrame", padding=(12, 8))
        bottom.pack(fill="x", pady=(10, 0))

        self.status_var = tk.StringVar(value="Scanning drives...")
        ttk.Label(
            bottom,
            textvariable=self.status_var,
            style="Status.TLabel",
        ).pack(side="left")

        ttk.Button(
            bottom,
            text="Open Folder Location",
            style="Secondary.TButton",
            command=self.open_containing_folder,
        ).pack(side="right", padx=(8, 0))

        ttk.Button(
            bottom,
            text="Open Item",
            style="Accent.TButton",
            command=self.open_selected_item,
        ).pack(side="right")

    def toggle_name_sort(self):
        # Cycle: Relevance -> Name A-Z -> Name Z-A -> Relevance
        if not self.sort_by_name:
            self.sort_by_name = True
            self.sort_descending = False
            self.tree.heading("name", text="Name ▲", command=self.toggle_name_sort)
            self.sort_btn.config(text="Sort Name: A → Z")
        elif not self.sort_descending:
            self.sort_descending = True
            self.tree.heading("name", text="Name ▼", command=self.toggle_name_sort)
            self.sort_btn.config(text="Sort Name: Z → A")
        else:
            self.sort_by_name = False
            self.sort_descending = False
            self.tree.heading(
                "name", text="Name (Click to Sort)", command=self.toggle_name_sort
            )
            self.sort_btn.config(text="Sort Name: Relevance")

        self.perform_search()

    def start_indexing(self):
        if self.is_indexing:
            return
        self.is_indexing = True
        self.refresh_btn.state(["disabled"])
        self.status_var.set("Scanning drives in background...")
        threading.Thread(target=self._index_worker, daemon=True).start()

    def _index_worker(self):
        drives = get_available_drives()
        collected = []

        def handle_walk_error(_err):
            pass

        for drive in drives:
            for root, dirs, files in os.walk(
                drive, topdown=True, onerror=handle_walk_error
            ):
                dirs[:] = [d for d in dirs if d.lower() not in SKIP_DIRS]

                for d in dirs:
                    full_path = os.path.join(root, d)
                    collected.append(("Folder", d, full_path))

                for f in files:
                    full_path = os.path.join(root, f)
                    collected.append(("File", f, full_path))

        self.root.after(0, self._on_indexing_done, collected, drives)

    def _on_indexing_done(self, collected, drives):
        self.indexed_items = collected
        self.is_indexing = False
        self.refresh_btn.state(["!disabled"])
        drive_list = ", ".join(drives)
        self.status_var.set(
            f"Index ready ({drive_list}) — Total items: {len(self.indexed_items)}"
        )
        if self.query_var.get().strip() or self.filter_var.get() != "All":
            self.perform_search()

    def _get_word_priority(self, low_name, query):
        """
        0 = Exact match (e.g., 'intern')
        1 = Starts with query word/phrase (e.g., 'intern task', 'intern_notes')
        2 = Contains query as a separate word/token (e.g., 'my_intern_file')
        3 = Substring inside another word (e.g., 'internal')
        """
        base_name = os.path.splitext(low_name)[0]
        if low_name == query or base_name == query:
            return 0
        if (
            low_name.startswith(query + " ")
            or low_name.startswith(query + "_")
            or low_name.startswith(query + "-")
        ):
            return 1
        if low_name.startswith(query):
            return 1

        tokens = [
            t
            for t in low_name.replace("-", " ")
            .replace("_", " ")
            .replace(".", " ")
            .split()
            if t
        ]
        if query in tokens:
            return 2
        return 3

    def perform_search(self):
        query = self.query_var.get().strip().lower()
        selected_filter = self.filter_var.get()

        for row in self.tree.get_children():
            self.tree.delete(row)

        if not query and selected_filter == "All":
            self.status_var.set(
                f"Type a file or folder name to search (Indexed items: {len(self.indexed_items)})"
            )
            return

        # (priority, item_type, name, full_path)
        scored_results = []
        for item_type, name, full_path in self.indexed_items:
            low_name = name.lower()

            if selected_filter == "Files" and item_type != "File":
                continue
            if selected_filter == "Folders" and item_type != "Folder":
                continue
            if selected_filter == "Photos" and (
                item_type != "File" or not low_name.endswith(PHOTO_EXTS)
            ):
                continue
            if selected_filter == "Songs" and (
                item_type != "File" or not low_name.endswith(SONG_EXTS)
            ):
                continue
            if selected_filter == "PDF" and (
                item_type != "File" or not low_name.endswith(PDF_EXTS)
            ):
                continue
            if selected_filter == "Words" and (
                item_type != "File" or not low_name.endswith(WORD_EXTS)
            ):
                continue

            if query and query not in low_name:
                continue

            priority = self._get_word_priority(low_name, query) if query else 0
            scored_results.append((priority, item_type, name, full_path))

        if self.sort_by_name:
            scored_results.sort(
                key=lambda x: (x[0], x[2].lower()),
                reverse=self.sort_descending,
            )
        else:
            scored_results.sort(key=lambda x: (x[0], len(x[2]), x[2].lower()))

        results = scored_results[:1000]

        for _prio, item_type, name, full_path in results:
            self.tree.insert("", "end", values=(item_type, name, full_path))

        cap_note = " (showing first 1000)" if len(scored_results) >= 1000 else ""
        self.status_var.set(f"Results found: {len(scored_results)}{cap_note}")

    def _get_selected_path(self):
        selected = self.tree.selection()
        if not selected:
            return None
        values = self.tree.item(selected[0], "values")
        if len(values) >= 3:
            return values[2]
        return None

    def open_selected_item(self, _event=None):
        path = self._get_selected_path()
        if path and os.path.exists(path):
            os.startfile(path)
        elif path:
            messagebox.showwarning("Missing", "This file or folder no longer exists.")

    def open_containing_folder(self):
        path = self._get_selected_path()
        if path and os.path.exists(path):
            folder = path if os.path.isdir(path) else os.path.dirname(path)
            os.startfile(folder)
        elif path:
            messagebox.showwarning("Missing", "Cannot find the folder location.")


if __name__ == "__main__":
    root = tk.Tk()
    app = UniversalFinderApp(root)
    root.mainloop()