"""Tkinter desktop interface for the Dental Clinic Management System."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from . import __version__
from .config import load_config
from .db import Database, DatabaseOperationError
from .tables import TABLES, TableSpec, ValidationError, as_form_text, clean

# Colour palette kept from the original coursework interface.
SIDEBAR_BG = "#EAF4FF"
ACCENT = "#0B76C9"
ACCENT_DARK = "#0B5FA5"
LIGHT_BLUE = "#A3D2FF"
DANGER = "#FF6B6B"
EXIT_RED = "#F97D7D"
FONT = "Arial"

SIDEBAR_TABLES = ("Dentist", "Patient", "Staff", "Appointment", "Treatment")


class DentalApp(tk.Tk):
    def __init__(self, db: Database):
        super().__init__()
        self.db = db
        self.current: TableSpec | None = None
        self.tree: ttk.Treeview | None = None
        self.search_var = tk.StringVar()

        self.title("Dental Clinic Management System")
        self.geometry("1100x650")
        self.minsize(900, 560)
        self.configure(bg="white")
        self._configure_style()

        self.sidebar = tk.Frame(self, bg=SIDEBAR_BG, width=260)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.main = tk.Frame(self, bg="white")
        self.main.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._build_sidebar()
        self._build_header()
        self.content = tk.Frame(self.main, bg="white")
        self.content.pack(fill=tk.BOTH, expand=True)
        self._build_status_bar()

        self.show_welcome()

    # -- layout -------------------------------------------------------------
    def _configure_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=26, font=(FONT, 10))
        style.configure("Treeview.Heading", font=(FONT, 10, "bold"))
        style.map("Treeview", background=[("selected", ACCENT)])

    def _build_sidebar(self) -> None:
        tk.Label(self.sidebar, text="Dental Clinic", font=(FONT, 20, "bold"),
                 bg=SIDEBAR_BG, fg=ACCENT_DARK, pady=20).pack()
        tk.Label(self.sidebar, text="Management System\n", font=(FONT, 10),
                 bg=SIDEBAR_BG, fg=ACCENT_DARK).pack(pady=(0, 10))
        for name in SIDEBAR_TABLES:
            tk.Button(self.sidebar, text=name, width=22, font=(FONT, 12), pady=8,
                      bg=ACCENT, fg="white", activebackground=ACCENT_DARK,
                      activeforeground="white", bd=2, relief=tk.RAISED,
                      command=lambda n=name: self.show_table(n)).pack(pady=6, padx=12)
        tk.Label(self.sidebar, text="", bg=SIDEBAR_BG).pack(pady=6)
        tk.Button(self.sidebar, text="Home", width=22, command=self.show_welcome,
                  bg="#95BFEA", fg="black").pack(pady=4)
        tk.Button(self.sidebar, text="About", width=22, command=self.show_about,
                  bg="#95BFEA", fg="black").pack(pady=4)
        tk.Button(self.sidebar, text="Exit", width=22, command=self.on_close,
                  bg=EXIT_RED, fg="white").pack(pady=6)

    def _build_header(self) -> None:
        top = tk.Frame(self.main, bg="white")
        top.pack(fill=tk.X, pady=10, padx=12)
        self.title_label = tk.Label(top, text="", font=(FONT, 18, "bold"),
                                    bg="white", fg=ACCENT_DARK)
        self.title_label.pack(side=tk.LEFT, padx=(6, 0))

        search = tk.Frame(top, bg="white")
        search.pack(side=tk.RIGHT, padx=8)
        entry = tk.Entry(search, textvariable=self.search_var, width=22, font=(FONT, 11))
        entry.pack(side=tk.LEFT, padx=6)
        entry.bind("<Return>", lambda _event: self.search())
        tk.Button(search, text="Search", command=self.search, bg=LIGHT_BLUE).pack(side=tk.LEFT)
        tk.Button(search, text="Clear", command=self.clear_search, bg="#E3EEF9").pack(
            side=tk.LEFT, padx=(6, 0))

    def _build_status_bar(self) -> None:
        cfg = self.db.config
        self.status = tk.Label(
            self.main, anchor="w", bg="#F2F6FA", fg="#4A5A6A", font=(FONT, 9), padx=10,
            text=f"Connected to MySQL database '{cfg.database}' on {cfg.host}:{cfg.port} "
                 f"as {cfg.user}",
        )
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

    def _clear_content(self) -> None:
        for widget in self.content.winfo_children():
            widget.destroy()
        self.tree = None

    # -- screens ------------------------------------------------------------
    def show_welcome(self) -> None:
        self.current = None
        self.search_var.set("")
        self._clear_content()
        self.title_label.config(text="Dental Clinic Management System")

        body = tk.Frame(self.content, bg="white", padx=20, pady=20)
        body.pack(fill=tk.BOTH, expand=True)
        tk.Label(body, text="Hello Doctor!", font=(FONT, 20, "bold"),
                 bg="white", fg=ACCENT_DARK).pack(pady=8)

        try:
            counts = self.db.dashboard_counts()
        except DatabaseOperationError as exc:
            messagebox.showerror("Database error", str(exc), parent=self)
            return

        cards = tk.Frame(body, bg="white")
        cards.pack(pady=16)
        for label, key in (("Patients", "Patients"), ("Dentists", "Dentists"),
                           ("Pending appointments", "Pending"), ("Treatments", "Treatments")):
            card = tk.Frame(cards, bg=SIDEBAR_BG, padx=24, pady=14)
            card.pack(side=tk.LEFT, padx=10)
            tk.Label(card, text=str(counts[key]), font=(FONT, 22, "bold"),
                     bg=SIDEBAR_BG, fg=ACCENT_DARK).pack()
            tk.Label(card, text=label, font=(FONT, 10), bg=SIDEBAR_BG, fg="#33475B").pack()

        actions = tk.Frame(body, bg="white")
        actions.pack(pady=12)
        for text, table in (("Show Dentists", "Dentist"), ("Show Patients", "Patient"),
                            ("Show Appointments", "Appointment")):
            tk.Button(actions, text=text, width=18, bg=ACCENT, fg="white",
                      command=lambda t=table: self.show_table(t)).pack(side=tk.LEFT, padx=8)

    def show_about(self) -> None:
        messagebox.showinfo(
            "About",
            f"Dental Clinic Management System v{__version__}\n\n"
            "Python / Tkinter desktop client for a MySQL database.\n"
            f"Database: {self.db.config.database}",
            parent=self,
        )

    def show_table(self, name: str, search: str | None = None,
                   select_id: int | None = None) -> None:
        spec = TABLES[name]
        if search is None:
            self.search_var.set("")
        try:
            rows = self.db.list_rows(spec, search)
        except DatabaseOperationError as exc:
            messagebox.showerror("Database error", str(exc), parent=self)
            return

        self.current = spec
        self._clear_content()
        self.title_label.config(text=f"{name} Records")

        controls = tk.Frame(self.content, bg="white")
        controls.pack(fill=tk.X, padx=12, pady=(4, 4))
        tk.Button(controls, text="Add", command=self.add_record, bg="#37A6FF",
                  fg="white", width=8).pack(side=tk.LEFT, padx=(0, 6))
        tk.Button(controls, text="Edit", command=self.edit_selected, bg=ACCENT,
                  fg="white", width=8).pack(side=tk.LEFT, padx=6)
        tk.Button(controls, text="Delete", command=self.delete_selected, bg=DANGER,
                  fg="white", width=8).pack(side=tk.LEFT, padx=6)
        tk.Button(controls, text="Refresh", width=8, bg=LIGHT_BLUE,
                  command=lambda: self.show_table(name, search or None)).pack(
            side=tk.LEFT, padx=6)
        summary = f"{len(rows)} record{'s' if len(rows) != 1 else ''}"
        if search:
            summary += f" matching '{search}'"
        tk.Label(controls, text=summary, bg="white", font=(FONT, 11)).pack(side=tk.RIGHT)

        frame = tk.Frame(self.content, bg="white")
        frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)
        columns = [column for column, _ in spec.list_columns]
        tree = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")
        vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        tree.pack(fill=tk.BOTH, expand=True)
        for column, heading in spec.list_columns:
            tree.heading(column, text=heading)
            if column == spec.primary_key:
                tree.column(column, width=60, minwidth=50, stretch=False, anchor="center")
            else:
                tree.column(column, width=110, minwidth=80, anchor="center")
        tree.tag_configure("odd", background="#F5F9FD")

        for index, row in enumerate(rows):
            tree.insert("", tk.END, iid=str(row[spec.primary_key]),
                        values=[as_form_text(row[column]) for column in columns],
                        tags=("odd",) if index % 2 else ())
        tree.bind("<Double-1>", lambda _event: self.edit_selected())
        tree.bind("<Delete>", lambda _event: self.delete_selected())
        self.tree = tree

        if select_id is not None and tree.exists(str(select_id)):
            tree.selection_set(str(select_id))
            tree.see(str(select_id))

    # -- actions ------------------------------------------------------------
    def search(self) -> None:
        term = self.search_var.get().strip()
        if self.current is None:
            messagebox.showinfo("Search", "Open a table from the sidebar first.", parent=self)
            return
        self.show_table(self.current.name, term or None)

    def clear_search(self) -> None:
        self.search_var.set("")
        if self.current is not None:
            self.show_table(self.current.name)

    def _selected_id(self) -> int | None:
        if self.tree is None or self.current is None:
            messagebox.showwarning("No table", "Open a table from the sidebar first.", parent=self)
            return None
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No selection", "Select a row first.", parent=self)
            return None
        return int(selection[0])

    def add_record(self) -> None:
        if self.current is not None:
            RecordForm(self, self.current)

    def edit_selected(self) -> None:
        record_id = self._selected_id()
        if record_id is None:
            return
        try:
            row = self.db.get_row(self.current, record_id)
        except DatabaseOperationError as exc:
            messagebox.showerror("Database error", str(exc), parent=self)
            return
        if row is None:
            messagebox.showwarning("Not found", "That record no longer exists.", parent=self)
            self.show_table(self.current.name)
            return
        RecordForm(self, self.current, record_id, row)

    def delete_selected(self) -> None:
        record_id = self._selected_id()
        if record_id is None:
            return
        spec = self.current
        if not messagebox.askyesno(
            "Confirm delete", f"Delete {spec.name} #{record_id}? This cannot be undone.",
            parent=self,
        ):
            return
        try:
            self.db.delete(spec, record_id)
        except DatabaseOperationError as exc:
            messagebox.showerror("Cannot delete", str(exc), parent=self)
            return
        self.show_table(spec.name, self.search_var.get().strip() or None)

    def on_close(self) -> None:
        self.db.close()
        self.destroy()


class RecordForm(tk.Toplevel):
    """Modal add / edit form generated from a TableSpec."""

    def __init__(self, app: DentalApp, spec: TableSpec, record_id: int | None = None,
                 row: dict | None = None):
        super().__init__(app)
        self.app = app
        self.spec = spec
        self.record_id = record_id
        self.inputs: dict[str, tk.Widget] = {}
        self.lookup_ids: dict[str, dict[str, int]] = {}

        action = "Edit" if record_id is not None else "Add"
        self.title(f"{action} {spec.name}" + (f" #{record_id}" if record_id else ""))
        self.configure(padx=16, pady=12)
        self.resizable(False, False)
        self.transient(app)

        try:
            self._build(row or {})
        except DatabaseOperationError as exc:
            self.destroy()
            messagebox.showerror("Database error", str(exc), parent=app)
            return
        self.grab_set()

    def _build(self, row: dict) -> None:
        for index, field in enumerate(self.spec.fields):
            tk.Label(self, text=field.label, font=(FONT, 11)).grid(
                row=index, column=0, sticky="w", pady=6, padx=(0, 12))
            current = row.get(field.column)
            if field.kind == "enum":
                widget = ttk.Combobox(self, values=field.choices, state="readonly",
                                      width=40, font=(FONT, 11))
                widget.set(as_form_text(current) if current is not None else field.choices[0])
            elif field.kind == "lookup":
                options = self.app.db.lookup(field.lookup)
                labels = {f"{label}  [#{key}]": key for key, label in options}
                self.lookup_ids[field.column] = labels
                widget = ttk.Combobox(self, values=list(labels), state="readonly",
                                      width=40, font=(FONT, 11))
                for label, key in labels.items():
                    if key == current:
                        widget.set(label)
            else:
                widget = tk.Entry(self, width=42, font=(FONT, 11))
                widget.insert(0, as_form_text(current))
            widget.grid(row=index, column=1, pady=6, sticky="w")
            if field.hint:
                tk.Label(self, text=field.hint, fg="#6B7B8C", font=(FONT, 9)).grid(
                    row=index, column=2, sticky="w", padx=(6, 0))
            self.inputs[field.column] = widget

        buttons = tk.Frame(self)
        buttons.grid(row=len(self.spec.fields), column=0, columnspan=3, pady=(12, 0))
        tk.Button(buttons, text="Save", width=10, bg="#37A6FF", fg="white",
                  command=self._save).pack(side=tk.LEFT, padx=6)
        tk.Button(buttons, text="Cancel", width=10, command=self.destroy).pack(
            side=tk.LEFT, padx=6)
        self.bind("<Return>", lambda _event: self._save())
        self.bind("<Escape>", lambda _event: self.destroy())
        first = self.inputs[self.spec.fields[0].column]
        first.focus_set()

    def _raw_values(self) -> dict[str, str]:
        raw = {}
        for column, widget in self.inputs.items():
            text = widget.get()
            if column in self.lookup_ids:
                key = self.lookup_ids[column].get(text)
                text = "" if key is None else str(key)
            raw[column] = text
        return raw

    def _save(self) -> None:
        try:
            values = clean(self.spec, self._raw_values())
        except ValidationError as exc:
            messagebox.showwarning("Please check the form", str(exc), parent=self)
            return
        try:
            if self.record_id is None:
                record_id = self.app.db.insert(self.spec, values)
            else:
                self.app.db.update(self.spec, self.record_id, values)
                record_id = self.record_id
        except DatabaseOperationError as exc:
            messagebox.showerror("Could not save", str(exc), parent=self)
            return
        self.destroy()
        self.app.show_table(self.spec.name, select_id=record_id)


def main() -> int:
    try:
        config = load_config()
        db = Database(config)
        db.connect()
    except (DatabaseOperationError, ValueError) as exc:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Database connection failed",
            f"{exc}\n\nCheck the settings in your .env file (see .env.example) "
            "and make sure the MySQL server is running.",
        )
        root.destroy()
        return 1

    app = DentalApp(db)
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
    return 0
