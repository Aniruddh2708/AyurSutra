"""
AyurSutra – Panchakarma Management System
Main Application Entry Point

Team Lead: Aniruddh Negi
Created: October 2025
"""

import tkinter as tk
from tkinter import ttk
from database import init_db
from auth import AuthManager
from patient_module import PatientTab
from schedule_module import ScheduleTab
from progress_module import ProgressTab
from billing_module import BillingTab
from inventory_module import InventoryTab
from ui_styles import COLORS, setup_styles

class AyurSutraApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🕉️ AyurSutra - Panchakarma Management System")
        self.geometry("1400x800")
        self.configure(bg=COLORS['background'])
        self.resizable(True, True)
        
        # Initialize database
        init_db()
        
        # Setup styling
        setup_styles(self)
        
        # Initialize authentication
        self.auth_manager = AuthManager(self)
        self.current_user = None
        
        # Show login screen
        self.auth_manager.show_login()

    def start_dashboard(self, username, role):
        """Start the main dashboard after successful login"""
        self.current_user = {'username': username, 'role': role}
        self.build_dashboard()

    def build_dashboard(self):
        """Build the main dashboard with all tabs"""
        # Clear any existing widgets
        for widget in self.winfo_children():
            widget.destroy()

        # Header
        self.create_header()
        
        # Main content with tabs
        self.notebook = ttk.Notebook(self, style='Modern.TNotebook')
        self.notebook.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Add all tabs
        PatientTab(self.notebook)
        ScheduleTab(self.notebook) 
        ProgressTab(self.notebook)
        BillingTab(self.notebook)
        InventoryTab(self.notebook)

    def create_header(self):
        """Create the header with user info and logout"""
        header_frame = tk.Frame(self, bg=COLORS['primary'], height=70)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)

        # Welcome message
        welcome_label = tk.Label(
            header_frame, 
            text=f"👋 Welcome, {self.current_user['username']}!",
            font=('Segoe UI', 16, 'bold'),
            bg=COLORS['primary'], 
            fg='white'
        )
        welcome_label.pack(side='left', padx=30, pady=20)

        # Logout button
        logout_btn = tk.Button(
            header_frame, 
            text="🚪 Logout",
            font=('Segoe UI', 12, 'bold'),
            bg=COLORS['danger'], 
            fg='white',
            relief='flat',
            padx=20,
            command=self.logout
        )
        logout_btn.pack(side='right', padx=30, pady=20)

    def logout(self):
        """Logout and return to login screen"""
        self.current_user = None
        self.auth_manager.show_login()

if __name__ == "__main__":
    app = AyurSutraApp()
    app.mainloop()


