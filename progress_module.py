"""
Progress Tracking Module
Team Member: Aditya Mastwal
Responsibilities: Treatment progress tracking, session notes, patient progress reports
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import execute_query, execute_update
from ui_styles import COLORS, create_section_header, create_form_frame, create_data_frame

class ProgressTab(ttk.Frame):
    def __init__(self, container):
        super().__init__(container)
        container.add(self, text="📈 Progress")
        self.build_ui()
        
    def build_ui(self):
        """Build the progress tracking interface"""
        # Main container
        main_container = tk.Frame(self, bg=COLORS['background'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Section header
        create_section_header(main_container, "📈 Treatment Progress Tracking")
        
        # Search and filter section
        self.create_search_section(main_container)
        
        # Progress note form
        self.create_progress_form(main_container)
        
        # Progress notes list
        self.create_progress_list(main_container)
        
        # Load initial data
        self.refresh_progress_notes()
        
    def create_search_section(self, parent):
        """Create search and filter controls"""
        search_frame = create_form_frame(parent, "🔍 Search & Filter Progress Notes")
        search_frame.pack(fill='x', pady=(0, 15))
        
        controls_frame = tk.Frame(search_frame, bg=COLORS['white'])
        controls_frame.pack(fill='x', pady=10)
        
        # Search by patient name
        tk.Label(controls_frame, text="Patient:", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(controls_frame, 
                               textvariable=self.search_var,
                               font=('Segoe UI', 11), 
                               width=25, 
                               relief='solid', bd=1)
        search_entry.pack(side='left', padx=(0, 15))
        
        # Date range filter
        tk.Label(controls_frame, text="Date From:", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.date_from_var = tk.StringVar()
        date_from_entry = tk.Entry(controls_frame, 
                                  textvariable=self.date_from_var,
                                  font=('Segoe UI', 11), 
                                  width=12, 
                                  relief='solid', bd=1)
        date_from_entry.pack(side='left', padx=(0, 15))
        
        tk.Label(controls_frame, text="To:", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.date_to_var = tk.StringVar()
        date_to_entry = tk.Entry(controls_frame, 
                                textvariable=self.date_to_var,
                                font=('Segoe UI', 11), 
                                width=12, 
                                relief='solid', bd=1)
        date_to_entry.pack(side='left', padx=(0, 15))
        
        # Search button
        search_btn = tk.Button(controls_frame, 
                              text="🔍 Search",
                              font=('Segoe UI', 11, 'bold'),
                              bg=COLORS['secondary'], fg='white',
                              relief='flat', padx=15,
                              command=self.search_progress_notes)
        search_btn.pack(side='left', padx=(0, 10))
        
        # Show all button
        show_all_btn = tk.Button(controls_frame, 
                                text="📋 Show All",
                                font=('Segoe UI', 11),
                                bg=COLORS['primary'], fg='white',
                                relief='flat', padx=15,
                                command=self.show_all_progress)
        show_all_btn.pack(side='left')
        
    def create_progress_form(self, parent):
        """Create progress note form"""
        form_frame = create_form_frame(parent, "📝 Add Progress Note")
        form_frame.pack(fill='x', pady=(0, 15))
        
        fields_frame = tk.Frame(form_frame, bg=COLORS['white'])
        fields_frame.pack(fill='x', pady=10)
        
        self.form_entries = {}
        
        # Row 1: Patient ID, Patient Name, Session Date
        row1_frame = tk.Frame(fields_frame, bg=COLORS['white'])
        row1_frame.pack(fill='x', pady=(0, 10))
        
        # Patient ID with lookup
        tk.Label(row1_frame, text="Patient ID:*", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white'], fg=COLORS['danger']).grid(row=0, column=0, padx=(0, 10), sticky='e')
        
        patient_frame = tk.Frame(row1_frame, bg=COLORS['white'])
        patient_frame.grid(row=0, column=1, padx=(0, 20), sticky='w')
        
        self.form_entries['patient_id'] = tk.Entry(patient_frame, 
                                                  font=('Segoe UI', 11), 
                                                  width=8, 
                                                  relief='solid', bd=1)
        self.form_entries['patient_id'].pack(side='left', padx=(0, 5))
        
        lookup_btn = tk.Button(patient_frame, text="🔍", 
                              font=('Segoe UI', 9),
                              bg=COLORS['secondary'], fg='white',
                              relief='flat', width=3,
                              command=self.lookup_patient)
        lookup_btn.pack(side='left')
        
        # Patient name (readonly)
        tk.Label(row1_frame, text="Patient Name:", 
                font=('Segoe UI', 11), 
                bg=COLORS['white']).grid(row=0, column=2, padx=(0, 10), sticky='e')
        
        self.patient_name_var = tk.StringVar()
        patient_name_entry = tk.Entry(row1_frame, 
                                     textvariable=self.patient_name_var,
                                     font=('Segoe UI', 11), 
                                     width=20, 
                                     state='readonly',
                                     relief='solid', bd=1)
        patient_name_entry.grid(row=0, column=3, padx=(0, 20))
        
        # Session date
        tk.Label(row1_frame, text="Session Date:*", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white'], fg=COLORS['danger']).grid(row=0, column=4, padx=(0, 10), sticky='e')
        
        self.form_entries['session_date'] = tk.Entry(row1_frame, 
                                                    font=('Segoe UI', 11), 
                                                    width=12, 
                                                    relief='solid', bd=1)
        self.form_entries['session_date'].grid(row=0, column=5, padx=(0, 20))
        
        # Set today's date by default
        today = datetime.now().strftime("%Y-%m-%d")
        self.form_entries['session_date'].insert(0, today)
        
        # Row 2: Therapy Type, Rating
        row2_frame = tk.Frame(fields_frame, bg=COLORS['white'])
        row2_frame.pack(fill='x', pady=(0, 10))
        
        # Therapy type
        tk.Label(row2_frame, text="Therapy Type:", 
                font=('Segoe UI', 11), 
                bg=COLORS['white']).grid(row=0, column=0, padx=(0, 10), sticky='e')
        
        self.therapy_var = tk.StringVar()
        therapy_combo = ttk.Combobox(row2_frame, 
                                    textvariable=self.therapy_var,
                                    values=["Abhyanga", "Shirodhara", "Panchakarma", 
                                           "Kizhi", "Njavarakizhi", "Pizhichil", "Other"],
                                    width=15)
        therapy_combo.grid(row=0, column=1, padx=(0, 20))
        self.form_entries['therapy'] = therapy_combo
        
        # Progress rating
        tk.Label(row2_frame, text="Progress Rating:", 
                font=('Segoe UI', 11), 
                bg=COLORS['white']).grid(row=0, column=2, padx=(0, 10), sticky='e')
        
        self.rating_var = tk.StringVar()
        rating_combo = ttk.Combobox(row2_frame, 
                                   textvariable=self.rating_var,
                                   values=["1 - Poor", "2 - Fair", "3 - Good", "4 - Very Good", "5 - Excellent"],
                                   width=15)
        rating_combo.grid(row=0, column=3, padx=(0, 20))
        self.form_entries['rating'] = rating_combo
        
        # Created by
        tk.Label(row2_frame, text="Created By:", 
                font=('Segoe UI', 11), 
                bg=COLORS['white']).grid(row=0, column=4, padx=(0, 10), sticky='e')
        
        self.form_entries['created_by'] = tk.Entry(row2_frame, 
                                                  font=('Segoe UI', 11), 
                                                  width=15, 
                                                  relief='solid', bd=1)
        self.form_entries['created_by'].grid(row=0, column=5, padx=(0, 20))
        
        # Progress note (full width)
        note_frame = tk.Frame(fields_frame, bg=COLORS['white'])
        note_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(note_frame, text="Progress Note:*", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white'], fg=COLORS['danger']).pack(anchor='w', pady=(0, 5))
        
        # Text area for progress note
        text_frame = tk.Frame(note_frame, bg=COLORS['white'])
        text_frame.pack(fill='x')
        
        self.progress_text = tk.Text(text_frame, 
                                    font=('Segoe UI', 11), 
                                    height=4, 
                                    relief='solid', bd=1,
                                    wrap='word')
        text_scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=self.progress_text.yview)
        self.progress_text.configure(yscrollcommand=text_scrollbar.set)
        
        self.progress_text.pack(side="left", fill="both", expand=True)
        text_scrollbar.pack(side="right", fill="y")
        
        # Form buttons
        self.create_progress_buttons(fields_frame)
        
    def create_progress_buttons(self, parent):
        """Create progress form buttons"""
        button_frame = tk.Frame(parent, bg=COLORS['white'])
        button_frame.pack(fill='x', pady=(10, 0))
        
        # Save progress note button
        save_btn = tk.Button(button_frame, 
                            text="💾 Save Progress Note",
                            font=('Segoe UI', 11, 'bold'),
                            bg=COLORS['success'], fg='white',
                            relief='flat', padx=20,
                            command=self.save_progress_note)
        save_btn.pack(side='left', padx=(0, 10))
        
        # Clear form button
        clear_btn = tk.Button(button_frame, 
                             text="🗑️ Clear Form",
                             font=('Segoe UI', 11),
                             bg=COLORS['warning'], fg='white',
                             relief='flat', padx=20,
                             command=self.clear_progress_form)
        clear_btn.pack(side='left', padx=(0, 10))
        
        # Generate report button
        report_btn = tk.Button(button_frame, 
                              text="📊 Generate Patient Report",
                              font=('Segoe UI', 11),
                              bg=COLORS['primary'], fg='white',
                              relief='flat', padx=20,
                              command=self.generate_patient_report)
        report_btn.pack(side='right')
        
    def create_progress_list(self, parent):
        """Create progress notes list display"""
        list_frame = create_data_frame(parent, "📋 Progress Notes History")
        list_frame.pack(fill='both', expand=True)
        
        tree_container = tk.Frame(list_frame, bg=COLORS['white'])
        tree_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Define columns
        columns = ("ID", "Patient", "Date", "Therapy", "Rating", "Note", "Created By", "Created At")
        self.progress_tree = ttk.Treeview(tree_container, 
                                         columns=columns, 
                                         show="headings", 
                                         height=12,
                                         style='Modern.Treeview')
        
        # Configure columns
        column_configs = {
            "ID": (50, 'center'),
            "Patient": (120, 'w'),
            "Date": (100, 'center'),
            "Therapy": (120, 'w'),
            "Rating": (80, 'center'),
            "Note": (300, 'w'),
            "Created By": (100, 'w'),
            "Created At": (120, 'center')
        }
        
        for col, (width, anchor) in column_configs.items():
            self.progress_tree.heading(col, text=col)
            self.progress_tree.column(col, width=width, anchor=anchor)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_container, orient="vertical", command=self.progress_tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_container, orient="horizontal", command=self.progress_tree.xview)
        
        self.progress_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.progress_tree.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")
        
    def lookup_patient(self):
        """Lookup patient by ID"""
        patient_id = self.form_entries['patient_id'].get().strip()
        if not patient_id:
            messagebox.showwarning("Input Error", "Please enter a Patient ID!")
            return
        
        try:
            patient_id = int(patient_id)
        except ValueError:
            messagebox.showerror("Input Error", "Patient ID must be a number!")
            return
        
        # Query patient
        query = "SELECT name, status FROM patients WHERE id = ?"
        result = execute_query(query, (patient_id,))
        
        if result:
            patient_name, status = result[0]
            self.patient_name_var.set(patient_name)
            if status != 'Active':
                messagebox.showinfo("Patient Status", f"Note: Patient '{patient_name}' is {status}")
        else:
            self.patient_name_var.set("")
            messagebox.showerror("Patient Not Found", f"No patient found with ID: {patient_id}")
    
    def save_progress_note(self):
        """Save progress note to database"""
        # Get form data
        patient_id = self.form_entries['patient_id'].get().strip()
        session_date = self.form_entries['session_date'].get().strip()
        therapy_type = self.therapy_var.get().strip()
        rating_text = self.rating_var.get().strip()
        created_by = self.form_entries['created_by'].get().strip()
        progress_note = self.progress_text.get("1.0", "end-1c").strip()
        
        # Validation
        if not all([patient_id, session_date, progress_note]):
            messagebox.showwarning("Validation Error", "Please fill all required fields (marked with *)!")
            return
        
        try:
            patient_id = int(patient_id)
        except ValueError:
            messagebox.showerror("Input Error", "Patient ID must be a number!")
            return
        
        # Validate date format
        try:
            datetime.strptime(session_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Date Error", "Please enter date in YYYY-MM-DD format!")
            return
        
        # Extract rating number
        rating = None
        if rating_text:
            try:
                rating = int(rating_text.split(' ')[0])
            except:
                rating = None
        
        # Verify patient exists
        patient_query = "SELECT name FROM patients WHERE id = ?"
        patient_result = execute_query(patient_query, (patient_id,))
        if not patient_result:
            messagebox.showerror("Patient Error", "Patient ID not found!")
            return
        
        # Insert progress note
        insert_query = """
        INSERT INTO progress_notes (patient_id, session_date, therapy_type, 
                                  progress_note, rating, created_by) 
        VALUES (?, ?, ?, ?, ?, ?)
        """
        
        try:
            execute_update(insert_query, (patient_id, session_date, therapy_type, 
                                        progress_note, rating, created_by))
            messagebox.showinfo("Progress Saved", 
                               f"Progress note saved successfully for {patient_result[0][0]}!")
            self.clear_progress_form()
            self.refresh_progress_notes()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to save progress note: {str(e)}")
    
    def clear_progress_form(self):
        """Clear the progress form"""
        self.form_entries['patient_id'].delete(0, 'end')
        self.patient_name_var.set("")
        self.form_entries['session_date'].delete(0, 'end')
        self.form_entries['session_date'].insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.therapy_var.set("")
        self.rating_var.set("")
        self.form_entries['created_by'].delete(0, 'end')
        self.progress_text.delete("1.0", "end")
        self.form_entries['patient_id'].focus()
    
    def refresh_progress_notes(self, notes=None):
        """Refresh the progress notes list"""
        # Clear existing items
        for item in self.progress_tree.get_children():
            self.progress_tree.delete(item)
        
        # Get notes from database if not provided
        if notes is None:
            query = """
            SELECT pn.id, p.name, pn.session_date, pn.therapy_type, 
                   pn.rating, pn.progress_note, pn.created_by, 
                   DATE(pn.created_at) as created_date
            FROM progress_notes pn 
            JOIN patients p ON pn.patient_id = p.id 
            ORDER BY pn.session_date DESC, pn.created_at DESC
            """
            notes = execute_query(query)
        
        # Populate treeview
        for note in notes:
            # Format rating
            rating_text = f"{note[4]}/5" if note[4] else "N/A"
            
            # Truncate long notes for display
            note_text = note[5]
            if len(note_text) > 50:
                note_text = note_text[:50] + "..."
            
            display_data = (
                note[0],  # ID
                note[1],  # Patient Name
                note[2],  # Session Date
                note[3] if note[3] else "N/A",  # Therapy Type
                rating_text,  # Rating
                note_text,  # Progress Note (truncated)
                note[6] if note[6] else "N/A",  # Created By
                note[7]   # Created Date
            )
            
            # Color coding based on rating
            tags = ()
            if note[4]:
                if note[4] >= 4:
                    tags = ('excellent',)
                elif note[4] == 3:
                    tags = ('good',)
                elif note[4] <= 2:
                    tags = ('poor',)
            
            self.progress_tree.insert("", "end", values=display_data, tags=tags)
        
        # Configure row colors
        self.progress_tree.tag_configure('excellent', background='#E8F5E8')
        self.progress_tree.tag_configure('good', background='#FFF9C4')
        self.progress_tree.tag_configure('poor', background='#FFEBEE')
    
    def search_progress_notes(self):
        """Search progress notes based on criteria"""
        search_term = self.search_var.get().strip()
        date_from = self.date_from_var.get().strip()
        date_to = self.date_to_var.get().strip()
        
        # Build query
        query = """
        SELECT pn.id, p.name, pn.session_date, pn.therapy_type, 
               pn.rating, pn.progress_note, pn.created_by, 
               DATE(pn.created_at) as created_date
        FROM progress_notes pn 
        JOIN patients p ON pn.patient_id = p.id 
        WHERE 1=1
        """
        params = []
        
        # Add search term filter
        if search_term:
            query += " AND (p.name LIKE ? OR pn.therapy_type LIKE ? OR pn.progress_note LIKE ?)"
            params.extend([f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"])
        
        # Add date range filter
        if date_from:
            query += " AND pn.session_date >= ?"
            params.append(date_from)
        
        if date_to:
            query += " AND pn.session_date <= ?"
            params.append(date_to)
        
        query += " ORDER BY pn.session_date DESC, pn.created_at DESC"
        
        # Execute query and refresh display
        notes = execute_query(query, params)
        self.refresh_progress_notes(notes)
        
        # Show results count
        count = len(notes)
        messagebox.showinfo("Search Results", f"Found {count} progress note(s) matching your criteria.")
    
    def show_all_progress(self):
        """Show all progress notes (reset filters)"""
        self.search_var.set("")
        self.date_from_var.set("")
        self.date_to_var.set("")
        self.refresh_progress_notes()
    
    def generate_patient_report(self):
        """Generate a progress report for a specific patient"""
        patient_id = self.form_entries['patient_id'].get().strip()
        if not patient_id:
            messagebox.showwarning("Input Error", "Please enter a Patient ID to generate report!")
            return
        
        try:
            patient_id = int(patient_id)
        except ValueError:
            messagebox.showerror("Input Error", "Patient ID must be a number!")
            return
        
        # Get patient info
        patient_query = "SELECT name, age, phone, email, dosha FROM patients WHERE id = ?"
        patient_result = execute_query(patient_query, (patient_id,))
        
        if not patient_result:
            messagebox.showerror("Patient Error", "Patient ID not found!")
            return
        
        patient_info = patient_result[0]
        
        # Get progress notes for this patient
        notes_query = """
        SELECT session_date, therapy_type, rating, progress_note, created_by, created_at
        FROM progress_notes 
        WHERE patient_id = ? 
        ORDER BY session_date DESC
        """
        notes = execute_query(notes_query, (patient_id,))
        
        if not notes:
            messagebox.showinfo("No Data", f"No progress notes found for this patient.")
            return
        
        # Create report window
        self.show_patient_report(patient_info, notes, patient_id)
    
    def show_patient_report(self, patient_info, notes, patient_id):
        """Display patient progress report in a new window"""
        report_window = tk.Toplevel(self)
        report_window.title(f"Progress Report - {patient_info[0]}")
        report_window.geometry("800x600")
        report_window.configure(bg=COLORS['white'])
        
        # Center the window
        report_window.update_idletasks()
        x = (report_window.winfo_screenwidth() // 2) - (800 // 2)
        y = (report_window.winfo_screenheight() // 2) - (600 // 2)
        report_window.geometry(f"800x600+{x}+{y}")
        
        # Create main frame with scrollbar
        main_frame = tk.Frame(report_window, bg=COLORS['white'])
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        canvas = tk.Canvas(main_frame, bg=COLORS['white'])
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORS['white'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Report header
        header_frame = tk.Frame(scrollable_frame, bg=COLORS['primary'], height=80)
        header_frame.pack(fill='x', pady=(0, 20))
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, 
                text=f"📊 Progress Report",
                font=('Segoe UI', 18, 'bold'),
                bg=COLORS['primary'], fg='white').pack(pady=20)
        
        # Patient information
        info_frame = create_form_frame(scrollable_frame, "👤 Patient Information")
        info_frame.pack(fill='x', pady=(0, 20))
        
        info_content = tk.Frame(info_frame, bg=COLORS['white'])
        info_content.pack(fill='x', padx=10, pady=10)
        
        info_text = f"""
Patient ID: {patient_id}
Name: {patient_info[0]}
Age: {patient_info[1] if patient_info[1] else 'N/A'}
Phone: {patient_info[2] if patient_info[2] else 'N/A'}
Email: {patient_info[3] if patient_info[3] else 'N/A'}
Dosha: {patient_info[4] if patient_info[4] else 'N/A'}
"""
        
        tk.Label(info_content, 
                text=info_text,
                font=('Segoe UI', 11),
                bg=COLORS['white'],
                justify='left').pack(anchor='w')
        
        # Progress summary
        summary_frame = create_form_frame(scrollable_frame, "📈 Progress Summary")
        summary_frame.pack(fill='x', pady=(0, 20))
        
        summary_content = tk.Frame(summary_frame, bg=COLORS['white'])
        summary_content.pack(fill='x', padx=10, pady=10)
        
        # Calculate summary statistics
        total_sessions = len(notes)
        avg_rating = sum(note[2] for note in notes if note[2]) / len([note for note in notes if note[2]]) if any(note[2] for note in notes) else 0
        therapies = list(set(note[1] for note in notes if note[1]))
        
        summary_text = f"""
Total Sessions: {total_sessions}
Average Rating: {avg_rating:.1f}/5.0
Therapy Types: {', '.join(therapies) if therapies else 'N/A'}
First Session: {notes[-1][0] if notes else 'N/A'}
Latest Session: {notes[0][0] if notes else 'N/A'}
"""
        
        tk.Label(summary_content, 
                text=summary_text,
                font=('Segoe UI', 11),
                bg=COLORS['white'],
                justify='left').pack(anchor='w')
        
        # Progress notes details
        notes_frame = create_form_frame(scrollable_frame, "📋 Detailed Progress Notes")
        notes_frame.pack(fill='both', expand=True)
        
        notes_content = tk.Frame(notes_frame, bg=COLORS['white'])
        notes_content.pack(fill='both', expand=True, padx=10, pady=10)
        
        for i, note in enumerate(notes, 1):
            note_item = tk.Frame(notes_content, bg=COLORS['background'], relief='solid', bd=1)
            note_item.pack(fill='x', pady=5)
            
            # Note header
            note_header = tk.Frame(note_item, bg=COLORS['light'])
            note_header.pack(fill='x')
            
            header_text = f"Session {i} - {note[0]} | {note[1] or 'Therapy N/A'} | Rating: {note[2] or 'N/A'}/5"
            tk.Label(note_header, 
                    text=header_text,
                    font=('Segoe UI', 10, 'bold'),
                    bg=COLORS['light']).pack(anchor='w', padx=10, pady=5)
            
            # Note content
            note_content = tk.Frame(note_item, bg=COLORS['white'])
            note_content.pack(fill='x', padx=10, pady=10)
            
            tk.Label(note_content, 
                    text=note[3],  # Progress note
                    font=('Segoe UI', 10),
                    bg=COLORS['white'],
                    wraplength=700,
                    justify='left').pack(anchor='w')
            
            # Note footer
            footer_text = f"By: {note[4] or 'Unknown'} | Created: {note[5]}"
            tk.Label(note_content, 
                    text=footer_text,
                    font=('Segoe UI', 9, 'italic'),
                    bg=COLORS['white'],
                    fg=COLORS['text']).pack(anchor='w', pady=(5, 0))
        
        # Pack scrollbar and canvas
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Close button
        close_btn = tk.Button(report_window, 
                             text="❌ Close Report",
                             font=('Segoe UI', 12, 'bold'),
                             bg=COLORS['danger'], fg='white',
                             relief='flat', padx=20,
                             command=report_window.destroy)
        close_btn.pack(pady=10)
