
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

import mysql.connector
from tkinter import messagebox

def connect_db():
    try:
        db = mysql.connector.connect(
            host="localhost",
            user="root",  
            password="",  
            database="DentalClinic4"
        )
        return db
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"Connection failed: {err}")
        return None

dentists = [
    {"DID": 200, "FullName": "Dr. Nabil Ahmed", "Specialty": "Orthodontist", "Rank": "Senior"},
    {"DID": 201, "FullName": "Dr. Layan Saeed", "Specialty": "Pediatric Dentist", "Rank": "Junior"},
    {"DID": 202, "FullName": "Dr. Rawan Sulaiman", "Specialty": "Endodontist", "Rank": "Senior"},
]

patients = [
    {"PID": 10, "FullName": "Huda Salem", "Phone": "0555543211", "Address": "Riyadh"},
    {"PID": 11, "FullName": "Sara Ali", "Phone": "0587654321", "Address": "Jeddah"},
    {"PID": 12, "FullName": "Maha Saad", "Phone": "0501239876", "Address": "Dammam"},
]

staff = [
    {"StaffID": 1, "Name": "Nasser Ali", "Position": "Manager", "Gender": "Male"},
    {"StaffID": 2, "Name": "Layla Ahmed", "Position": "Nurse", "Gender": "Female"},
    {"StaffID": 3, "Name": "Raghad Saleh", "Position": "Receptionist", "Gender": "Female"},
]

treatments = [
    {"TreatmentID": 1, "Name": "Teeth Scaling", "Duration": 30},
    {"TreatmentID": 2, "Name": "Filling", "Duration": 45},
    {"TreatmentID": 3, "Name": "Root Canal", "Duration": 90},
]

appointments = [
    {"AppointmentID": 500, "DID": 200, "PID": 10, "RecepID": 100, "Time": "10:00", "Date": "2024-11-01", "State": "Done"},
    {"AppointmentID": 501, "DID": 201, "PID": 11, "RecepID": 101, "Time": "12:00", "Date": "2024-11-02", "State": "Pending"},
]

# mapping names to datasets and column definitions
TABLES = {
    "Dentist": {
        "data": dentists,
        "cols": [("DID","DID"), ("FullName","FullName"), ("Specialty","Specialty"), ("Rank","Rank")]
    },
    "Patient": {
        "data": patients,
        "cols": [("PID","PID"), ("FullName","FullName"), ("Phone","Phone"), ("Address","Address")]
    },
    "Staff": {
        "data": staff,
        "cols": [("StaffID","StaffID"), ("Name","Name"), ("Position","Position"), ("Gender","Gender")]
    },
    "Treatment": {
        "data": treatments,
        "cols": [("TreatmentID","TreatmentID"), ("Name","Name"), ("Duration","Duration")]
    },
    "Appointment": {
        "data": appointments,
        "cols": [("AppointmentID","AppointmentID"), ("DID","DID"), ("PID","PID"), ("Time","Time"), ("Date","Date"), ("State","State")]
    },
}

# ---------------------------
# Helper functions (data ops)
# ---------------------------
def get_next_id(table_name, id_field):
    """Return a new ID for the table by max+1 (simple in-memory logic)."""
    data = TABLES[table_name]["data"]
    if not data:
        return 1
    try:
        current_max = max(int(item[id_field]) for item in data)
    except Exception:
        current_max = len(data)
    return current_max + 1

def add_record(table_name, record):
    """Add record dict to the in-memory table."""
    TABLES[table_name]["data"].append(record)

def delete_record_by_key(table_name, key_field, key_value):
    """Delete record from table where key_field == key_value."""
    data = TABLES[table_name]["data"]
    for i, row in enumerate(data):
        if str(row.get(key_field)) == str(key_value):
            del data[i]
            return True
    return False

# ---------------------------
# GUI Implementation
# ---------------------------
class DentalApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Dental Clinic Management System")
        self.geometry("1100x650")
        self.configure(bg="#F7FBFF")  # very light blue-white

        # fonts / style
        self.style = ttk.Style(self)
        # default theme might vary by platform; set some look
        try:
            self.style.theme_use("clam")
        except Exception:
            pass

        # create layout: sidebar + main area
        self.sidebar = tk.Frame(self, bg="#EAF4FF", width=260)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)

        self.main = tk.Frame(self, bg="white")
        self.main.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.current_table = None
        self.tree = None

        self._build_sidebar()
        self._build_header()

        # show welcome / default screen
        self.show_welcome()

    def _build_sidebar(self):
        """Create sidebar buttons for each table."""
        header = tk.Label(self.sidebar, text="Dental Clinic", font=("Arial", 20, "bold"),
                          bg="#EAF4FF", fg="#0B5FA5", pady=20)
        header.pack()

        desc = tk.Label(self.sidebar, text="Management System\n",
                        bg="#EAF4FF", fg="#0B5FA5", font=("Arial", 10), justify=tk.CENTER)
        desc.pack(pady=(0,10))

        # Buttons for tables
        for tbl in ["Dentist","Patient","Staff","Appointment","Treatment"]:
            btn = tk.Button(self.sidebar, text=tbl, width=22,
                            command=lambda t=tbl: self.show_table(t),
                            bg="#0B76C9", fg="white", bd=2, relief=tk.RAISED,
                            font=("Arial", 12), pady=8)
            btn.pack(pady=6)

        # Utility buttons
        tk.Label(self.sidebar, text="", bg="#EAF4FF").pack(pady=6)
        tk.Button(self.sidebar, text="About", width=22, command=self.show_about,
                  bg="#95BFEA", fg="black").pack(pady=4)
        tk.Button(self.sidebar, text="Exit", width=22, command=self.quit,
                  bg="#F97D7D", fg="white").pack(pady=6)

    def _build_header(self):
        """Top header area in main frame."""
        top = tk.Frame(self.main, bg="white")
        top.pack(fill=tk.X, pady=10, padx=12)

        self.title_label = tk.Label(top, text="Welcome to Dental Clinic",
                                    font=("Arial", 18, "bold"), bg="white", fg="#0B5FA5")
        self.title_label.pack(side=tk.LEFT, padx=(6,0))

        # search box on the right
        search_frame = tk.Frame(top, bg="white")
        search_frame.pack(side=tk.RIGHT, padx=8)
        self.search_var = tk.StringVar()
        tk.Entry(search_frame, textvariable=self.search_var, width=28, font=("Arial", 11)).pack(side=tk.LEFT, padx=6)
        tk.Button(search_frame, text="Search", command=self.search_table, bg="#A3D2FF").pack(side=tk.LEFT)

    def clear_main(self):
        """Remove all widgets from the main content area except header (we'll rebuild inner)."""
        for widget in self.main.winfo_children():
            # keep header (first child)
            widget.destroy()
        self._build_header()

    def show_welcome(self):
        """Display welcome / info screen."""
        self.clear_main()
        self.title_label.config(text="Dental Clinic Management System")
        content = tk.Frame(self.main, bg="white", padx=20, pady=20)
        content.pack(fill=tk.BOTH, expand=True)

        tk.Label(content, text=" Hello Doctor !", font=("Arial", 20, "bold"), bg="white", fg="#0B5FA5").pack(pady=8)
        tk.Label(content, text="",
                 bg="white", font=("Arial", 12), wraplength=700, justify=tk.LEFT).pack(pady=10)

        # quick action buttons
        actions = tk.Frame(content, bg="white")
        actions.pack(pady=12)
        tk.Button(actions, text="Show Dentists", width=18, command=lambda: self.show_table("Dentist"),
                  bg="#0B76C9", fg="white").pack(side=tk.LEFT, padx=8)
        tk.Button(actions, text="Show Patients", width=18, command=lambda: self.show_table("Patient"),
                  bg="#0B76C9", fg="white").pack(side=tk.LEFT, padx=8)
        tk.Button(actions, text="Show Appointments", width=18, command=lambda: self.show_table("Appointment"),
                  bg="#0B76C9", fg="white").pack(side=tk.LEFT, padx=8)

    def show_about(self):
        messagebox.showinfo("About", "Dental Clinic Management System\n")

    def show_table(self, table_name):
        """Display a selected table inside a Treeview with controls."""
        self.current_table = table_name
        self.clear_main()
        self.title_label.config(text=f"{table_name} Data")

        # top controls
        controls = tk.Frame(self.main, bg="white")
        controls.pack(fill=tk.X, padx=12, pady=(8,4))

        tk.Button(controls, text="Add", command=self.add_record_dialog, bg="#37A6FF", fg="white").pack(side=tk.LEFT, padx=6)
        tk.Button(controls, text="Delete Selected", command=self.delete_selected, bg="#FF6B6B", fg="white").pack(side=tk.LEFT)
        tk.Button(controls, text="Refresh", command=lambda: self.show_table(table_name), bg="#A3D2FF").pack(side=tk.LEFT, padx=6)
        tk.Label(controls, text=f"Table: {table_name}", bg="white", font=("Arial", 11)).pack(side=tk.RIGHT)

        # data area
        data_frame = tk.Frame(self.main, bg="white")
        data_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

        cols = [c[0] for c in TABLES[table_name]["cols"]]
        self.tree = ttk.Treeview(data_frame, columns=cols, show="headings", selectmode="browse")
        vsb = ttk.Scrollbar(data_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(data_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree.pack(fill=tk.BOTH, expand=True)

        # headings
        for col in cols:
            self.tree.heading(col, text=col)
            # set a reasonable width
            self.tree.column(col, width=120, anchor="center")

        # insert data
        rows = TABLES[table_name]["data"]
        for row in rows:
            values = [row.get(c[1], "") for c in TABLES[table_name]["cols"]]
            self.tree.insert("", tk.END, values=values)

        # double click to view details
        self.tree.bind("<Double-1>", self.on_row_double)

    def on_row_double(self, event):
        """Show details of double-clicked row."""
        item = self.tree.selection()
        if not item:
            return
        values = self.tree.item(item, "values")
        cols = [c[0] for c in TABLES[self.current_table]["cols"]]
        details = "\n".join(f"{col}: {val}" for col, val in zip(cols, values))
        messagebox.showinfo(f"{self.current_table} Details", details)

    def add_record_dialog(self):
        """Open a simple dialog to add a record to the current table."""
        if not self.current_table:
            messagebox.showwarning("No Table", "Please select a table from the sidebar first.")
            return

        table = self.current_table
        cols = TABLES[table]["cols"]

        # Build a Toplevel input form
        form = tk.Toplevel(self)
        form.title(f"Add new {table}")
        form.geometry("420x{}+200+200".format(70 + 40*len(cols)))
        form.transient(self)  # keep on top

        entries = {}
        for i, (colname, key) in enumerate(cols):
            # For ID field we will auto-generate and show but disable editing
            lbl = tk.Label(form, text=colname, font=("Arial", 11))
            lbl.grid(row=i, column=0, padx=12, pady=6, sticky="w")
            ent = tk.Entry(form, width=34, font=("Arial", 11))
            ent.grid(row=i, column=1, padx=6, pady=6)
            entries[key] = ent

        # Pre-fill ID field(s) if they look like an id
        id_field = cols[0][1]
        next_id = get_next_id(table, id_field)
        entries[id_field].insert(0, str(next_id))
        entries[id_field].config(state="disabled")

        def submit():
            record = {}
            for key, ent in entries.items():
                val = ent.get().strip()
                # if the entry was disabled (ID), take its value anyway
                record[key] = val
            # Convert numeric fields where appropriate (best-effort)
            # Attempt to keep same types as sample data
            for k in record:
                if record[k].isdigit():
                    record[k] = int(record[k])
            add_record(table, record)
            messagebox.showinfo("Added", f"New record added to {table}.")
            form.destroy()
            self.show_table(table)

        submit_btn = tk.Button(form, text="Add", command=submit, bg="#37A6FF", fg="white")
        submit_btn.grid(row=len(cols), column=0, columnspan=2, pady=10)

    def delete_selected(self):
        """Delete the selected row from current table."""
        if not self.tree:
            messagebox.showwarning("No Table", "Please open a table first.")
            return
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No selection", "Please select a row to delete.")
            return
        values = self.tree.item(sel, "values")
        key_field = TABLES[self.current_table]["cols"][0][1]  # first column is key
        key_value = values[0]
        confirm = messagebox.askyesno("Confirm Delete", f"Delete {self.current_table} with {key_field} = {key_value}?")
        if not confirm:
            return
        deleted = delete_record_by_key(self.current_table, key_field, key_value)
        if deleted:
            messagebox.showinfo("Deleted", "Record deleted.")
            self.show_table(self.current_table)
        else:
            messagebox.showerror("Error", "Could not delete the record.")

    def search_table(self):
        """Search current table for the search term in any column, show matches."""
        term = self.search_var.get().strip()
        if not term:
            messagebox.showinfo("Search", "Enter search text in the box and press Search.")
            return
        if not self.current_table:
            messagebox.showwarning("No Table", "Open a table first to search within it.")
            return

        rows = TABLES[self.current_table]["data"]
        cols = [c[1] for c in TABLES[self.current_table]["cols"]]
        # case-insensitive search across all columns
        matches = []
        for row in rows:
            if any(term.lower() in str(row.get(c, "")).lower() for c in cols):
                matches.append(row)

        if not matches:
            messagebox.showinfo("No Results", f"No results found for '{term}' in {self.current_table}.")
            return

        # show matches in a new window
        win = tk.Toplevel(self)
        win.title(f"Search results for '{term}' in {self.current_table}")
        win.geometry("800x400")
        tree = ttk.Treeview(win, columns=[c[0] for c in TABLES[self.current_table]["cols"]], show="headings")
        tree.pack(fill=tk.BOTH, expand=True)
        for col in TABLES[self.current_table]["cols"]:
            tree.heading(col[0], text=col[0])
            tree.column(col[0], width=130, anchor="center")
        for r in matches:
            values = [r.get(c[1], "") for c in TABLES[self.current_table]["cols"]]
            tree.insert("", tk.END, values=values)

# ---------------------------
# Run the application
# ---------------------------
if __name__ == "__main__":
    app = DentalApp()
    app.mainloop()
