"""
Therapy Scheduling Module
Team Member: Mohit Yadav
Responsibilities: Appointment booking, therapy scheduling, conflict detection
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from database import execute_query, execute_update
from ui_styles import COLORS, create_section_header, create_form_frame, create_data_frame

class ScheduleTab(ttk.Frame):
    def __init__(self, container):
        super().__init__(container)
        container.add(self, text="📅 Schedule")
        self.build_ui()
        
    def build_ui(self):
        """Build the scheduling interface"""
        # Main container
        main_container = tk.Frame(self, bg=COLORS['background'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Section header
        create_section_header(main_container, "📅 Therapy Scheduling")
        
        # Search and filter section
        self.create_search_section(main_container)
        
        # Appointment booking form
        self.create_booking_form(main_container)
        
        # Appointment list
        self.create_appointment_list(main_container)
        
        # Load initial data
        self.refresh_appointments()
        
    def create_search_section(self, parent):
        """Create search and filter controls"""
        search_frame = create_form_frame(parent, "🔍 Search & Filter Appointments")
        search_frame.pack(fill='x', pady=(0, 15))
        
        controls_frame = tk.Frame(search_frame, bg=COLORS['white'])
        controls_frame.pack(fill='x', pady=10)
        
        # Search by patient name or therapy
        tk.Label(controls_frame, text="Search:", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(controls_frame, 
                               textvariable=self.search_var,
                               font=('Segoe UI', 11), 
                               width=25, 
                               relief='solid', bd=1)
        search_entry.pack(side='left', padx=(0, 15))
        
        # Date filter
        tk.Label(controls_frame, text="Date:", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.date_var = tk.StringVar()
        date_entry = tk.Entry(controls_frame, 
                             textvariable=self.date_var,
                             font=('Segoe UI', 11), 
                             width=12, 
                             relief='solid', bd=1)
        date_entry.pack(side='left', padx=(0, 15))
        
        # Status filter
        tk.Label(controls_frame, text="Status:", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.status_filter_var = tk.StringVar(value="All")
        status_combo = ttk.Combobox(controls_frame, 
                                   textvariable=self.status_filter_var,
                                   values=["All", "Scheduled", "Completed", "Cancelled"],
                                   state="readonly", width=12)
        status_combo.pack(side='left', padx=(0, 15))
        
        # Search button
        search_btn = tk.Button(controls_frame, 
                              text="🔍 Search",
                              font=('Segoe UI', 11, 'bold'),
                              bg=COLORS['secondary'], fg='white',
                              relief='flat', padx=15,
                              command=self.search_appointments)
        search_btn.pack(side='left', padx=(0, 10))
        
        # Show today's appointments
        today_btn = tk.Button(controls_frame, 
                             text="📅 Today",
                             font=('Segoe UI', 11),
                             bg=COLORS['primary'], fg='white',
                             relief='flat', padx=15,
                             command=self.show_today_appointments)
        today_btn.pack(side='left')
        
    def create_booking_form(self, parent):
        """Create appointment booking form"""
        form_frame = create_form_frame(parent, "📝 Book New Appointment")
        form_frame.pack(fill='x', pady=(0, 15))
        
        fields_frame = tk.Frame(form_frame, bg=COLORS['white'])
        fields_frame.pack(fill='x', pady=10)
        
        self.form_entries = {}
        
        # Row 1: Patient ID, Patient Name (readonly), Therapy Type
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
        patient_name_label = tk.Entry(row1_frame, 
                                     textvariable=self.patient_name_var,
                                     font=('Segoe UI', 11), 
                                     width=20, 
                                     state='readonly',
                                     relief='solid', bd=1)
        patient_name_label.grid(row=0, column=3, padx=(0, 20))
        
        # Therapy type
        tk.Label(row1_frame, text="Therapy Type:*", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white'], fg=COLORS['danger']).grid(row=0, column=4, padx=(0, 10), sticky='e')
        
        self.therapy_var = tk.StringVar()
        therapy_combo = ttk.Combobox(row1_frame, 
                                    textvariable=self.therapy_var,
                                    values=["Abhyanga", "Shirodhara", "Panchakarma", 
                                           "Kizhi", "Njavarakizhi", "Pizhichil", "Other"],
                                    width=15)
        therapy_combo.grid(row=0, column=5, padx=(0, 20))
        self.form_entries['therapy'] = therapy_combo
        
        # Row 2: Date, Time, Duration
        row2_frame = tk.Frame(fields_frame, bg=COLORS['white'])
        row2_frame.pack(fill='x', pady=(0, 10))
        
        # Date
        tk.Label(row2_frame, text="Date:*", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white'], fg=COLORS['danger']).grid(row=0, column=0, padx=(0, 10), sticky='e')
        
        self.form_entries['date'] = tk.Entry(row2_frame, 
                                            font=('Segoe UI', 11), 
                                            width=12, 
                                            relief='solid', bd=1)
        self.form_entries['date'].grid(row=0, column=1, padx=(0, 20))
        
        # Set today's date by default
        today = datetime.now().strftime("%Y-%m-%d")
        self.form_entries['date'].insert(0, today)
        
        # Time
        tk.Label(row2_frame, text="Time:*", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white'], fg=COLORS['danger']).grid(row=0, column=2, padx=(0, 10), sticky='e')
        
        self.time_var = tk.StringVar()
        time_combo = ttk.Combobox(row2_frame, 
                                 textvariable=self.time_var,
                                 values=self.generate_time_slots(),
                                 width=10)
        time_combo.grid(row=0, column=3, padx=(0, 20))
        self.form_entries['time'] = time_combo
        
        # Duration
        tk.Label(row2_frame, text="Duration (min):", 
                font=('Segoe UI', 11), 
                bg=COLORS['white']).grid(row=0, column=4, padx=(0, 10), sticky='e')
        
        self.duration_var = tk.StringVar(value="60")
        duration_combo = ttk.Combobox(row2_frame, 
                                     textvariable=self.duration_var,
                                     values=["30", "45", "60", "90", "120"],
                                     width=8)
        duration_combo.grid(row=0, column=5, padx=(0, 20))
        self.form_entries['duration'] = duration_combo
        
        # Notes
        notes_frame = tk.Frame(fields_frame, bg=COLORS['white'])
        notes_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(notes_frame, text="Notes:", 
                font=('Segoe UI', 11), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.form_entries['notes'] = tk.Entry(notes_frame, 
                                             font=('Segoe UI', 11), 
                                             relief='solid', bd=1)
        self.form_entries['notes'].pack(side='left', fill='x', expand=True, padx=(0, 20))
        
        # Form buttons
        self.create_booking_buttons(fields_frame)
        
    def generate_time_slots(self):
        """Generate time slots for appointment booking"""
        slots = []
        start_time = datetime.strptime("09:00", "%H:%M")
        end_time = datetime.strptime("18:00", "%H:%M")
        
        current_time = start_time
        while current_time <= end_time:
            slots.append(current_time.strftime("%H:%M"))
            current_time += timedelta(minutes=30)
        
        return slots
        
    def create_booking_buttons(self, parent):
        """Create booking form buttons"""
        button_frame = tk.Frame(parent, bg=COLORS['white'])
        button_frame.pack(fill='x', pady=(10, 0))
        
        # Book appointment button
        book_btn = tk.Button(button_frame, 
                            text="📅 Book Appointment",
                            font=('Segoe UI', 11, 'bold'),
                            bg=COLORS['success'], fg='white',
                            relief='flat', padx=20,
                            command=self.book_appointment)
        book_btn.pack(side='left', padx=(0, 10))
        
        # Clear form button
        clear_btn = tk.Button(button_frame, 
                             text="🗑️ Clear Form",
                             font=('Segoe UI', 11),
                             bg=COLORS['warning'], fg='white',
                             relief='flat', padx=20,
                             command=self.clear_booking_form)
        clear_btn.pack(side='left', padx=(0, 10))
        
        # Check availability button
        check_btn = tk.Button(button_frame, 
                             text="⏰ Check Availability",
                             font=('Segoe UI', 11),
                             bg=COLORS['primary'], fg='white',
                             relief='flat', padx=20,
                             command=self.check_availability)
        check_btn.pack(side='left', padx=(0, 10))
        
        # Update status button (for selected appointment)
        update_btn = tk.Button(button_frame, 
                              text="✅ Update Status",
                              font=('Segoe UI', 11),
                              bg=COLORS['secondary'], fg='white',
                              relief='flat', padx=20,
                              command=self.update_appointment_status)
        update_btn.pack(side='right')
        
    def create_appointment_list(self, parent):
        """Create appointment list display"""
        list_frame = create_data_frame(parent, "📋 Scheduled Appointments")
        list_frame.pack(fill='both', expand=True)
        
        tree_container = tk.Frame(list_frame, bg=COLORS['white'])
        tree_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Define columns
        columns = ("ID", "Patient", "Therapy", "Date", "Time", "Duration", "Status", "Notes")
        self.appointment_tree = ttk.Treeview(tree_container, 
                                           columns=columns, 
                                           show="headings", 
                                           height=12,
                                           style='Modern.Treeview')
        
        # Configure columns
        column_configs = {
            "ID": (50, 'center'),
            "Patient": (150, 'w'),
            "Therapy": (120, 'w'),
            "Date": (100, 'center'),
            "Time": (80, 'center'),
            "Duration": (80, 'center'),
            "Status": (100, 'center'),
            "Notes": (200, 'w')
        }
        
        for col, (width, anchor) in column_configs.items():
            self.appointment_tree.heading(col, text=col)
            self.appointment_tree.column(col, width=width, anchor=anchor)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_container, orient="vertical", command=self.appointment_tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_container, orient="horizontal", command=self.appointment_tree.xview)
        
        self.appointment_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.appointment_tree.pack(side="left", fill="both", expand=True)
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
            if status == 'Active':
                self.patient_name_var.set(patient_name)
                messagebox.showinfo("Patient Found", f"Patient: {patient_name}")
            else:
                self.patient_name_var.set(f"{patient_name} ({status})")
                messagebox.showwarning("Patient Status", f"Patient '{patient_name}' is {status}. You can still book appointments.")
        else:
            self.patient_name_var.set("")
            messagebox.showerror("Patient Not Found", f"No patient found with ID: {patient_id}")
    
    def check_availability(self):
        """Check appointment availability for selected date and time"""
        date = self.form_entries['date'].get().strip()
        time = self.time_var.get().strip()
        
        if not date or not time:
            messagebox.showwarning("Input Error", "Please select date and time!")
            return
        
        # Check for conflicts
        query = """
        SELECT p.name, a.therapy_type, a.duration 
        FROM appointments a 
        JOIN patients p ON a.patient_id = p.id 
        WHERE a.appointment_date = ? AND a.appointment_time = ? AND a.status != 'Cancelled'
        """
        conflicts = execute_query(query, (date, time))
        
        if conflicts:
            conflict_info = conflicts[0]
            messagebox.showwarning("Time Slot Unavailable", 
                                 f"Time slot is already booked:\n\n"
                                 f"Patient: {conflict_info[0]}\n"
                                 f"Therapy: {conflict_info[1]}\n"
                                 f"Duration: {conflict_info[2]} minutes")
        else:
            messagebox.showinfo("Time Slot Available", 
                              f"The time slot {time} on {date} is available for booking!")
    
    def book_appointment(self):
        """Book a new appointment"""
        # Validate form data
        patient_id = self.form_entries['patient_id'].get().strip()
        therapy = self.therapy_var.get().strip()
        date = self.form_entries['date'].get().strip()
        time = self.time_var.get().strip()
        duration = self.duration_var.get().strip()
        notes = self.form_entries['notes'].get().strip()
        
        # Validation
        if not all([patient_id, therapy, date, time]):
            messagebox.showwarning("Validation Error", "Please fill all required fields (marked with *)!")
            return
        
        try:
            patient_id = int(patient_id)
            duration = int(duration)
        except ValueError:
            messagebox.showerror("Input Error", "Patient ID and Duration must be numbers!")
            return
        
        # Validate date format
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Date Error", "Please enter date in YYYY-MM-DD format!")
            return
        
        # Check for conflicts again
        conflict_query = """
        SELECT COUNT(*) FROM appointments 
        WHERE appointment_date = ? AND appointment_time = ? AND status != 'Cancelled'
        """
        if execute_query(conflict_query, (date, time))[0][0] > 0:
            messagebox.showerror("Booking Conflict", "This time slot is already booked!")
            return
        
        # Verify patient exists
        patient_query = "SELECT name FROM patients WHERE id = ?"
        patient_result = execute_query(patient_query, (patient_id,))
        if not patient_result:
            messagebox.showerror("Patient Error", "Patient ID not found!")
            return
        
        # Insert appointment
        insert_query = """
        INSERT INTO appointments (patient_id, therapy_type, appointment_date, 
                                appointment_time, duration, notes) 
        VALUES (?, ?, ?, ?, ?, ?)
        """
        
        try:
            execute_update(insert_query, (patient_id, therapy, date, time, duration, notes))
            messagebox.showinfo("Booking Successful", 
                               f"Appointment booked successfully!\n\n"
                               f"Patient: {patient_result[0][0]}\n"
                               f"Therapy: {therapy}\n"
                               f"Date: {date}\n"
                               f"Time: {time}")
            self.clear_booking_form()
            self.refresh_appointments()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to book appointment: {str(e)}")
    
    def clear_booking_form(self):
        """Clear the booking form"""
        self.form_entries['patient_id'].delete(0, 'end')
        self.patient_name_var.set("")
        self.therapy_var.set("")
        self.form_entries['date'].delete(0, 'end')
        self.form_entries['date'].insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.time_var.set("")
        self.duration_var.set("60")
        self.form_entries['notes'].delete(0, 'end')
        self.form_entries['patient_id'].focus()
    
    def refresh_appointments(self, appointments=None):
        """Refresh the appointments list"""
        # Clear existing items
        for item in self.appointment_tree.get_children():
            self.appointment_tree.delete(item)
        
        # Get appointments from database if not provided
        if appointments is None:
            query = """
            SELECT a.id, p.name, a.therapy_type, a.appointment_date, 
                   a.appointment_time, a.duration, a.status, a.notes
            FROM appointments a 
            JOIN patients p ON a.patient_id = p.id 
            ORDER BY a.appointment_date DESC, a.appointment_time DESC
            """
            appointments = execute_query(query)
        
        # Populate treeview
        for appointment in appointments:
            # Format duration
            duration_text = f"{appointment[5]} min" if appointment[5] else "N/A"
            
            display_data = (
                appointment[0],  # ID
                appointment[1],  # Patient Name
                appointment[2],  # Therapy
                appointment[3],  # Date
                appointment[4],  # Time
                duration_text,   # Duration
                appointment[6],  # Status
                appointment[7] if appointment[7] else ""  # Notes
            )
            
            # Color coding based on status
            tags = ()
            if appointment[6] == 'Completed':
                tags = ('completed',)
            elif appointment[6] == 'Cancelled':
                tags = ('cancelled',)
            elif appointment[6] == 'Scheduled':
                # Check if appointment is today
                if appointment[3] == datetime.now().strftime("%Y-%m-%d"):
                    tags = ('today',)
            
            self.appointment_tree.insert("", "end", values=display_data, tags=tags)
        
        # Configure row colors
        self.appointment_tree.tag_configure('completed', background='#E8F5E8')
        self.appointment_tree.tag_configure('cancelled', background='#FFF4E6')
        self.appointment_tree.tag_configure('today', background='#E3F2FD')
    
    def search_appointments(self):
        """Search appointments based on criteria"""
        search_term = self.search_var.get().strip()
        date_filter = self.date_var.get().strip()
        status_filter = self.status_filter_var.get()
        
        # Build query
        query = """
        SELECT a.id, p.name, a.therapy_type, a.appointment_date, 
               a.appointment_time, a.duration, a.status, a.notes
        FROM appointments a 
        JOIN patients p ON a.patient_id = p.id 
        WHERE 1=1
        """
        params = []
        
        # Add search term filter
        if search_term:
            query += " AND (p.name LIKE ? OR a.therapy_type LIKE ?)"
            params.extend([f"%{search_term}%", f"%{search_term}%"])
        
        # Add date filter
        if date_filter:
            query += " AND a.appointment_date = ?"
            params.append(date_filter)
        
        # Add status filter
        if status_filter != "All":
            query += " AND a.status = ?"
            params.append(status_filter)
        
        query += " ORDER BY a.appointment_date DESC, a.appointment_time DESC"
        
        # Execute query and refresh display
        appointments = execute_query(query, params)
        self.refresh_appointments(appointments)
        
        # Show results count
        count = len(appointments)
        messagebox.showinfo("Search Results", f"Found {count} appointment(s) matching your criteria.")
    
    def show_today_appointments(self):
        """Show today's appointments"""
        today = datetime.now().strftime("%Y-%m-%d")
        self.date_var.set(today)
        self.search_var.set("")
        self.status_filter_var.set("Scheduled")
        self.search_appointments()
    
    def update_appointment_status(self):
        """Update the status of selected appointment"""
        selected_item = self.appointment_tree.selection()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select an appointment to update.")
            return
        
        # Get appointment data
        appointment_data = self.appointment_tree.item(selected_item[0])['values']
        appointment_id = appointment_data[0]
        patient_name = appointment_data[1]
        current_status = appointment_data[6]
        
        # Status update dialog
        status_window = tk.Toplevel(self)
        status_window.title("Update Appointment Status")
        status_window.geometry("400x200")
        status_window.configure(bg=COLORS['white'])
        status_window.transient(self)
        status_window.grab_set()
        
        # Center the window
        status_window.update_idletasks()
        x = (status_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (status_window.winfo_screenheight() // 2) - (200 // 2)
        status_window.geometry(f"400x200+{x}+{y}")
        
        # Content
        tk.Label(status_window, 
                text=f"Update Status for: {patient_name}",
                font=('Segoe UI', 14, 'bold'),
                bg=COLORS['white']).pack(pady=20)
        
        tk.Label(status_window, 
                text=f"Current Status: {current_status}",
                font=('Segoe UI', 11),
                bg=COLORS['white']).pack(pady=5)
        
        tk.Label(status_window, 
                text="New Status:",
                font=('Segoe UI', 11, 'bold'),
                bg=COLORS['white']).pack(pady=(20, 5))
        
        new_status_var = tk.StringVar(value=current_status)
        status_combo = ttk.Combobox(status_window,
                                   textvariable=new_status_var,
                                   values=["Scheduled", "Completed", "Cancelled"],
                                   state="readonly")
        status_combo.pack(pady=5)
        
        # Buttons
        button_frame = tk.Frame(status_window, bg=COLORS['white'])
        button_frame.pack(pady=20)
        
        def update_status():
            new_status = new_status_var.get()
            if new_status == current_status:
                messagebox.showinfo("No Change", "Status is already set to this value.")
                status_window.destroy()
                return
            
            # Update in database
            update_query = "UPDATE appointments SET status = ? WHERE id = ?"
            execute_update(update_query, (new_status, appointment_id))
            
            messagebox.showinfo("Status Updated", 
                              f"Appointment status updated to '{new_status}' successfully!")
            status_window.destroy()
            self.refresh_appointments()
        
        tk.Button(button_frame,
                 text="✅ Update",
                 font=('Segoe UI', 11, 'bold'),
                 bg=COLORS['success'], fg='white',
                 relief='flat', padx=20,
                 command=update_status).pack(side='left', padx=10)
        
        tk.Button(button_frame,
                 text="❌ Cancel",
                 font=('Segoe UI', 11),
                 bg=COLORS['danger'], fg='white',
                 relief='flat', padx=20,
                 command=status_window.destroy).pack(side='left')
