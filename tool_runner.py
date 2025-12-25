import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import time
from wifi_deauth_tool import WiFiDeauthTool

class WiFiDeauthGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("WiFi Deauthentication Tool")
        self.root.geometry("800x600")
        self.root.resizable(False, False)
        
        # Initialize tool
        self.tool = WiFiDeauthTool()
        self.wifi_networks = {}
        
        # Setup GUI
        self.setup_ui()
        
        # Check for admin privileges
        self.check_privileges()
        
    def check_privileges(self):
        """Check if running with admin privileges"""
        import os
        if os.name == 'posix':
            if os.geteuid() != 0:
                messagebox.showwarning(
                    "Warning", 
                    "This tool requires root/administrator privileges to work properly!\n\n"
                    "Please run with sudo on Linux or as Administrator on Windows."
                )
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(
            main_frame, 
            text="WiFi Deauthentication Tool", 
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Buttons Frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=1, column=0, columnspan=3, pady=(0, 10))
        
        # Discover Networks Button
        self.discover_btn = ttk.Button(
            button_frame,
            text="🔍 Discover WiFi Networks",
            command=self.discover_networks,
            width=25
        )
        self.discover_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Stop Attack Button
        self.stop_btn = ttk.Button(
            button_frame,
            text="⏹️ Stop Attack",
            command=self.stop_attack,
            width=25,
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT)
        
        # Network List Frame
        list_frame = ttk.LabelFrame(main_frame, text="Discovered Networks", padding="10")
        list_frame.grid(row=2, column=0, columnspan=3, pady=(0, 10), sticky=(tk.W, tk.E))
        
        # Treeview for networks
        columns = ('Serial', 'SSID', 'BSSID', 'Signal')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        # Define headings
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150 if col != 'SSID' else 200)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Attack Control Frame
        attack_frame = ttk.LabelFrame(main_frame, text="Deauthentication Control", padding="10")
        attack_frame.grid(row=3, column=0, columnspan=3, pady=(0, 10), sticky=(tk.W, tk.E))
        
        # Serial Number Input
        ttk.Label(attack_frame, text="Enter Serial Number:").grid(row=0, column=0, padx=(0, 5))
        
        self.serial_var = tk.StringVar()
        self.serial_entry = ttk.Entry(attack_frame, textvariable=self.serial_var, width=10)
        self.serial_entry.grid(row=0, column=1, padx=(0, 10))
        
        # Start Attack Button
        self.start_btn = ttk.Button(
            attack_frame,
            text="⚡ Start Deauthentication",
            command=self.start_attack,
            width=25
        )
        self.start_btn.grid(row=0, column=2, padx=(0, 10))
        
        # Status Label
        self.status_label = ttk.Label(
            attack_frame,
            text="Status: Ready",
            foreground="green"
        )
        self.status_label.grid(row=0, column=3, padx=(10, 0))
        
        # Log Frame
        log_frame = ttk.LabelFrame(main_frame, text="Log Output", padding="10")
        log_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Log Text Area
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            width=70,
            height=10,
            font=("Courier", 10)
        )
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        list_frame.columnconfigure(0, weight=1)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
    def log_message(self, message):
        """Add message to log"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update()
        
    def discover_networks(self):
        """Discover WiFi networks in a separate thread"""
        def worker():
            self.discover_btn.config(state=tk.DISABLED)
            self.log_message("Scanning for WiFi networks...")
            
            # Clear previous results
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Discover networks
            self.wifi_networks = self.tool.discover_wifi()
            
            # Populate tree
            for serial, info in self.wifi_networks.items():
                self.tree.insert('', tk.END, values=(
                    info['serial'],
                    info['ssid'],
                    info['bssid'],
                    info['signal']
                ))
            
            self.log_message(f"Found {len(self.wifi_networks)} network(s)")
            self.discover_btn.config(state=tk.NORMAL)
            
        # Run in thread to prevent GUI freeze
        threading.Thread(target=worker, daemon=True).start()
        
    def start_attack(self):
        """Start deauthentication attack"""
        try:
            serial = int(self.serial_var.get())
            
            if serial not in self.wifi_networks:
                messagebox.showerror("Error", "Invalid serial number!")
                return
            
            # Get selected network info
            target = self.wifi_networks[serial]
            
            # Confirm with user
            confirm = messagebox.askyesno(
                "Confirm Attack",
                f"Start deauthentication attack on:\n\n"
                f"SSID: {target['ssid']}\n"
                f"BSSID: {target['bssid']}\n\n"
                f"Only use on networks you own or have permission to test!"
            )
            
            if not confirm:
                return
            
            # Start attack
            success, message = self.tool.start_deauth(serial, self.wifi_networks)
            
            if success:
                self.log_message(f"Started attack on {target['ssid']}")
                self.status_label.config(text="Status: Attacking", foreground="red")
                self.start_btn.config(state=tk.DISABLED)
                self.stop_btn.config(state=tk.NORMAL)
                self.discover_btn.config(state=tk.DISABLED)
            else:
                messagebox.showerror("Error", message)
                
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid serial number!")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            
    def stop_attack(self):
        """Stop deauthentication attack"""
        message = self.tool.stop_deauth()
        self.log_message(message)
        self.status_label.config(text="Status: Ready", foreground="green")
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.discover_btn.config(state=tk.NORMAL)

def main():
    root = tk.Tk()
    app = WiFiDeauthGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()