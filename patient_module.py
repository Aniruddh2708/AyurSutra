"""
Patient Management Module
Team Member: Mohit Yadav
Responsibilities: Patient registration, profile management, patient list
"""

import tkinter as tk
from tkinter import ttk, messagebox
from database import execute_query, execute_update
from ui_styles import COLORS, create_section_header, create_form_frame, create_data_frame

class PatientTab(ttk.Frame):
    def __init__(self, container):
        super().__init__(container)
        container.add(self, text="👥 Patients")
        self.build_ui()
        
    def build_ui(self):
        """Build the patient management interface"""
        # Main container
        main_container = tk.Frame(self, bg=COLORS['background'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Section header
        create_section_header(main_container, "👥 Patient Management")
        
        # Search and filter section
        self.create_search_section(main_container)
        
        # Patient form section
        self.create_patient_form(main_container)
        
        # Patient list section
        self.create_patient_list(main_container)
        
        # Load initial data
        self.refresh_patient_list()
        
    def create_search_section(self, parent):
        """Create search and filter controls"""
        search_frame = create_form_frame(parent, "🔍 Search & Filter Patients")
        search_frame.pack(fill='x', pady=(0, 15))
        
        # Search controls container
        controls_frame = tk.Frame(search_frame, bg=COLORS['white'])
        controls_frame.pack(fill='x', pady=10)
        
        # Search entry
        tk.Label(controls_frame, text="Search:", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(controls_frame, 
                               textvariable=self.search_var,
                               font=('Segoe UI', 11), 
                               width=30, 
                               relief='solid', bd=1)
        search_entry.pack(side='left', padx=(0, 15))
        
        # Search button
        search_btn = tk.Button(controls_frame, 
                              text="🔍 Search",
                              font=('Segoe UI', 11, 'bold'),
                              bg=COLORS['secondary'], fg='white',
                              relief='flat', padx=15,
                              command=self.search_patients)
        search_btn.pack(side='left', padx=(0, 20))
        
        # Status filter
        tk.Label(controls_frame, text="Status:", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.status_var = tk.StringVar(value="Active")
        status_combo = ttk.Combobox(controls_frame, 
                                   textvariable=self.status_var,
                                   values=["All", "Active", "Completed", "Inactive"],
                                   state="readonly", width=12)
        status_combo.pack(side='left', padx=(0, 15))
        
        # Show all button
        show_all_btn = tk.Button(controls_frame, 
                                text="📋 Show All",
                                font=('Segoe UI', 11),
                                bg=COLORS['primary'], fg='white',
                                relief='flat', padx=15,
                                command=self.show_all_patients)
        show_all_btn.pack(side='left')
        
    def create_patient_form(self, parent):
        """Create patient registration form"""
        form_frame = create_form_frame(parent, "📝 Add New Patient")
        form_frame.pack(fill='x', pady=(0, 15))
        
        # Form fields container
        fields_frame = tk.Frame(form_frame, bg=COLORS['white'])
        fields_frame.pack(fill='x', pady=10)
        
        # Patient form fields
        self.form_entries = {}
        
        # Row 1 fields
        row1_frame = tk.Frame(fields_frame, bg=COLORS['white'])
        row1_frame.pack(fill='x', pady=(0, 10))
        
        self.create_form_field(row1_frame, "Name", "name", 0, required=True)
        self.create_form_field(row1_frame, "Age", "age", 2, width=10)
        self.create_form_field(row1_frame, "Phone", "phone", 4, width=15)
        
        # Row 2 fields
        row2_frame = tk.Frame(fields_frame, bg=COLORS['white'])
        row2_frame.pack(fill='x', pady=(0, 10))
        
        self.create_form_field(row2_frame, "Email", "email", 0, width=25)
        self.create_form_field(row2_frame, "Dosha", "dosha", 2, width=15)
        
        # Address field (full width)
        address_frame = tk.Frame(fields_frame, bg=COLORS['white'])
        address_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(address_frame, text="Address:", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.form_entries['address'] = tk.Entry(address_frame, 
                                              font=('Segoe UI', 11), 
                                              relief='solid', bd=1)
        self.form_entries['address'].pack(side='left', fill='x', expand=True, padx=(0, 20))
        
        # Form buttons
        self.create_form_buttons(fields_frame)
        
    def create_form_field(self, parent, label, key, column, width=20, required=False):
        """Create a form field"""
        label_text = f"{label}:{'*' if required else ''}"
        tk.Label(parent, text=label_text, 
                font=('Segoe UI', 11, 'bold' if required else 'normal'), 
                bg=COLORS['white'],
                fg=COLORS['danger'] if required else COLORS['text']).grid(
                    row=0, column=column, padx=(0, 10), sticky='e')
        
        entry = tk.Entry(parent, 
                        font=('Segoe UI', 11), 
                        width=width, 
                        relief='solid', bd=1)
        entry.grid(row=0, column=column+1, padx=(0, 20))
        
        self.form_entries[key] = entry
        
    def create_form_buttons(self, parent):
        """Create form action buttons"""
        button_frame = tk.Frame(parent, bg=COLORS['white'])
        button_frame.pack(fill='x', pady=(10, 0))
        
        # Save button
        save_btn = tk.Button(button_frame, 
                            text="💾 Save Patient",
                            font=('Segoe UI', 11, 'bold'),
                            bg=COLORS['success'], fg='white',
                            relief='flat', padx=20,
                            command=self.save_patient)
        save_btn.pack(side='left', padx=(0, 10))
        
        # Clear button
        clear_btn = tk.Button(button_frame, 
                             text="🗑️ Clear Form",
                             font=('Segoe UI', 11),
                             bg=COLORS['warning'], fg='white',
                             relief='flat', padx=20,
                             command=self.clear_form)
        clear_btn.pack(side='left', padx=(0, 10))
        
        # Archive button (for selected patient)
        archive_btn = tk.Button(button_frame, 
                               text="📁 Archive Selected",
                               font=('Segoe UI', 11),
                               bg=COLORS['primary'], fg='white',
                               relief='flat', padx=20,
                               command=self.archive_selected_patient)
        archive_btn.pack(side='right')
        
    def create_patient_list(self, parent):
        """Create patient list display"""
        list_frame = create_data_frame(parent, "📋 Patient Records")
        list_frame.pack(fill='both', expand=True)
        
        # Create treeview with scrollbar
        tree_container = tk.Frame(list_frame, bg=COLORS['white'])
        tree_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Define columns
        columns = ("ID", "Name", "Age", "Phone", "Email", "Dosha", "Status", "Created")
        self.patient_tree = ttk.Treeview(tree_container, 
                                        columns=columns, 
                                        show="headings", 
                                        height=15,
                                        style='Modern.Treeview')
        
        # Configure columns
        column_configs = {
            "ID": (60, 'center'),
            "Name": (150, 'w'),
            "Age": (60, 'center'),
            "Phone": (120, 'center'),
            "Email": (180, 'w'),
            "Dosha": (100, 'center'),
            "Status": (100, 'center'),
            "Created": (120, 'center')
        }
        
        for col, (width, anchor) in column_configs.items():
            self.patient_tree.heading(col, text=col)
            self.patient_tree.column(col, width=width, anchor=anchor)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_container, orient="vertical", command=self.patient_tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_container, orient="horizontal", command=self.patient_tree.xview)
        
        self.patient_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack treeview and scrollbars
        self.patient_tree.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")
        
    def save_patient(self):
        """Save new patient to database"""
        # Get form data
        data = {key: entry.get().strip() for key, entry in self.form_entries.items()}
        
        # Validate required fields
        if not data['name']:
            messagebox.showwarning("Validation Error", "Patient name is required!")
            self.form_entries['name'].focus()
            return
        
        # Validate age if provided
        if data['age'] and not data['age'].isdigit():
            messagebox.showwarning("Validation Error", "Age must be a number!")
            self.form_entries['age'].focus()
            return
        
        # Insert into database
        query = """
        INSERT INTO patients (name, age, phone, email, dosha, address) 
        VALUES (?, ?, ?, ?, ?, ?)
        """
        params = (
            data['name'],
            int(data['age']) if data['age'] else None,
            data['phone'],
            data['email'],
            data['dosha'],
            data['address']
        )
        
        try:
            execute_update(query, params)
            messagebox.showinfo("Success", f"Patient '{data['name']}' has been registered successfully!")
            self.clear_form()
            self.refresh_patient_list()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to save patient: {str(e)}")
    
    def clear_form(self):
        """Clear all form fields"""
        for entry in self.form_entries.values():
            entry.delete(0, 'end')
        self.form_entries['name'].focus()
    
    def refresh_patient_list(self, patients=None):
        """Refresh the patient list display"""
        # Clear existing items
        for item in self.patient_tree.get_children():
            self.patient_tree.delete(item)
        
        # Get patients from database if not provided
        if patients is None:
            query = """
            SELECT id, name, age, phone, email, dosha, status, 
                   DATE(created_at) as created_date 
            FROM patients 
            ORDER BY created_at DESC
            """
            patients = execute_query(query)
        
        # Populate treeview
        for patient in patients:
            # Format the data for display
            display_data = (
                patient[0],  # ID
                patient[1],  # Name
                patient[2] if patient[2] else "N/A",  # Age
                patient[3] if patient[3] else "N/A",  # Phone
                patient[4] if patient[4] else "N/A",  # Email
                patient[5] if patient[5] else "N/A",  # Dosha
                patient[6],  # Status
                patient[7]   # Created Date
            )
            
            # Insert with different colors based on status
            tags = ()
            if patient[6] == 'Completed':
                tags = ('completed',)
            elif patient[6] == 'Inactive':
                tags = ('inactive',)
            
            self.patient_tree.insert("", "end", values=display_data, tags=tags)
        
        # Configure row colors
        self.patient_tree.tag_configure('completed', background='#E8F5E8')
        self.patient_tree.tag_configure('inactive', background='#FFF4E6')
    
    def search_patients(self):
        """Search patients based on search criteria"""
        search_term = self.search_var.get().strip()
        status_filter = self.status_var.get()
        
        # Build query based on filters
        query = """
        SELECT id, name, age, phone, email, dosha, status, 
               DATE(created_at) as created_date 
        FROM patients 
        WHERE (name LIKE ? OR phone LIKE ? OR email LIKE ? OR dosha LIKE ?)
        """
        params = [f"%{search_term}%"] * 4
        
        # Add status filter if not "All"
        if status_filter != "All":
            query += " AND status = ?"
            params.append(status_filter)
        
        query += " ORDER BY created_at DESC"
        
        # Execute query and refresh display
        patients = execute_query(query, params)
        self.refresh_patient_list(patients)
        
        # Show results count
        count = len(patients)
        if search_term or status_filter != "All":
            messagebox.showinfo("Search Results", f"Found {count} patient(s) matching your criteria.")
    
    def show_all_patients(self):
        """Show all patients (reset filters)"""
        self.search_var.set("")
        self.status_var.set("Active")
        self.refresh_patient_list()
    
    def archive_selected_patient(self):
        """Archive the selected patient"""
        selected_item = self.patient_tree.selection()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a patient to archive.")
            return
        
        # Get patient data
        patient_data = self.patient_tree.item(selected_item[0])['values']
        patient_id = patient_data[0]
        patient_name = patient_data[1]
        current_status = patient_data[6]
        
        if current_status == 'Completed':
            messagebox.showinfo("Already Archived", f"Patient '{patient_name}' is already archived.")
            return
        
        # Confirm archiving
        result = messagebox.askyesno("Confirm Archive", 
                                   f"Are you sure you want to archive patient '{patient_name}'?\n\n"
                                   "This will mark them as 'Completed' and they won't appear in active searches.")
        
        if result:
            # Update patient status
            query = "UPDATE patients SET status = 'Completed' WHERE id = ?"
            execute_update(query, (patient_id,))
            
            messagebox.showinfo("Patient Archived", f"Patient '{patient_name}' has been archived successfully.")
            self.refresh_patient_list()
