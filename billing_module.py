"""
Billing Management Module
Team Member: Aditya Mastwal
Responsibilities: Invoice creation, payment tracking, billing reports
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import execute_query, execute_update
from ui_styles import COLORS, create_section_header, create_form_frame, create_data_frame

class BillingTab(ttk.Frame):
    def __init__(self, container):
        super().__init__(container)
        container.add(self, text="💰 Billing")
        self.build_ui()
        
    def build_ui(self):
        """Build the billing management interface"""
        # Main container
        main_container = tk.Frame(self, bg=COLORS['background'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Section header
        create_section_header(main_container, "💰 Billing & Invoice Management")
        
        # Search and filter section
        self.create_search_section(main_container)
        
        # Billing form
        self.create_billing_form(main_container)
        
        # Bills list
        self.create_bills_list(main_container)
        
        # Load initial data
        self.refresh_bills()
        
    def create_search_section(self, parent):
        """Create search and filter controls"""
        search_frame = create_form_frame(parent, "🔍 Search & Filter Bills")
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
        
        # Status filter
        tk.Label(controls_frame, text="Status:", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.status_filter_var = tk.StringVar(value="All")
        status_combo = ttk.Combobox(controls_frame, 
                                   textvariable=self.status_filter_var,
                                   values=["All", "Pending", "Paid", "Overdue", "Cancelled"],
                                   state="readonly", width=12)
        status_combo.pack(side='left', padx=(0, 15))
        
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
        
        # Search button
        search_btn = tk.Button(controls_frame, 
                              text="🔍 Search",
                              font=('Segoe UI', 11, 'bold'),
                              bg=COLORS['secondary'], fg='white',
                              relief='flat', padx=15,
                              command=self.search_bills)
        search_btn.pack(side='left', padx=(0, 10))
        
        # Show pending bills
        pending_btn = tk.Button(controls_frame, 
                               text="💰 Pending Bills",
                               font=('Segoe UI', 11),
                               bg=COLORS['warning'], fg='white',
                               relief='flat', padx=15,
                               command=self.show_pending_bills)
        pending_btn.pack(side='left', padx=(0, 10))
        
        # Show overdue bills
        overdue_btn = tk.Button(controls_frame, 
                               text="⚠️ Overdue Bills",
                               font=('Segoe UI', 11),
                               bg=COLORS['danger'], fg='white',
                               relief='flat', padx=15,
                               command=self.show_overdue_bills)
        overdue_btn.pack(side='left')
        
    def create_billing_form(self, parent):
        """Create billing form"""
        form_frame = create_form_frame(parent, "🧾 Create New Bill")
        form_frame.pack(fill='x', pady=(0, 15))
        
        fields_frame = tk.Frame(form_frame, bg=COLORS['white'])
        fields_frame.pack(fill='x', pady=10)
        
        self.form_entries = {}
        
        # Row 1: Patient ID, Patient Name, Bill Date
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
        
        # Bill date
        tk.Label(row1_frame, text="Bill Date:*", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white'], fg=COLORS['danger']).grid(row=0, column=4, padx=(0, 10), sticky='e')
        
        self.form_entries['bill_date'] = tk.Entry(row1_frame, 
                                                 font=('Segoe UI', 11), 
                                                 width=12, 
                                                 relief='solid', bd=1)
        self.form_entries['bill_date'].grid(row=0, column=5, padx=(0, 20))
        
        # Set today's date by default
        today = datetime.now().strftime("%Y-%m-%d")
        self.form_entries['bill_date'].insert(0, today)
        
        # Row 2: Amount, Tax, Payment Method
        row2_frame = tk.Frame(fields_frame, bg=COLORS['white'])
        row2_frame.pack(fill='x', pady=(0, 10))
        
        # Amount
        tk.Label(row2_frame, text="Amount (₹):*", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white'], fg=COLORS['danger']).grid(row=0, column=0, padx=(0, 10), sticky='e')
        
        self.form_entries['amount'] = tk.Entry(row2_frame, 
                                              font=('Segoe UI', 11), 
                                              width=12, 
                                              relief='solid', bd=1)
        self.form_entries['amount'].grid(row=0, column=1, padx=(0, 20))
        
        # Tax amount
        tk.Label(row2_frame, text="Tax (₹):", 
                font=('Segoe UI', 11), 
                bg=COLORS['white']).grid(row=0, column=2, padx=(0, 10), sticky='e')
        
        self.form_entries['tax'] = tk.Entry(row2_frame, 
                                           font=('Segoe UI', 11), 
                                           width=12, 
                                           relief='solid', bd=1)
        self.form_entries['tax'].grid(row=0, column=3, padx=(0, 20))
        self.form_entries['tax'].insert(0, "0")
        
        # Payment method
        tk.Label(row2_frame, text="Payment Method:", 
                font=('Segoe UI', 11), 
                bg=COLORS['white']).grid(row=0, column=4, padx=(0, 10), sticky='e')
        
        self.payment_method_var = tk.StringVar()
        payment_combo = ttk.Combobox(row2_frame, 
                                    textvariable=self.payment_method_var,
                                    values=["Cash", "Card", "UPI", "Bank Transfer", "Cheque"],
                                    width=15)
        payment_combo.grid(row=0, column=5, padx=(0, 20))
        self.form_entries['payment_method'] = payment_combo
        
        # Total amount (calculated)
        tk.Label(row2_frame, text="Total (₹):", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white']).grid(row=0, column=6, padx=(0, 10), sticky='e')
        
        self.total_var = tk.StringVar()
        total_label = tk.Label(row2_frame, 
                              textvariable=self.total_var,
                              font=('Segoe UI', 11, 'bold'), 
                              bg=COLORS['white'], fg=COLORS['success'])
        total_label.grid(row=0, column=7)
        
        # Bind calculation events
        self.form_entries['amount'].bind('<KeyRelease>', self.calculate_total)
        self.form_entries['tax'].bind('<KeyRelease>', self.calculate_total)
        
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
        self.create_billing_buttons(fields_frame)
        
    def calculate_total(self, event=None):
        """Calculate total amount including tax"""
        try:
            amount = float(self.form_entries['amount'].get() or 0)
            tax = float(self.form_entries['tax'].get() or 0)
            total = amount + tax
            self.total_var.set(f"₹{total:.2f}")
        except ValueError:
            self.total_var.set("₹0.00")
            
    def create_billing_buttons(self, parent):
        """Create billing form buttons"""
        button_frame = tk.Frame(parent, bg=COLORS['white'])
        button_frame.pack(fill='x', pady=(10, 0))
        
        # Create bill button
        create_btn = tk.Button(button_frame, 
                              text="💰 Create Bill",
                              font=('Segoe UI', 11, 'bold'),
                              bg=COLORS['success'], fg='white',
                              relief='flat', padx=20,
                              command=self.create_bill)
        create_btn.pack(side='left', padx=(0, 10))
        
        # Clear form button
        clear_btn = tk.Button(button_frame, 
                             text="🗑️ Clear Form",
                             font=('Segoe UI', 11),
                             bg=COLORS['warning'], fg='white',
                             relief='flat', padx=20,
                             command=self.clear_billing_form)
        clear_btn.pack(side='left', padx=(0, 10))
        
        # Quick bill button (with preset amount)
        quick_btn = tk.Button(button_frame, 
                             text="⚡ Quick Bill (₹500)",
                             font=('Segoe UI', 11),
                             bg=COLORS['primary'], fg='white',
                             relief='flat', padx=20,
                             command=self.quick_bill)
        quick_btn.pack(side='left', padx=(0, 10))
        
        # Update payment status button (for selected bill)
        update_btn = tk.Button(button_frame, 
                              text="💳 Update Payment",
                              font=('Segoe UI', 11),
                              bg=COLORS['secondary'], fg='white',
                              relief='flat', padx=20,
                              command=self.update_payment_status)
        update_btn.pack(side='right')
        
    def create_bills_list(self, parent):
        """Create bills list display"""
        list_frame = create_data_frame(parent, "📋 Billing Records")
        list_frame.pack(fill='both', expand=True)
        
        tree_container = tk.Frame(list_frame, bg=COLORS['white'])
        tree_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Define columns
        columns = ("ID", "Patient", "Date", "Amount", "Tax", "Total", "Status", "Payment Method", "Notes")
        self.bills_tree = ttk.Treeview(tree_container, 
                                      columns=columns, 
                                      show="headings", 
                                      height=12,
                                      style='Modern.Treeview')
        
        # Configure columns
        column_configs = {
            "ID": (50, 'center'),
            "Patient": (150, 'w'),
            "Date": (100, 'center'),
            "Amount": (100, 'center'),
            "Tax": (80, 'center'),
            "Total": (100, 'center'),
            "Status": (100, 'center'),
            "Payment Method": (120, 'center'),
            "Notes": (200, 'w')
        }
        
        for col, (width, anchor) in column_configs.items():
            self.bills_tree.heading(col, text=col)
            self.bills_tree.column(col, width=width, anchor=anchor)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_container, orient="vertical", command=self.bills_tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_container, orient="horizontal", command=self.bills_tree.xview)
        
        self.bills_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.bills_tree.pack(side="left", fill="both", expand=True)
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
    
    def create_bill(self):
        """Create a new bill"""
        # Get form data
        patient_id = self.form_entries['patient_id'].get().strip()
        bill_date = self.form_entries['bill_date'].get().strip()
        amount = self.form_entries['amount'].get().strip()
        tax = self.form_entries['tax'].get().strip()
        payment_method = self.payment_method_var.get().strip()
        notes = self.form_entries['notes'].get().strip()
        
        # Validation
        if not all([patient_id, bill_date, amount]):
            messagebox.showwarning("Validation Error", "Please fill all required fields (marked with *)!")
            return
        
        try:
            patient_id = int(patient_id)
            amount = float(amount)
            tax = float(tax or 0)
        except ValueError:
            messagebox.showerror("Input Error", "Patient ID, Amount, and Tax must be valid numbers!")
            return
        
        # Validate date format
        try:
            datetime.strptime(bill_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Date Error", "Please enter date in YYYY-MM-DD format!")
            return
        
        # Calculate total
        total_amount = amount + tax
        
        # Verify patient exists
        patient_query = "SELECT name FROM patients WHERE id = ?"
        patient_result = execute_query(patient_query, (patient_id,))
        if not patient_result:
            messagebox.showerror("Patient Error", "Patient ID not found!")
            return
        
        # Insert bill
        insert_query = """
        INSERT INTO bills (patient_id, bill_date, amount, tax_amount, total_amount, 
                          payment_method, notes) 
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        
        try:
            execute_update(insert_query, (patient_id, bill_date, amount, tax, 
                                        total_amount, payment_method, notes))
            messagebox.showinfo("Bill Created", 
                               f"Bill created successfully!\n\n"
                               f"Patient: {patient_result[0][0]}\n"
                               f"Amount: ₹{amount:.2f}\n"
                               f"Tax: ₹{tax:.2f}\n"
                               f"Total: ₹{total_amount:.2f}")
            self.clear_billing_form()
            self.refresh_bills()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to create bill: {str(e)}")
    
    def quick_bill(self):
        """Create a quick bill with preset amount"""
        patient_id = self.form_entries['patient_id'].get().strip()
        if not patient_id:
            messagebox.showwarning("Input Error", "Please enter a Patient ID first!")
            return
        
        # Set quick bill amount
        self.form_entries['amount'].delete(0, 'end')
        self.form_entries['amount'].insert(0, "500")
        self.calculate_total()
        
        messagebox.showinfo("Quick Bill", "Quick bill amount set to ₹500. Review and click 'Create Bill' to confirm.")
    
    def clear_billing_form(self):
        """Clear the billing form"""
        self.form_entries['patient_id'].delete(0, 'end')
        self.patient_name_var.set("")
        self.form_entries['bill_date'].delete(0, 'end')
        self.form_entries['bill_date'].insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.form_entries['amount'].delete(0, 'end')
        self.form_entries['tax'].delete(0, 'end')
        self.form_entries['tax'].insert(0, "0")
        self.payment_method_var.set("")
        self.form_entries['notes'].delete(0, 'end')
        self.total_var.set("₹0.00")
        self.form_entries['patient_id'].focus()
    
    def refresh_bills(self, bills=None):
        """Refresh the bills list"""
        # Clear existing items
        for item in self.bills_tree.get_children():
            self.bills_tree.delete(item)
        
        # Get bills from database if not provided
        if bills is None:
            query = """
            SELECT b.id, p.name, b.bill_date, b.amount, b.tax_amount, 
                   b.total_amount, b.status, b.payment_method, b.notes
            FROM bills b 
            JOIN patients p ON b.patient_id = p.id 
            ORDER BY b.bill_date DESC, b.created_at DESC
            """
            bills = execute_query(query)
        
        # Populate treeview
        for bill in bills:
            display_data = (
                bill[0],  # ID
                bill[1],  # Patient Name
                bill[2],  # Bill Date
                f"₹{bill[3]:.2f}",  # Amount
                f"₹{bill[4]:.2f}" if bill[4] else "₹0.00",  # Tax
                f"₹{bill[5]:.2f}",  # Total
                bill[6],  # Status
                bill[7] if bill[7] else "N/A",  # Payment Method
                bill[8] if bill[8] else ""  # Notes
            )
            
            # Color coding based on status
            tags = ()
            if bill[6] == 'Paid':
                tags = ('paid',)
            elif bill[6] == 'Overdue':
                tags = ('overdue',)
            elif bill[6] == 'Cancelled':
                tags = ('cancelled',)
            
            self.bills_tree.insert("", "end", values=display_data, tags=tags)
        
        # Configure row colors
        self.bills_tree.tag_configure('paid', background='#E8F5E8')
        self.bills_tree.tag_configure('overdue', background='#FFEBEE')
        self.bills_tree.tag_configure('cancelled', background='#FFF4E6')
    
    def search_bills(self):
        """Search bills based on criteria"""
        search_term = self.search_var.get().strip()
        status_filter = self.status_filter_var.get()
        date_from = self.date_from_var.get().strip()
        
        # Build query
        query = """
        SELECT b.id, p.name, b.bill_date, b.amount, b.tax_amount, 
               b.total_amount, b.status, b.payment_method, b.notes
        FROM bills b 
        JOIN patients p ON b.patient_id = p.id 
        WHERE 1=1
        """
        params = []
        
        # Add search term filter
        if search_term:
            query += " AND p.name LIKE ?"
            params.append(f"%{search_term}%")
        
        # Add status filter
        if status_filter != "All":
            query += " AND b.status = ?"
            params.append(status_filter)
        
        # Add date filter
        if date_from:
            query += " AND b.bill_date >= ?"
            params.append(date_from)
        
        query += " ORDER BY b.bill_date DESC, b.created_at DESC"
        
        # Execute query and refresh display
        bills = execute_query(query, params)
        self.refresh_bills(bills)
        
        # Show results count
        count = len(bills)
        total_amount = sum(bill[5] for bill in bills)
        messagebox.showinfo("Search Results", 
                          f"Found {count} bill(s) matching your criteria.\n"
                          f"Total Amount: ₹{total_amount:.2f}")
    
    def show_pending_bills(self):
        """Show only pending bills"""
        self.status_filter_var.set("Pending")
        self.search_var.set("")
        self.date_from_var.set("")
        self.search_bills()
    
    def show_overdue_bills(self):
        """Show overdue bills"""
        # For demo purposes, we'll show bills older than 30 days as overdue
        from datetime import datetime, timedelta
        
        thirty_days_ago = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        
        query = """
        SELECT b.id, p.name, b.bill_date, b.amount, b.tax_amount, 
               b.total_amount, b.status, b.payment_method, b.notes
        FROM bills b 
        JOIN patients p ON b.patient_id = p.id 
        WHERE b.status = 'Pending' AND b.bill_date <= ?
        ORDER BY b.bill_date ASC
        """
        
        overdue_bills = execute_query(query, (thirty_days_ago,))
        
        # Update status to overdue in database
        for bill in overdue_bills:
            execute_update("UPDATE bills SET status = 'Overdue' WHERE id = ?", (bill[0],))
        
        self.refresh_bills()
        
        count = len(overdue_bills)
        if count > 0:
            messagebox.showwarning("Overdue Bills", f"Found {count} overdue bill(s)!")
        else:
            messagebox.showinfo("No Overdue Bills", "No overdue bills found.")
    
    def update_payment_status(self):
        """Update payment status of selected bill"""
        selected_item = self.bills_tree.selection()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a bill to update payment status.")
            return
        
        # Get bill data
        bill_data = self.bills_tree.item(selected_item[0])['values']
        bill_id = bill_data[0]
        patient_name = bill_data[1]
        current_status = bill_data[6]
        total_amount = bill_data[5]
        
        # Payment status update dialog
        payment_window = tk.Toplevel(self)
        payment_window.title("Update Payment Status")
        payment_window.geometry("450x300")
        payment_window.configure(bg=COLORS['white'])
        payment_window.transient(self)
        payment_window.grab_set()
        
        # Center the window
        payment_window.update_idletasks()
        x = (payment_window.winfo_screenwidth() // 2) - (450 // 2)
        y = (payment_window.winfo_screenheight() // 2) - (300 // 2)
        payment_window.geometry(f"450x300+{x}+{y}")
        
        # Content
        tk.Label(payment_window, 
                text=f"Update Payment for: {patient_name}",
                font=('Segoe UI', 14, 'bold'),
                bg=COLORS['white']).pack(pady=20)
        
        tk.Label(payment_window, 
                text=f"Total Amount: {total_amount}",
                font=('Segoe UI', 12, 'bold'),
                bg=COLORS['white'], fg=COLORS['success']).pack(pady=5)
        
        tk.Label(payment_window, 
                text=f"Current Status: {current_status}",
                font=('Segoe UI', 11),
                bg=COLORS['white']).pack(pady=5)
        
        # New status
        tk.Label(payment_window, 
                text="New Status:",
                font=('Segoe UI', 11, 'bold'),
                bg=COLORS['white']).pack(pady=(20, 5))
        
        new_status_var = tk.StringVar(value=current_status)
        status_combo = ttk.Combobox(payment_window,
                                   textvariable=new_status_var,
                                   values=["Pending", "Paid", "Overdue", "Cancelled"],
                                   state="readonly")
        status_combo.pack(pady=5)
        
        # Payment method
        tk.Label(payment_window, 
                text="Payment Method:",
                font=('Segoe UI', 11, 'bold'),
                bg=COLORS['white']).pack(pady=(20, 5))
        
        payment_method_var = tk.StringVar()
        method_combo = ttk.Combobox(payment_window,
                                   textvariable=payment_method_var,
                                   values=["Cash", "Card", "UPI", "Bank Transfer", "Cheque"])
        method_combo.pack(pady=5)
        
        # Buttons
        button_frame = tk.Frame(payment_window, bg=COLORS['white'])
        button_frame.pack(pady=30)
        
        def update_payment():
            new_status = new_status_var.get()
            payment_method = payment_method_var.get()
            
            if new_status == current_status:
                messagebox.showinfo("No Change", "Status is already set to this value.")
                return
            
            # Update in database
            update_query = "UPDATE bills SET status = ?, payment_method = ? WHERE id = ?"
            execute_update(update_query, (new_status, payment_method, bill_id))
            
            messagebox.showinfo("Payment Updated", 
                              f"Payment status updated to '{new_status}' successfully!")
            payment_window.destroy()
            self.refresh_bills()
        
        tk.Button(button_frame,
                 text="💳 Update Payment",
                 font=('Segoe UI', 11, 'bold'),
                 bg=COLORS['success'], fg='white',
                 relief='flat', padx=20,
                 command=update_payment).pack(side='left', padx=10)
        
        tk.Button(button_frame,
                 text="❌ Cancel",
                 font=('Segoe UI', 11),
                 bg=COLORS['danger'], fg='white',
                 relief='flat', padx=20,
                 command=payment_window.destroy).pack(side='left')
