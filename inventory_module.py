"""
Inventory Management Module
Team Member: Aditya Mastwal
Responsibilities: Stock management, supplier tracking, low stock alerts
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import execute_query, execute_update
from ui_styles import COLORS, create_section_header, create_form_frame, create_data_frame

class InventoryTab(ttk.Frame):
    def __init__(self, container):
        super().__init__(container)
        container.add(self, text="📦 Inventory")
        self.build_ui()
        
    def build_ui(self):
        """Build the inventory management interface"""
        # Main container
        main_container = tk.Frame(self, bg=COLORS['background'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Section header
        create_section_header(main_container, "📦 Inventory & Stock Management")
        
        # Search and filter section
        self.create_search_section(main_container)
        
        # Inventory form
        self.create_inventory_form(main_container)
        
        # Inventory list
        self.create_inventory_list(main_container)
        
        # Load initial data
        self.refresh_inventory()
        
    def create_search_section(self, parent):
        """Create search and filter controls"""
        search_frame = create_form_frame(parent, "🔍 Search & Filter Inventory")
        search_frame.pack(fill='x', pady=(0, 15))
        
        controls_frame = tk.Frame(search_frame, bg=COLORS['white'])
        controls_frame.pack(fill='x', pady=10)
        
        # Search by item name
        tk.Label(controls_frame, text="Item Name:", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(controls_frame, 
                               textvariable=self.search_var,
                               font=('Segoe UI', 11), 
                               width=25, 
                               relief='solid', bd=1)
        search_entry.pack(side='left', padx=(0, 15))
        
        # Category filter
        tk.Label(controls_frame, text="Category:", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.category_filter_var = tk.StringVar(value="All")
        category_combo = ttk.Combobox(controls_frame, 
                                     textvariable=self.category_filter_var,
                                     values=["All", "Oils", "Medicines", "Equipment", "Supplies", "Other"],
                                     state="readonly", width=12)
        category_combo.pack(side='left', padx=(0, 15))
        
        # Stock level filter
        tk.Label(controls_frame, text="Stock Level:", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.stock_filter_var = tk.StringVar(value="All")
        stock_combo = ttk.Combobox(controls_frame, 
                                  textvariable=self.stock_filter_var,
                                  values=["All", "In Stock", "Low Stock", "Out of Stock"],
                                  state="readonly", width=12)
        stock_combo.pack(side='left', padx=(0, 15))
        
        # Search button
        search_btn = tk.Button(controls_frame, 
                              text="🔍 Search",
                              font=('Segoe UI', 11, 'bold'),
                              bg=COLORS['secondary'], fg='white',
                              relief='flat', padx=15,
                              command=self.search_inventory)
        search_btn.pack(side='left', padx=(0, 10))
        
        # Low stock alert button
        alert_btn = tk.Button(controls_frame, 
                             text="⚠️ Low Stock Alert",
                             font=('Segoe UI', 11),
                             bg=COLORS['warning'], fg='white',
                             relief='flat', padx=15,
                             command=self.show_low_stock)
        alert_btn.pack(side='left')
        
    def create_inventory_form(self, parent):
        """Create inventory management form"""
        form_frame = create_form_frame(parent, "📝 Add/Update Inventory Item")
        form_frame.pack(fill='x', pady=(0, 15))
        
        fields_frame = tk.Frame(form_frame, bg=COLORS['white'])
        fields_frame.pack(fill='x', pady=10)
        
        self.form_entries = {}
        
        # Row 1: Item Name, Category, Current Stock
        row1_frame = tk.Frame(fields_frame, bg=COLORS['white'])
        row1_frame.pack(fill='x', pady=(0, 10))
        
        # Item name
        tk.Label(row1_frame, text="Item Name:*", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white'], fg=COLORS['danger']).grid(row=0, column=0, padx=(0, 10), sticky='e')
        
        self.form_entries['item_name'] = tk.Entry(row1_frame, 
                                                 font=('Segoe UI', 11), 
                                                 width=25, 
                                                 relief='solid', bd=1)
        self.form_entries['item_name'].grid(row=0, column=1, padx=(0, 20))
        
        # Category
        tk.Label(row1_frame, text="Category:", 
                font=('Segoe UI', 11), 
                bg=COLORS['white']).grid(row=0, column=2, padx=(0, 10), sticky='e')
        
        self.category_var = tk.StringVar()
        category_combo = ttk.Combobox(row1_frame, 
                                     textvariable=self.category_var,
                                     values=["Oils", "Medicines", "Equipment", "Supplies", "Other"],
                                     width=15)
        category_combo.grid(row=0, column=3, padx=(0, 20))
        self.form_entries['category'] = category_combo
        
        # Current stock
        tk.Label(row1_frame, text="Current Stock:*", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white'], fg=COLORS['danger']).grid(row=0, column=4, padx=(0, 10), sticky='e')
        
        self.form_entries['current_stock'] = tk.Entry(row1_frame, 
                                                     font=('Segoe UI', 11), 
                                                     width=12, 
                                                     relief='solid', bd=1)
        self.form_entries['current_stock'].grid(row=0, column=5, padx=(0, 20))
        
        # Row 2: Unit, Min Stock Level, Cost Per Unit
        row2_frame = tk.Frame(fields_frame, bg=COLORS['white'])
        row2_frame.pack(fill='x', pady=(0, 10))
        
        # Unit
        tk.Label(row2_frame, text="Unit:*", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white'], fg=COLORS['danger']).grid(row=0, column=0, padx=(0, 10), sticky='e')
        
        self.unit_var = tk.StringVar()
        unit_combo = ttk.Combobox(row2_frame, 
                                 textvariable=self.unit_var,
                                 values=["pcs", "ml", "gm", "kg", "ltr", "box", "bottle"],
                                 width=10)
        unit_combo.grid(row=0, column=1, padx=(0, 20))
        self.form_entries['unit'] = unit_combo
        
        # Min stock level
        tk.Label(row2_frame, text="Min Stock Level:*", 
                font=('Segoe UI', 11, 'bold'), 
                bg=COLORS['white'], fg=COLORS['danger']).grid(row=0, column=2, padx=(0, 10), sticky='e')
        
        self.form_entries['min_stock'] = tk.Entry(row2_frame, 
                                                 font=('Segoe UI', 11), 
                                                 width=12, 
                                                 relief='solid', bd=1)
        self.form_entries['min_stock'].grid(row=0, column=3, padx=(0, 20))
        
        # Cost per unit
        tk.Label(row2_frame, text="Cost per Unit (₹):", 
                font=('Segoe UI', 11), 
                bg=COLORS['white']).grid(row=0, column=4, padx=(0, 10), sticky='e')
        
        self.form_entries['cost'] = tk.Entry(row2_frame, 
                                            font=('Segoe UI', 11), 
                                            width=12, 
                                            relief='solid', bd=1)
        self.form_entries['cost'].grid(row=0, column=5, padx=(0, 20))
        
        # Row 3: Supplier
        row3_frame = tk.Frame(fields_frame, bg=COLORS['white'])
        row3_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(row3_frame, text="Supplier:", 
                font=('Segoe UI', 11), 
                bg=COLORS['white']).pack(side='left', padx=(0, 10))
        
        self.form_entries['supplier'] = tk.Entry(row3_frame, 
                                                font=('Segoe UI', 11), 
                                                relief='solid', bd=1)
        self.form_entries['supplier'].pack(side='left', fill='x', expand=True, padx=(0, 20))
        
        # Form buttons
        self.create_inventory_buttons(fields_frame)
        
    def create_inventory_buttons(self, parent):
        """Create inventory form buttons"""
        button_frame = tk.Frame(parent, bg=COLORS['white'])
        button_frame.pack(fill='x', pady=(10, 0))
        
        # Add/Update item button
        save_btn = tk.Button(button_frame, 
                            text="💾 Save Item",
                            font=('Segoe UI', 11, 'bold'),
                            bg=COLORS['success'], fg='white',
                            relief='flat', padx=20,
                            command=self.save_inventory_item)
        save_btn.pack(side='left', padx=(0, 10))
        
        # Clear form button
        clear_btn = tk.Button(button_frame, 
                             text="🗑️ Clear Form",
                             font=('Segoe UI', 11),
                             bg=COLORS['warning'], fg='white',
                             relief='flat', padx=20,
                             command=self.clear_inventory_form)
        clear_btn.pack(side='left', padx=(0, 10))
        
        # Update stock button (for selected item)
        update_stock_btn = tk.Button(button_frame, 
                                    text="📦 Update Stock",
                                    font=('Segoe UI', 11),
                                    bg=COLORS['primary'], fg='white',
                                    relief='flat', padx=20,
                                    command=self.update_stock_quantity)
        update_stock_btn.pack(side='left', padx=(0, 10))
        
        # Generate report button
        report_btn = tk.Button(button_frame, 
                              text="📊 Stock Report",
                              font=('Segoe UI', 11),
                              bg=COLORS['secondary'], fg='white',
                              relief='flat', padx=20,
                              command=self.generate_stock_report)
        report_btn.pack(side='right')
        
    def create_inventory_list(self, parent):
        """Create inventory list display"""
        list_frame = create_data_frame(parent, "📋 Current Inventory")
        list_frame.pack(fill='both', expand=True)
        
        tree_container = tk.Frame(list_frame, bg=COLORS['white'])
        tree_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Define columns
        columns = ("ID", "Item Name", "Category", "Stock", "Unit", "Min Level", "Status", "Cost", "Supplier", "Updated")
        self.inventory_tree = ttk.Treeview(tree_container, 
                                          columns=columns, 
                                          show="headings", 
                                          height=12,
                                          style='Modern.Treeview')
        
        # Configure columns
        column_configs = {
            "ID": (50, 'center'),
            "Item Name": (150, 'w'),
            "Category": (100, 'center'),
            "Stock": (80, 'center'),
            "Unit": (60, 'center'),
            "Min Level": (80, 'center'),
            "Status": (100, 'center'),
            "Cost": (80, 'center'),
            "Supplier": (120, 'w'),
            "Updated": (100, 'center')
        }
        
        for col, (width, anchor) in column_configs.items():
            self.inventory_tree.heading(col, text=col)
            self.inventory_tree.column(col, width=width, anchor=anchor)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_container, orient="vertical", command=self.inventory_tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_container, orient="horizontal", command=self.inventory_tree.xview)
        
        self.inventory_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.inventory_tree.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")
        
        # Bind double-click to edit
        self.inventory_tree.bind('<Double-1>', self.edit_selected_item)
        
    def save_inventory_item(self):
        """Save inventory item to database"""
        # Get form data
        item_name = self.form_entries['item_name'].get().strip()
        category = self.category_var.get().strip()
        current_stock = self.form_entries['current_stock'].get().strip()
        unit = self.unit_var.get().strip()
        min_stock = self.form_entries['min_stock'].get().strip()
        cost = self.form_entries['cost'].get().strip()
        supplier = self.form_entries['supplier'].get().strip()
        
        # Validation
        if not all([item_name, current_stock, unit, min_stock]):
            messagebox.showwarning("Validation Error", "Please fill all required fields (marked with *)!")
            return
        
        try:
            current_stock = float(current_stock)
            min_stock = float(min_stock)
            cost = float(cost) if cost else 0
        except ValueError:
            messagebox.showerror("Input Error", "Stock quantities and cost must be valid numbers!")
            return
        
        # Check if item already exists
        existing_query = "SELECT id FROM inventory WHERE item_name = ?"
        existing_result = execute_query(existing_query, (item_name,))
        
        if existing_result:
            # Update existing item
            update_query = """
            UPDATE inventory SET category = ?, current_stock = ?, unit = ?, 
                              min_stock_level = ?, cost_per_unit = ?, supplier = ?, 
                              last_updated = CURRENT_TIMESTAMP 
            WHERE item_name = ?
            """
            execute_update(update_query, (category, current_stock, unit, min_stock, 
                                        cost, supplier, item_name))
            messagebox.showinfo("Item Updated", f"Item '{item_name}' updated successfully!")
        else:
            # Insert new item
            insert_query = """
            INSERT INTO inventory (item_name, category, current_stock, unit, 
                                 min_stock_level, cost_per_unit, supplier) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """
            execute_update(insert_query, (item_name, category, current_stock, unit, 
                                        min_stock, cost, supplier))
            messagebox.showinfo("Item Added", f"Item '{item_name}' added to inventory successfully!")
        
        self.clear_inventory_form()
        self.refresh_inventory()
    
    def clear_inventory_form(self):
        """Clear the inventory form"""
        self.form_entries['item_name'].delete(0, 'end')
        self.category_var.set("")
        self.form_entries['current_stock'].delete(0, 'end')
        self.unit_var.set("")
        self.form_entries['min_stock'].delete(0, 'end')
        self.form_entries['cost'].delete(0, 'end')
        self.form_entries['supplier'].delete(0, 'end')
        self.form_entries['item_name'].focus()
    
    def refresh_inventory(self, items=None):
        """Refresh the inventory list"""
        # Clear existing items
        for item in self.inventory_tree.get_children():
            self.inventory_tree.delete(item)
        
        # Get items from database if not provided
        if items is None:
            query = """
            SELECT id, item_name, category, current_stock, unit, min_stock_level, 
                   cost_per_unit, supplier, DATE(last_updated) as updated_date
            FROM inventory 
            ORDER BY item_name
            """
            items = execute_query(query)
        
        # Populate treeview
        for item in items:
            # Determine stock status
            current_stock = item[3]
            min_level = item[5]
            
            if current_stock <= 0:
                status = "🔴 OUT OF STOCK"
                tags = ('out_of_stock',)
            elif current_stock <= min_level:
                status = "🟡 LOW STOCK"
                tags = ('low_stock',)
            else:
                status = "🟢 IN STOCK"
                tags = ('in_stock',)
            
            display_data = (
                item[0],  # ID
                item[1],  # Item Name
                item[2] if item[2] else "N/A",  # Category
                f"{item[3]:.1f}",  # Current Stock
                item[4],  # Unit
                f"{item[5]:.1f}",  # Min Level
                status,  # Status
                f"₹{item[6]:.2f}" if item[6] else "N/A",  # Cost
                item[7] if item[7] else "N/A",  # Supplier
                item[8]  # Updated Date
            )
            
            self.inventory_tree.insert("", "end", values=display_data, tags=tags)
        
        # Configure row colors
        self.inventory_tree.tag_configure('in_stock', background='#E8F5E8')
        self.inventory_tree.tag_configure('low_stock', background='#FFF9C4')
        self.inventory_tree.tag_configure('out_of_stock', background='#FFEBEE')
    
    def search_inventory(self):
        """Search inventory based on criteria"""
        search_term = self.search_var.get().strip()
        category_filter = self.category_filter_var.get()
        stock_filter = self.stock_filter_var.get()
        
        # Build query
        query = """
        SELECT id, item_name, category, current_stock, unit, min_stock_level, 
               cost_per_unit, supplier, DATE(last_updated) as updated_date
        FROM inventory 
        WHERE 1=1
        """
        params = []
        
        # Add search term filter
        if search_term:
            query += " AND (item_name LIKE ? OR supplier LIKE ?)"
            params.extend([f"%{search_term}%", f"%{search_term}%"])
        
        # Add category filter
        if category_filter != "All":
            query += " AND category = ?"
            params.append(category_filter)
        
        # Execute query first to apply stock level filter
        query += " ORDER BY item_name"
        items = execute_query(query, params)
        
        # Apply stock level filter
        if stock_filter != "All":
            filtered_items = []
            for item in items:
                current_stock = item[3]
                min_level = item[5]
                
                if stock_filter == "In Stock" and current_stock > min_level:
                    filtered_items.append(item)
                elif stock_filter == "Low Stock" and 0 < current_stock <= min_level:
                    filtered_items.append(item)
                elif stock_filter == "Out of Stock" and current_stock <= 0:
                    filtered_items.append(item)
            
            items = filtered_items
        
        # Refresh display
        self.refresh_inventory(items)
        
        # Show results count
        count = len(items)
        messagebox.showinfo("Search Results", f"Found {count} item(s) matching your criteria.")
    
    def show_low_stock(self):
        """Show items with low stock levels"""
        query = """
        SELECT id, item_name, category, current_stock, unit, min_stock_level, 
               cost_per_unit, supplier, DATE(last_updated) as updated_date
        FROM inventory 
        WHERE current_stock <= min_stock_level AND current_stock > 0
        ORDER BY (current_stock - min_stock_level) ASC
        """
        
        low_stock_items = execute_query(query)
        self.refresh_inventory(low_stock_items)
        
        count = len(low_stock_items)
        if count > 0:
            messagebox.showwarning("Low Stock Alert", f"Found {count} item(s) with low stock levels!")
        else:
            messagebox.showinfo("Stock Status", "All items are adequately stocked.")
    
    def edit_selected_item(self, event):
        """Edit selected inventory item"""
        selected_item = self.inventory_tree.selection()
        if not selected_item:
            return
        
        # Get item data
        item_data = self.inventory_tree.item(selected_item[0])['values']
        item_id = item_data[0]
        
        # Get full item details from database
        query = """
        SELECT item_name, category, current_stock, unit, min_stock_level, 
               cost_per_unit, supplier 
        FROM inventory WHERE id = ?
        """
        result = execute_query(query, (item_id,))
        
        if result:
            item_details = result[0]
            
            # Fill form with item data
            self.form_entries['item_name'].delete(0, 'end')
            self.form_entries['item_name'].insert(0, item_details[0])
            
            self.category_var.set(item_details[1] if item_details[1] else "")
            
            self.form_entries['current_stock'].delete(0, 'end')
            self.form_entries['current_stock'].insert(0, str(item_details[2]))
            
            self.unit_var.set(item_details[3])
            
            self.form_entries['min_stock'].delete(0, 'end')
            self.form_entries['min_stock'].insert(0, str(item_details[4]))
            
            self.form_entries['cost'].delete(0, 'end')
            self.form_entries['cost'].insert(0, str(item_details[5]) if item_details[5] else "0")
            
            self.form_entries['supplier'].delete(0, 'end')
            self.form_entries['supplier'].insert(0, item_details[6] if item_details[6] else "")
            
            messagebox.showinfo("Edit Mode", f"Item '{item_details[0]}' loaded for editing. Make changes and click 'Save Item'.")
    
    def update_stock_quantity(self):
        """Update stock quantity for selected item"""
        selected_item = self.inventory_tree.selection()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select an item to update stock quantity.")
            return
        
        # Get item data
        item_data = self.inventory_tree.item(selected_item[0])['values']
        item_id = item_data[0]
        item_name = item_data[1]
        current_stock = float(item_data[3])
        
        # Stock update dialog
        stock_window = tk.Toplevel(self)
        stock_window.title(f"Update Stock - {item_name}")
        stock_window.geometry("400x250")
        stock_window.configure(bg=COLORS['white'])
        stock_window.transient(self)
        stock_window.grab_set()
        
        # Center the window
        stock_window.update_idletasks()
        x = (stock_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (stock_window.winfo_screenheight() // 2) - (250 // 2)
        stock_window.geometry(f"400x250+{x}+{y}")
        
        # Content
        tk.Label(stock_window, 
                text=f"Update Stock for: {item_name}",
                font=('Segoe UI', 14, 'bold'),
                bg=COLORS['white']).pack(pady=20)
        
        tk.Label(stock_window, 
                text=f"Current Stock: {current_stock}",
                font=('Segoe UI', 12),
                bg=COLORS['white']).pack(pady=5)
        
        # Stock adjustment options
        adjustment_frame = tk.Frame(stock_window, bg=COLORS['white'])
        adjustment_frame.pack(pady=20)
        
        tk.Label(adjustment_frame, 
                text="Adjustment Type:",
                font=('Segoe UI', 11, 'bold'),
                bg=COLORS['white']).pack(pady=(0, 5))
        
        adjustment_var = tk.StringVar(value="Add")
        adjustment_combo = ttk.Combobox(adjustment_frame,
                                       textvariable=adjustment_var,
                                       values=["Add", "Remove", "Set To"],
                                       state="readonly")
        adjustment_combo.pack(pady=5)
        
        tk.Label(adjustment_frame, 
                text="Quantity:",
                font=('Segoe UI', 11, 'bold'),
                bg=COLORS['white']).pack(pady=(10, 5))
        
        quantity_entry = tk.Entry(adjustment_frame,
                                 font=('Segoe UI', 11),
                                 width=15,
                                 relief='solid', bd=1)
        quantity_entry.pack(pady=5)
        
        # Buttons
        button_frame = tk.Frame(stock_window, bg=COLORS['white'])
        button_frame.pack(pady=20)
        
        def update_stock():
            try:
                adjustment_type = adjustment_var.get()
                quantity = float(quantity_entry.get().strip())
                
                if adjustment_type == "Add":
                    new_stock = current_stock + quantity
                elif adjustment_type == "Remove":
                    new_stock = max(0, current_stock - quantity)
                else:  # Set To
                    new_stock = max(0, quantity)
                
                # Update in database
                update_query = """
                UPDATE inventory SET current_stock = ?, last_updated = CURRENT_TIMESTAMP 
                WHERE id = ?
                """
                execute_update(update_query, (new_stock, item_id))
                
                messagebox.showinfo("Stock Updated", 
                                  f"Stock updated successfully!\n"
                                  f"Previous: {current_stock}\n"
                                  f"Current: {new_stock}")
                stock_window.destroy()
                self.refresh_inventory()
                
            except ValueError:
                messagebox.showerror("Input Error", "Please enter a valid quantity!")
        
        tk.Button(button_frame,
                 text="📦 Update Stock",
                 font=('Segoe UI', 11, 'bold'),
                 bg=COLORS['success'], fg='white',
                 relief='flat', padx=20,
                 command=update_stock).pack(side='left', padx=10)
        
        tk.Button(button_frame,
                 text="❌ Cancel",
                 font=('Segoe UI', 11),
                 bg=COLORS['danger'], fg='white',
                 relief='flat', padx=20,
                 command=stock_window.destroy).pack(side='left')
    
    def generate_stock_report(self):
        """Generate a comprehensive stock report"""
        # Get all inventory data
        query = """
        SELECT item_name, category, current_stock, unit, min_stock_level, 
               cost_per_unit, supplier, last_updated
        FROM inventory 
        ORDER BY category, item_name
        """
        all_items = execute_query(query)
        
        if not all_items:
            messagebox.showinfo("No Data", "No inventory items found.")
            return
        
        # Create report window
        report_window = tk.Toplevel(self)
        report_window.title("📊 Stock Report")
        report_window.geometry("900x600")
        report_window.configure(bg=COLORS['white'])
        
        # Center the window
        report_window.update_idletasks()
        x = (report_window.winfo_screenwidth() // 2) - (900 // 2)
        y = (report_window.winfo_screenheight() // 2) - (600 // 2)
        report_window.geometry(f"900x600+{x}+{y}")
        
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
                text=f"📊 Stock Report - {datetime.now().strftime('%Y-%m-%d')}",
                font=('Segoe UI', 18, 'bold'),
                bg=COLORS['primary'], fg='white').pack(pady=20)
        
        # Summary statistics
        total_items = len(all_items)
        low_stock_items = [item for item in all_items if item[2] <= item[4]]
        out_of_stock_items = [item for item in all_items if item[2] <= 0]
        total_value = sum(item[2] * (item[5] or 0) for item in all_items)
        
        summary_frame = create_form_frame(scrollable_frame, "📈 Summary Statistics")
        summary_frame.pack(fill='x', pady=(0, 20))
        
        summary_content = tk.Frame(summary_frame, bg=COLORS['white'])
        summary_content.pack(fill='x', padx=10, pady=10)
        
        summary_text = f"""
Total Items: {total_items}
Low Stock Items: {len(low_stock_items)}
Out of Stock Items: {len(out_of_stock_items)}
Total Inventory Value: ₹{total_value:.2f}
        """
        
        tk.Label(summary_content, 
                text=summary_text,
                font=('Segoe UI', 11),
                bg=COLORS['white'],
                justify='left').pack(anchor='w')
        
        # Items by category
        categories = {}
        for item in all_items:
            category = item[1] or 'Uncategorized'
            if category not in categories:
                categories[category] = []
            categories[category].append(item)
        
        for category, items in categories.items():
            category_frame = create_form_frame(scrollable_frame, f"📦 {category} ({len(items)} items)")
            category_frame.pack(fill='x', pady=(0, 15))
            
            category_content = tk.Frame(category_frame, bg=COLORS['white'])
            category_content.pack(fill='x', padx=10, pady=10)
            
            # Create mini table for category items
            for item in items[:10]:  # Show first 10 items
                stock_status = "🔴" if item[2] <= 0 else "🟡" if item[2] <= item[4] else "🟢"
                
                item_text = f"{stock_status} {item[0]} - Stock: {item[2]:.1f} {item[3]} (Min: {item[4]:.1f})"
                if item[5]:
                    item_text += f" - Value: ₹{item[2] * item[5]:.2f}"
                
                tk.Label(category_content, 
                        text=item_text,
                        font=('Segoe UI', 10),
                        bg=COLORS['white'],
                        anchor='w').pack(fill='x', pady=1)
            
            if len(items) > 10:
                tk.Label(category_content, 
                        text=f"... and {len(items) - 10} more items",
                        font=('Segoe UI', 10, 'italic'),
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
