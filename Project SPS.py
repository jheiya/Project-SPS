import tkinter as tk
from tkinter import simpledialog, messagebox, font
import os
from time import strftime

MAX_SPACES = 20
LOGIN_CREDENTIALS = {
    "security": "012345",
}
ALLOWED_VEHICLE_TYPES = ("Car", "Motorcycle", "Truck", "Van")
ALLOW_CUSTOM_VEHICLE_TYPE = False

def load_pixel_font():
    font_path = "PressStart2P-Regular.ttf"
    if os.path.exists(font_path):
        tk_font = font.Font(family="Press Start 2P", size=8, name="PixelFont")
        font.nametofont("PixelFont").configure(size=8)
        return "PixelFont"
    else:
        return ("Courier", 10)

PIXEL_FONT = load_pixel_font()

class ParkingSpace:
    def __init__(self, space_number):
        self.space_number = space_number
        self.is_occupied = False
        self.vehicle_type = ""
        self.plate_number = ""

class ParkingHistory:
    def __init__(self, action, space_number, vehicle_type, plate_number):
        self.action = action
        self.space_number = space_number
        self.vehicle_type = vehicle_type
        self.plate_number = plate_number

history_stack = []
parking_spaces = [ParkingSpace(i + 1) for i in range(MAX_SPACES)]

def park_vehicle():
    available_spaces = [space for space in parking_spaces if not space.is_occupied]
    if not available_spaces:
        messagebox.showinfo("Parking Status", "Parking garage is full!")
        return

    available_numbers = ", ".join(str(space.space_number) for space in available_spaces)
    vehicle_type = simpledialog.askstring(
        "Input",
        "Enter vehicle type:\nAllowed: " + ", ".join(ALLOWED_VEHICLE_TYPES)
    )
    plate_number = simpledialog.askstring("Input", "Enter plate number:")

    if not vehicle_type or not plate_number:
        messagebox.showerror("Error", "Vehicle type and plate number are required!")
        return

    vehicle_type = vehicle_type.strip()
    plate_number = plate_number.strip()

    if not vehicle_type or not plate_number:
        messagebox.showerror("Error", "Vehicle type and plate number are required!")
        return

    matching_type = next(
        (allowed for allowed in ALLOWED_VEHICLE_TYPES
         if allowed.casefold() == vehicle_type.casefold()),
        None
    )

    if matching_type:
        vehicle_type = matching_type
    elif ALLOW_CUSTOM_VEHICLE_TYPE:
        vehicle_type = vehicle_type.strip().title()
    else:
        messagebox.showerror(
            "Error",
            "Invalid vehicle type. Choose one of: " + ", ".join(ALLOWED_VEHICLE_TYPES)
        )
        return

    requested_space = simpledialog.askstring(
        "Choose Parking Space",
        f"Available spaces: {available_numbers}\n"
        "Enter the customer's preferred space number:"
    )
    if requested_space is None:
        return

    try:
        requested_space_number = int(requested_space.strip())
    except ValueError:
        messagebox.showerror("Error", "Enter a valid available space number.")
        return

    space = next(
        (available for available in available_spaces
         if available.space_number == requested_space_number),
        None
    )
    if space is None:
        messagebox.showerror(
            "Error",
            f"Space {requested_space_number} is not available. "
            f"Choose from: {available_numbers}"
        )
        return

    for s in parking_spaces:
        if s.is_occupied and s.plate_number.casefold() == plate_number.casefold():
            messagebox.showerror("Error", f"Plate number '{plate_number}' is already in use!")
            return

    space.is_occupied = True
    space.vehicle_type = vehicle_type
    space.plate_number = plate_number
    history_stack.append(ParkingHistory("Parked", space.space_number, vehicle_type, plate_number))
    messagebox.showinfo("Success", f"Vehicle parked at space {space.space_number}.")

def remove_vehicle():
    input_value = simpledialog.askstring("Input", "Enter space number to remove vehicle:")

    if input_value is None or input_value.strip() == "":
        messagebox.showerror("Error", "Input cannot be empty!")
        return

    try:
        space_number = int(input_value)
        if space_number < 1 or space_number > MAX_SPACES:
            messagebox.showerror("Error", "Invalid space number!")
            return

        space = parking_spaces[space_number - 1]
        if not space.is_occupied:
            messagebox.showinfo("Status", f"Space {space_number} is already empty.")
            return

        history_stack.append(ParkingHistory("Removed", space.space_number, space.vehicle_type, space.plate_number))

        space.is_occupied = False
        space.vehicle_type = ""
        space.plate_number = ""

        messagebox.showinfo("Success", f"Vehicle removed from space {space_number}.")

    except ValueError:
        messagebox.showerror("Error", "Invalid number input!")

def display_status():
    status = ""
    for space in parking_spaces:
        if space.is_occupied:
            status += f"Space {space.space_number}: Occupied ({space.vehicle_type}, Plate: {space.plate_number})\n"
        else:
            status += f"Space {space.space_number}: Empty\n"
    messagebox.showinfo("Parking Status", status)

def guide_to_available_space():
    available_spaces = [space.space_number for space in parking_spaces if not space.is_occupied]
    if not available_spaces:
        messagebox.showinfo("Available Spaces", "The parking garage is full.")
        return

    spaces_text = ", ".join(str(number) for number in available_spaces)
    messagebox.showinfo(
        "Available Spaces",
        f"Available spaces ({len(available_spaces)}): {spaces_text}\n"
        f"Suggested space for the next vehicle: {available_spaces[0]}"
    )

def display_history():
    if not history_stack:
        messagebox.showinfo("Parking History", "No history yet.")
        return

    history_text = ""
    for record in reversed(history_stack):
        history_text += f"{record.action} - Space {record.space_number} - {record.vehicle_type} - Plate: {record.plate_number}\n"

    messagebox.showinfo("Parking History", history_text)

def show_parking_grid():
    grid_window = tk.Toplevel(root)
    grid_window.title("Parking Grid View")
    grid_window.configure(bg="#222831")

    for i, space in enumerate(parking_spaces):
        color = "#ff4b5c" if space.is_occupied else "#4caf50"
        label = tk.Label(grid_window, text=f"Space {space.space_number}",
                         bg=color, fg="white", width=15, height=3,
                         font=("Courier", 9))
        label.grid(row=i // 5, column=i % 5, padx=5, pady=5)

def exit_program():
    root.destroy()

def authenticate():
    attempts = 0
    while attempts < 3:
        username = simpledialog.askstring(
            "Authentication",
            "Enter username (Security):"
        )
        if username is None:
            return False
        password = simpledialog.askstring(
            "Authentication",
            "Enter password:",
            show='*'
        )
        if password is None:
            return False

        username = username.strip().casefold()
        if username in LOGIN_CREDENTIALS and password == LOGIN_CREDENTIALS[username]:
            messagebox.showinfo("Success", f"Access granted for {username}.")
            return True

        attempts += 1
        messagebox.showwarning(
            "Error",
            f"Invalid username or password! Attempts left: {3 - attempts}"
        )
    messagebox.showerror("Denied", "Too many incorrect attempts. Access denied.")
    return False

def update_clock():
    current_time = strftime('%H:%M:%S')
    clock_label.config(text=current_time)
    root.after(1000, update_clock)

root = tk.Tk()
root.title("Smart Parking System 🅿️")
root.configure(bg="#1e1e1e")
root.state('zoomed')

clock_label = tk.Label(root, font=("Courier", 10), fg="white", bg="#1e1e1e")
clock_label.pack(anchor="ne", padx=20, pady=10)
update_clock()

if authenticate():
    main_frame = tk.Frame(root, bg="#1e1e1e")
    main_frame.pack(fill="both", expand=True, padx=60, pady=40)

    menu_frame = tk.Frame(main_frame, bg="#1e1e1e")
    menu_frame.pack(side="left", padx=40, pady=20)

    instruction_frame = tk.Frame(main_frame, bg="#1e1e1e")
    instruction_frame.pack(side="right", padx=40, pady=20)

    tk.Label(
        menu_frame,
        text="SMART PARKING SYSTEM",
        font=("Courier", 16, "bold"),
        fg="white",
        bg="#1e1e1e"
    ).pack(pady=20)

    button_style = {
        "bg": "#00adb5", "fg": "white",
        "activebackground": "#007b83",
        "activeforeground": "white",
        "font": ("Courier", 12, "bold"),
        "width": 30, "height": 2
    }

    tk.Button(menu_frame, text="1. Park Vehicle", command=park_vehicle, **button_style).pack(pady=8)
    tk.Button(menu_frame, text="2. Guide to Available Space", command=guide_to_available_space, **button_style).pack(pady=8)
    tk.Button(menu_frame, text="3. Remove Vehicle", command=remove_vehicle, **button_style).pack(pady=8)
    tk.Button(menu_frame, text="4. Display Parking Status", command=display_status, **button_style).pack(pady=8)
    tk.Button(menu_frame, text="5. Display Parking History", command=display_history, **button_style).pack(pady=8)
    tk.Button(menu_frame, text="6. Show Parking Grid", command=show_parking_grid, **button_style).pack(pady=8)
    tk.Button(menu_frame, text="7. Exit", command=exit_program, **button_style).pack(pady=(15, 8))

    instructions = (
        "INSTRUCTIONS:\n\n"
        "1. Click 'Guide to Available Space' to direct a driver to an open spot.\n"
        "2. Click 'Park Vehicle' to enter the customer's preferred vacant space.\n"
        "3. Click 'Remove Vehicle' when a vehicle leaves.\n"
        "4. Use 'Display Status' to view all parking spaces.\n"
        "5. View past actions using 'Display History'.\n"
        "6. Click 'Show Parking Grid' to visualize spaces.\n"
        "7. Press 'Exit' to close the program."
    )

    tk.Label(instruction_frame, text="How to Use", font=("Courier", 14, "bold"), fg="white", bg="#1e1e1e").pack(pady=(0, 10))
    tk.Label(instruction_frame, text=instructions, justify="left", font=("Courier", 11), fg="white", bg="#1e1e1e").pack()

    root.mainloop()
else:
    root.destroy()
