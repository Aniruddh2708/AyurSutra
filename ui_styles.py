import tkinter as tk
from tkinter import ttk

"""
UI Styling and Constants
Shared by all team members for consistent design
"""

# Professional color scheme
COLORS = {
    'primary': '#2C3E50',
    'secondary': '#3498DB',
    'success': '#27AE60',
    'warning': '#F39C12',
    'danger': '#E74C3C',
    'background': '#ECF0F1',
    'white': '#FFFFFF',
    'dark': '#2C3E50',
    'light': '#BDC3C7',
    'text': '#2C3E50'
}

def setup_styles(root):
    """Setup professional styling for the application"""
    style = ttk.Style()
    style.theme_use('clam')
    # [existing style configurations...]


def create_section_header(parent, text):
    """Create a standardized section header"""
    header = tk.Frame(parent, bg=COLORS['primary'], height=50)
    header.pack(fill='x', pady=(0, 15))
    header.pack_propagate(False)

    label = tk.Label(
        header,
        text=text,
        font=('Segoe UI', 16, 'bold'),
        bg=COLORS['primary'],
        fg='white'
    )
    label.pack(pady=12)
    return header

def create_form_frame(parent, title):
    """Create a standardized form frame"""
    frame = tk.LabelFrame(
        parent,
        text=title,
        font=('Segoe UI', 12, 'bold'),
        bg=COLORS['white'],
        fg=COLORS['text'],
        relief='solid',
        bd=1,
        padx=10,
        pady=10
    )
    return frame

def create_data_frame(parent, title):
    """Create a standardized data display frame"""
    frame = tk.LabelFrame(
        parent,
        text=title,
        font=('Segoe UI', 12, 'bold'),
        bg=COLORS['white'],
        fg=COLORS['text'],
        relief='solid',
        bd=1
    )
    return frame
