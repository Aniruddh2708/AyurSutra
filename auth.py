"""
Authentication System
Team Member: Aniruddh Negi (Team Lead)
Responsibilities: User login/logout, session management
"""

import tkinter as tk
from tkinter import messagebox
from database import execute_query
from ui_styles import COLORS

class AuthManager:
    def __init__(self, app):
        self.app = app
        self.login_frame = None
        
    def show_login(self):
        """Display the login screen"""
        # Clear existing widgets
        for widget in self.app.winfo_children():
            widget.destroy()
            
        # Create main login container
        self.login_frame = tk.Frame(self.app, bg=COLORS['background'])
        self.login_frame.pack(expand=True, fill='both')
        
        # Create title section
        title_frame = tk.Frame(self.login_frame, bg=COLORS['primary'], height=120)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        
        # Main title
        title_label = tk.Label(
            title_frame,
            text="🕉️ AyurSutra",
            font=('Segoe UI', 32, 'bold'),
            bg=COLORS['primary'],
            fg='white'
        )
        title_label.pack(pady=(25, 5))
        
        # Subtitle
        subtitle_label = tk.Label(
            title_frame,
            text="Panchakarma Management System",
            font=('Segoe UI', 14),
            bg=COLORS['primary'],
            fg=COLORS['light']
        )
        subtitle_label.pack()
        
        # Create login form
        self.create_login_form()
        
    def create_login_form(self):
        """Create the login form"""
        # Form container
        form_container = tk.Frame(self.login_frame, bg=COLORS['background'])
        form_container.pack(expand=True)
        
        # Login form frame
        form_frame = tk.Frame(form_container, bg='white', relief='solid', bd=2, padx=40, pady=40)
        form_frame.pack()
        
        # Form title
        form_title = tk.Label(
            form_frame,
            text="🔐 Please Login to Continue",
            font=('Segoe UI', 18, 'bold'),
            bg='white',
            fg=COLORS['text']
        )
        form_title.grid(row=0, column=0, columnspan=2, pady=(0, 30))
        
        # Username field
        tk.Label(
            form_frame,
            text="Username:",
            font=('Segoe UI', 12, 'bold'),
            bg='white',
            fg=COLORS['text']
        ).grid(row=1, column=0, padx=(0, 20), pady=15, sticky='e')
        
        self.username_entry = tk.Entry(
            form_frame,
            font=('Segoe UI', 12),
            width=25,
            relief='solid',
            bd=1
        )
        self.username_entry.grid(row=1, column=1, pady=15)
        
        # Password field
        tk.Label(
            form_frame,
            text="Password:",
            font=('Segoe UI', 12, 'bold'),
            bg='white',
            fg=COLORS['text']
        ).grid(row=2, column=0, padx=(0, 20), pady=15, sticky='e')
        
        self.password_entry = tk.Entry(
            form_frame,
            font=('Segoe UI', 12),
            width=25,
            show="*",
            relief='solid',
            bd=1
        )
        self.password_entry.grid(row=2, column=1, pady=15)
        
        # Login button
        login_button = tk.Button(
            form_frame,
            text="🚀 Login",
            font=('Segoe UI', 12, 'bold'),
            bg=COLORS['primary'],
            fg='white',
            width=20,
            height=2,
            relief='flat',
            command=self.authenticate
        )
        login_button.grid(row=3, column=0, columnspan=2, pady=(30, 20))
        
        # Default credentials info
        info_label = tk.Label(
            form_container,
            text="💡 Default Login: admin / admin123",
            font=('Segoe UI', 11, 'italic'),
            bg=COLORS['background'],
            fg=COLORS['text']
        )
        info_label.pack(pady=20)
        
        # Bind Enter key to login
        self.password_entry.bind('<Return>', lambda e: self.authenticate())
        
    def authenticate(self):
        """Authenticate user credentials"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showwarning("Input Error", "Please enter both username and password!")
            return
        
        # Query database for user
        query = "SELECT username, role FROM users WHERE username=? AND password=?"
        result = execute_query(query, (username, password))
        
        if result:
            user_data = result[0]
            messagebox.showinfo("Login Successful", f"Welcome, {user_data[0]}!")
            self.app.start_dashboard(user_data[0], user_data[1])
        else:
            messagebox.showerror("Login Failed", "Invalid username or password!")
            self.password_entry.delete(0, 'end')
