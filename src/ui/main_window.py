import logging
import threading
import queue
from pathlib import Path
from typing import Callable, Optional

import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from tkinter import ttk

from services.merge import merge_sources_to_pdf
from utils.files import discover_supported_files, SUPPORTED_EXTENSIONS


LOGGER = logging.getLogger(__name__)


class AppState:
    def __init__(self) -> None:
        self.is_running: bool = False
        self.worker_thread: Optional[threading.Thread] = None
        self.progress_total: int = 0
        self.progress_done: int = 0
        self.log_queue: "queue.Queue[str]" = queue.Queue()
        self.files: list[Path] = []
        self.file_labels: dict[Path, str] = {}


def run_ui() -> None:
    root = tk.Tk()
    root.title("Outils PDF")
    root.geometry("720x520")
    state = AppState()

    # Vars
    source_dir_var = tk.StringVar()
    output_name_var = tk.StringVar(value="OutilsPDF.pdf")
    recurse_var = tk.BooleanVar(value=False)
    remove_blank_var = tk.BooleanVar(value=False)
    add_label_var = tk.BooleanVar(value=False)

    # Layout
    container = ttk.Frame(root, padding=12)
    container.pack(fill=tk.BOTH, expand=True)

    # Source folder selector
    row1 = ttk.Frame(container)
    row1.pack(fill=tk.X, pady=6)
    ttk.Label(row1, text="Dossier source:").pack(side=tk.LEFT)
    source_entry = ttk.Entry(row1, textvariable=source_dir_var)
    source_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)

    def refresh_from_source() -> None:
        src = source_dir_var.get().strip()
        if not src:
            return
        try:
            files = discover_supported_files(Path(src).expanduser(), recurse=recurse_var.get())
            state.files = files
            state.file_labels = {p: p.stem for p in files}
            listbox.delete(0, tk.END)
            for p in state.files:
                display = f"{p.name} — {state.file_labels.get(p, p.stem)}"
                listbox.insert(tk.END, display)
            if state.files:
                listbox.selection_set(0)
        except Exception as exc:  # noqa: BLE001
            state.log_queue.put(f"Erreur lors du scan des fichiers: {exc}")

    def choose_dir() -> None:
        chosen = filedialog.askdirectory()
        if chosen:
            source_dir_var.set(chosen)
            refresh_from_source()

    ttk.Button(row1, text="Parcourir...", command=choose_dir).pack(side=tk.LEFT)

    # Output name
    row2 = ttk.Frame(container)
    row2.pack(fill=tk.X, pady=6)
    ttk.Label(row2, text="Nom du fichier de sortie:").pack(side=tk.LEFT)
    out_entry = ttk.Entry(row2, textvariable=output_name_var)
    out_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)

    # File ordering list (with Up/Down, Supprimer, Ajouter)
    row_files = ttk.Frame(container)
    row_files.pack(fill=tk.BOTH, expand=True, pady=(6, 0))
    listbox = tk.Listbox(row_files, selectmode=tk.SINGLE)
    listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    btns = ttk.Frame(row_files)
    btns.pack(side=tk.LEFT, fill=tk.Y, padx=(6, 0))

    def refresh_listbox_titles() -> None:
        listbox.delete(0, tk.END)
        for p in state.files:
            display = f"{p.name} — {state.file_labels.get(p, p.stem)}"
            listbox.insert(tk.END, display)

    def move_selected(delta: int) -> None:
        sel = listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        new_idx = idx + delta
        if new_idx < 0 or new_idx >= len(state.files):
            return
        state.files[idx], state.files[new_idx] = state.files[new_idx], state.files[idx]
        refresh_listbox_titles()
        listbox.selection_set(new_idx)
        listbox.activate(new_idx)

    def remove_selected() -> None:
        sel = listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        path = state.files.pop(idx)
        state.file_labels.pop(path, None)
        refresh_listbox_titles()
        if state.files:
            new_idx = min(idx, len(state.files) - 1)
            listbox.selection_set(new_idx)
            listbox.activate(new_idx)

    def add_files() -> None:
        types = [("Fichiers supportés", " ".join(f"*{ext}" for ext in SUPPORTED_EXTENSIONS))]
        chosen = filedialog.askopenfilenames(title="Ajouter des fichiers", filetypes=types)
        if not chosen:
            return
        for ch in chosen:
            p = Path(ch)
            if p.exists() and p.suffix.lower() in SUPPORTED_EXTENSIONS:
                state.files.append(p)
                if p not in state.file_labels:
                    state.file_labels[p] = p.stem
        refresh_listbox_titles()
        if state.files:
            listbox.selection_clear(0, tk.END)
            listbox.selection_set(len(state.files) - 1)
            listbox.activate(len(state.files) - 1)

    def edit_label(event=None) -> None:  # noqa: ANN001
        sel = listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        path = state.files[idx]
        current = state.file_labels.get(path, path.stem)
        new_label = simpledialog.askstring("Éditer le libellé", "Libellé (première page):", initialvalue=current, parent=root)
        if new_label is None:
            return
        new_label = new_label.strip()
        state.file_labels[path] = new_label if new_label else path.stem
        refresh_listbox_titles()
        listbox.selection_set(idx)
        listbox.activate(idx)

    ttk.Button(btns, text="Monter", command=lambda: move_selected(-1)).pack(fill=tk.X)
    ttk.Button(btns, text="Descendre", command=lambda: move_selected(1)).pack(fill=tk.X, pady=(6, 0))
    ttk.Button(btns, text="Supprimer", command=remove_selected).pack(fill=tk.X, pady=(12, 0))
    ttk.Button(btns, text="Ajouter...", command=add_files).pack(fill=tk.X, pady=(6, 0))

    listbox.bind("<Double-Button-1>", edit_label)

    # Options
    row3 = ttk.Frame(container)
    row3.pack(fill=tk.X, pady=6)
    recurse_cb = ttk.Checkbutton(row3, text="Inclure les sous-dossiers", variable=recurse_var, command=refresh_from_source)
    recurse_cb.pack(side=tk.LEFT)

    # Advanced options
    row3b = ttk.Frame(container)
    row3b.pack(fill=tk.X, pady=6)
    ttk.Checkbutton(row3b, text="Supprimer les pages blanches (heuristique)", variable=remove_blank_var).pack(side=tk.LEFT)
    ttk.Checkbutton(row3b, text="Ajouter un libellé en première page (Helvetica 16)", variable=add_label_var).pack(side=tk.LEFT, padx=(12, 0))

    # Start button
    row4 = ttk.Frame(container)
    row4.pack(fill=tk.X, pady=6)
    start_btn = ttk.Button(row4, text="Démarrer")
    start_btn.pack(side=tk.LEFT)

    # Progress bar
    progress = ttk.Progressbar(container, orient="horizontal", mode="determinate")
    progress.pack(fill=tk.X, pady=(6, 0))

    # Log area
    log_text = tk.Text(container, height=10, state=tk.DISABLED)
    log_text.pack(fill=tk.BOTH, expand=True, pady=(6, 0))

    def append_log(message: str) -> None:
        log_text.configure(state=tk.NORMAL)
        log_text.insert(tk.END, message + "\n")
        log_text.see(tk.END)
        log_text.configure(state=tk.DISABLED)

    def ui_set_running(running: bool) -> None:
        state.is_running = running
        start_btn.configure(state=tk.DISABLED if running else tk.NORMAL)
        source_entry.configure(state=tk.DISABLED if running else tk.NORMAL)
        out_entry.configure(state=tk.DISABLED if running else tk.NORMAL)
        recurse_cb.configure(state=tk.DISABLED if running else tk.NORMAL)

    def progress_callback(done: int, total: int, note: Optional[str] = None) -> None:
        state.progress_done = done
        state.progress_total = total
        progress.configure(maximum=max(total, 1))
        progress.configure(value=done)
        if note:
            state.log_queue.put(note)

    def worker() -> None:
        try:
            source_dir = Path(source_dir_var.get()).expanduser()
            output_name = output_name_var.get().strip() or "collage.pdf"
            if not output_name.lower().endswith(".pdf"):
                output_name += ".pdf"

            if not source_dir.exists() or not source_dir.is_dir():
                raise ValueError("Veuillez choisir un dossier source valide.")

            files = list(state.files)
            if not files:
                raise ValueError("Aucun fichier supporté trouvé dans le dossier sélectionné.")

            output_path = (source_dir / output_name).resolve()

            def log_cb(msg: str) -> None:
                state.log_queue.put(msg)

            merge_sources_to_pdf(
                files=files,
                output_path=output_path,
                on_progress=progress_callback,
                on_log=log_cb,
                remove_blank_pages=remove_blank_var.get(),
                add_first_page_label=add_label_var.get(),
                file_to_label=state.file_labels,
            )

            state.log_queue.put(f"Terminé. Écrit : {output_path}")
        except Exception as exc:  # noqa: BLE001
            LOGGER.exception("Échec du traitement")
            state.log_queue.put(f"Erreur : {exc}")
        finally:
            root.after(0, lambda: ui_set_running(False))

    def on_start() -> None:
        if state.is_running:
            return
        # reset UI
        progress.configure(maximum=1, value=0)
        log_text.configure(state=tk.NORMAL)
        log_text.delete("1.0", tk.END)
        log_text.configure(state=tk.DISABLED)
        ui_set_running(True)
        state.worker_thread = threading.Thread(target=worker, daemon=True)
        state.worker_thread.start()

    start_btn.configure(command=on_start)

    def pump_logs() -> None:
        try:
            while True:
                msg = state.log_queue.get_nowait()
                append_log(msg)
        except queue.Empty:
            pass
        finally:
            root.after(100, pump_logs)

    root.after(100, pump_logs)
    root.mainloop()


