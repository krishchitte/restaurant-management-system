from tkinter import *
from tkinter import ttk
import tkinter.messagebox as tmsg
import os
import time
import sqlite3

#===================Python Variables=======================
menu_category = ["Tea & Coffee","Beverages","Fast Food","South Indian","Starters","Main Course","Dessert"]

menu_category_dict = {"Tea & Coffee":"1 Tea & Coffee.txt","Beverages":"2 Beverages.txt",
                "Fast Food":"3 Fast Food.txt","South Indian":"4 South Indian.txt",
                "Starters":"5 Starters.txt","Main Course":"6 Main Course.txt",
                "Dessert":"7 Dessert.txt"}

order_dict = {}
for i in menu_category:
    order_dict[i] = {}

os.chdir(os.path.dirname(os.path.abspath(__file__)))
#====================Backend Functions===========================
def load_menu():
    menuCategory.set("")
    menu_tabel.delete(*menu_tabel.get_children())
    menu_file_list = os.listdir("Menu")
    for file in menu_file_list:
        f = open("Menu\\" + file , "r")
        category=""
        while True:
            line = f.readline()
            if(line==""):
                menu_tabel.insert('',END,values=["","",""])
                break
            elif (line=="\n"):
                continue
            elif(line[0]=='#'):
                category = line[1:-1]
                name = "\t\t"+line[:-1]
                price = ""
            elif(line[0]=='*'):
                name = line[:-1]
                price = ""
            else:
                name = line[:line.rfind(" ")]
                price = line[line.rfind(" ")+1:-3]
            
            menu_tabel.insert('',END,values=[name,price,category])
        #menu_tabel.insert('',END,values=["Masala Dosa","50"])

def load_order():
    order_tabel.delete(*order_tabel.get_children())
    for category in order_dict.keys():
        if order_dict[category]:
            for lis in order_dict[category].values():
                order_tabel.insert('',END,values=lis)
    update_total_price()

def add_button_operation():
    name = itemName.get()
    rate = itemRate.get()
    category = itemCategory.get()
    quantity = itemQuantity.get()

    if name in order_dict[category].keys():
        tmsg.showinfo("Error", "Item already exist in your order")
        return
    if not quantity.isdigit():
        tmsg.showinfo("Error", "Please Enter Valid Quantity")
        return
    lis = [name,rate,quantity,str(int(rate)*int(quantity)),category]
    order_dict[category][name] = lis
    load_order()
    
def load_item_from_menu(event):
    cursor_row = menu_tabel.focus()
    contents = menu_tabel.item(cursor_row)
    row = contents["values"]

    itemName.set(row[0])
    itemRate.set(row[1])
    itemCategory.set(row[2])
    itemQuantity.set("1")

def load_item_from_order(event):
    cursor_row = order_tabel.focus()
    contents = order_tabel.item(cursor_row)
    row = contents["values"]

    itemName.set(row[0])
    itemRate.set(row[1])
    itemQuantity.set(row[2])
    itemCategory.set(row[4])

def show_button_operation():
    category = menuCategory.get()
    if category not in menu_category:
        tmsg.showinfo("Error", "Please select valid Choice")
    else:
        menu_tabel.delete(*menu_tabel.get_children())
        f = open("Menu\\" + menu_category_dict[category] , "r")
        while True:
            line = f.readline()
            if(line==""):
                break
            if (line[0]=='#' or line=="\n"):
                continue
            if(line[0]=='*'):
                name = "\t"+line[:-1]
                menu_tabel.insert('',END,values=[name,"",""])
            else:
                name = line[:line.rfind(" ")]
                price = line[line.rfind(" ")+1:-3]
                menu_tabel.insert('',END,values=[name,price,category])

def clear_button_operation():
    itemName.set("")
    itemRate.set("")
    itemQuantity.set("")
    itemCategory.set("")

def cancel_button_operation():
    names = []
    for i in menu_category:
        names.extend(list(order_dict[i].keys()))
    if len(names)==0:
        tmsg.showinfo("Error", "Your order list is Empty")
        return
    ans = tmsg.askquestion("Cancel Order", "Are You Sure to Cancel Order?")
    if ans=="no":
        return
    order_tabel.delete(*order_tabel.get_children())
    for i in menu_category:
        order_dict[i] = {}
    clear_button_operation()
    update_total_price()

def update_button_operation():
    name = itemName.get()
    rate = itemRate.get()
    category = itemCategory.get()
    quantity = itemQuantity.get()

    if category=="":
        return
    if name not in order_dict[category].keys():
        tmsg.showinfo("Error", "Item is not in your order list")
        return
    if order_dict[category][name][2]==quantity:
        tmsg.showinfo("Error", "No changes in Quantity")
        return
    order_dict[category][name][2] = quantity
    order_dict[category][name][3] = str(int(rate)*int(quantity))
    load_order()

def remove_button_operation():
    name = itemName.get()
    category = itemCategory.get()

    if category=="":
        return
    if name not in order_dict[category].keys():
        tmsg.showinfo("Error", "Item is not in your order list")
        return
    del order_dict[category][name]
    load_order()

def update_total_price():
    price = 0
    for i in menu_category:
        for j in order_dict[i].keys():
            price += int(order_dict[i][j][3])
    if price == 0:
        totalPrice.set("")
    else:
        totalPrice.set("Rs. "+str(price)+"  /-")

# Connect to SQLite database (or create it if it doesn't exist)
conn = sqlite3.connect('hotel_orders.db')
cursor = conn.cursor()

# Create a table for storing customer orders
cursor.execute('''
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    contact TEXT NOT NULL,
    order_details TEXT NOT NULL,
    total_price TEXT NOT NULL,
    date TEXT NOT NULL
)
''')
conn.commit()

# Function to insert order data into the database
def insert_order_to_db(name, contact, order_details, total_price, date):
    cursor.execute('''
    INSERT INTO customers (name, contact, order_details, total_price, date)
    VALUES (?, ?, ?, ?, ?)
    ''', (name, contact, order_details, total_price, date))
    conn.commit()

def bill_button_operation():
    customer_name = customerName.get()
    customer_contact = customerContact.get()
    names = []
    for i in menu_category:
        names.extend(list(order_dict[i].keys()))
    if len(names) == 0:
        tmsg.showinfo("Error", "Your order list is Empty")
        return
    if customer_name == "" or customer_contact == "":
        tmsg.showinfo("Error", "Customer Details Required")
        return
    if not customerContact.get().isdigit():
        tmsg.showinfo("Error", "Invalid Customer Contact")
        return
    if not all(part.isalpha() for part in customerName.get().split()):
        tmsg.showinfo("Error", "Invalid Customer Name")
        return
    ans = tmsg.askquestion("Generate Bill", "Are You Sure to Generate Bill?")
    if ans == "yes":
        customer_name = customerName.get().strip()
        customer_contact = customerContact.get().strip()

        if not customer_name or not customer_contact:
            tmsg.showerror("Missing Info", "Please enter both customer name and contact number.")
            return

        bill = Toplevel()
        bill.title("Bill")
        bill.wm_iconbitmap("Coffee.ico")

        # Get screen dimensions
        screen_width = bill.winfo_screenwidth()
        screen_height = bill.winfo_screenheight()

        # Set window to 70% width and height of screen
        window_width = int(screen_width * 0.7)
        window_height = int(screen_height * 0.7)

        # Center it
        x_position = int((screen_width - window_width) / 2)
        y_position = int((screen_height - window_height) / 2)

        bill.geometry(f"{window_width}x{window_height}+{x_position}+{y_position}")

        # Optional: allow resizing
        bill.resizable(True, True)

        # Create a frame to contain the text area with padding
        frame = Frame(bill)
        frame.pack(expand=True, fill=BOTH)

        # Add a scrollable text area
        scrollbar = Scrollbar(frame)
        scrollbar.pack(side=RIGHT, fill=Y)

        bill_text_area = Text(frame, font=("Arial", 12), yscrollcommand=scrollbar.set, wrap=WORD)
        bill_text_area.pack(expand=True, fill=BOTH)
        scrollbar.config(command=bill_text_area.yview)
        st = "\t\t\t\tBilling System\n\t\t\t\tBANDRA,-411061\n"
        st += "\t\t\tGST.NO:- 27AHXPP3379HIZH\n"
        st += "-"*61 + "BILL" + "-"*61 + "\nDate:- "

        # Date and time
        t = time.localtime(time.time())
        week_day_dict = {0: "Monday", 1: "Tuesday", 2: "Wednesday", 3: "Thursday", 4: "Friday", 5: "Saturday",
                         6: "Sunday"}
        st += f"{t.tm_mday} / {t.tm_mon} / {t.tm_year} ({week_day_dict[t.tm_wday]})"
        st += " "*10 + f"\t\t\t\t\t\tTime:- {t.tm_hour} : {t.tm_min} : {t.tm_sec}"

        # Customer Name & Contact
        st += f"\nCustomer Name:- {customer_name}\nCustomer Contact:- {customer_contact}\n"
        st += "-"*130 + "\n" + " "*4 + "DESCRIPTION\t\t\t\t\tRATE\tQUANTITY\t\tAMOUNT\n"
        st += "-"*130 + "\n"

        # List of Items
        order_details = ""
        for i in menu_category:
            for j in order_dict[i].keys():
                lis = order_dict[i][j]
                name = lis[0]
                rate = lis[1]
                quantity = lis[2]
                price = lis[3]
                st += name + "\t\t\t\t\t" + rate + "\t      " + quantity + "\t\t  " + price + "\n\n"
                order_details += f"{name} x{quantity} @ {rate}, "
        st += "-"*130

        # Total Price
        st += f"\n\t\t\tTotal price : {totalPrice.get()}\n"
        st += "-"*130

        # Display bill in new window
        bill_text_area.insert(1.0, st)

        # Write the bill to a file
        folder = f"{t.tm_mday},{t.tm_mon},{t.tm_year}"
        if not os.path.exists(f"Bill Records\\{folder}"):
            os.makedirs(f"Bill Records\\{folder}")
        file_path = f"Bill Records\\{folder}\\{customer_name}_{customer_contact}.txt"
        with open(file_path, "w") as file:
            file.write(st)

        # Insert order into the database
        insert_order_to_db(customer_name, customer_contact, order_details, totalPrice.get(), f"{t.tm_mday}/{t.tm_mon}/{t.tm_year}")

        # Clear operations
        order_tabel.delete(*order_tabel.get_children())
        for i in menu_category:
            order_dict[i] = {}
        clear_button_operation()
        update_total_price()
        customerName.set("")
        customerContact.set("")

        bill_text_area.pack(expand=True, fill=BOTH)
        bill.focus_set()
        bill.protocol("WM_DELETE_WINDOW", close_window)

    else:
        tmsg.showinfo("Cancelled", "Bill generation was cancelled.\nYou can continue editing your order or exit.")

def close_window():
    tmsg.showinfo("Thanks", "Thanks for using our service")

# Function to view the customers table
def view_customers_table():
    customers_window = Toplevel(root)
    customers_window.title("Customers Table")
    customers_window.geometry("800x400")

    # Create a frame to contain the Treeview
    frame = Frame(customers_window)
    frame.pack(expand=True, fill=BOTH)

    # Create a Treeview widget
    columns = ("ID", "Name", "Contact", "Order Details", "Total Price", "Date")
    tree = ttk.Treeview(frame, columns=columns, show="headings")
    tree.pack(expand=True, fill=BOTH)

    # Define headings
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor=CENTER)

    # Fetch and insert customer data into the Treeview
    cursor.execute("SELECT * FROM customers")
    rows = cursor.fetchall()
    for row in rows:
        tree.insert("", END, values=row)

    # Add a scrollbar
    scrollbar = Scrollbar(frame, orient=VERTICAL, command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side=RIGHT, fill=Y)

#==================Backend Code Ends===============

#================Frontend Code Start==============
root = Tk()
# Get screen dimensions
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

# Set window size to 70% of screen size
window_width = int(screen_width * 0.7)
window_height = int(screen_height * 0.7)

# Calculate position to center the window
x_position = int((screen_width - window_width) / 2)
y_position = int((screen_height - window_height) / 2)

# Set window geometry
root.geometry(f"{window_width}x{window_height}+{x_position}+{y_position}")
root.title("Welcome to Billing System")
root.wm_iconbitmap("Burger.ico")

# Updated Color Scheme
bg_color = "#FFF1E6"  # Peach Cream background
primary_color = "#FF6B6B"  # Coral Red
accent_color = "#FFD93D"  # Golden Yellow
text_color = "#2E2E2E"  # Rich Charcoal text

# Create a frame for the border effect
border_frame = Frame(root, bd=0, bg=bg_color)
border_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)

# Create inner frame with gradient-like border
inner_frame = Frame(border_frame, bd=3, relief=RAISED, bg=bg_color)
inner_frame.pack(fill=BOTH, expand=True, padx=2, pady=2)

# Create main container frame with padding
main_container = Frame(inner_frame, bd=2, relief=GROOVE, bg=bg_color)
main_container.pack(fill=BOTH, expand=True, padx=5, pady=5)
main_container.grid_rowconfigure(0, weight=1)
main_container.grid_columnconfigure(0, weight=1)

# Configure root grid weights for better responsiveness
root.grid_rowconfigure(0, weight=1)
root.grid_columnconfigure(0, weight=1)

#================Title==============
style_button = ttk.Style()
style_button.configure("TButton", 
    font=("Segoe UI", 9, "bold"),
    background=primary_color,
    foreground=text_color,
    padding=5,
    relief="flat"
)

# Enhance button visibility before hover
style_button.map("TButton",
    background=[("active", accent_color), ("!active", primary_color)],
    foreground=[("active", text_color), ("!active", text_color)],
    relief=[("active", "raised"), ("!active", "flat")]
)

# Enhance label visibility
label_style = {"font": ("Segoe UI", 10, "bold"), "bg": bg_color, "fg": text_color}

title_frame = Frame(main_container, bd=0, bg=primary_color, relief=GROOVE)
title_frame.pack(side=TOP, fill="x", pady=(0, 5))

title_label = Label(title_frame, text="Billing System", 
                    font=("Segoe UI", 18, "bold"), bg=primary_color, fg=text_color, pady=10)
title_label.pack(pady=5)

#==============Customer=============
customer_frame = LabelFrame(main_container, text="Customer Details", 
                            font=("Segoe UI", 12, "bold"),
                            bd=2, bg=bg_color, relief=GROOVE,
                            fg=primary_color)
customer_frame.pack(side=TOP, fill="x", pady=(0, 5))

# Create a frame for customer details with centered content
customer_content = Frame(customer_frame, bg=bg_color)
customer_content.pack(pady=10)

customer_name_label = Label(customer_content, text="Name", 
                    font=("Segoe UI", 10, "bold"), bg=bg_color, fg=text_color)
customer_name_label.grid(row=0, column=0, padx=5)

customerName = StringVar()
customerName.set("")
customer_name_entry = Entry(customer_content, width=25, font=("Segoe UI", 10), bd=2,
                                textvariable=customerName, relief=GROOVE)
customer_name_entry.grid(row=0, column=1, padx=5)

customer_contact_label = Label(customer_content, text="Contact", 
                    font=("Segoe UI", 10, "bold"), bg=bg_color, fg=text_color)
customer_contact_label.grid(row=0, column=2, padx=5)

customerContact = StringVar()
customerContact.set("")
customer_contact_entry = Entry(customer_content, width=25, font=("Segoe UI", 10), bd=2,
                                textvariable=customerContact, relief=GROOVE)
customer_contact_entry.grid(row=0, column=3, padx=5)

# Create a main content frame for menu and order sections
content_frame = Frame(main_container, bg=bg_color)
content_frame.pack(fill=BOTH, expand=True, pady=5)

# Configure grid weights for content frame
content_frame.grid_rowconfigure(0, weight=1)
content_frame.grid_columnconfigure(0, weight=1)
content_frame.grid_columnconfigure(1, weight=1)

#===============Menu===============
menu_frame = Frame(content_frame, bd=2, bg=bg_color, relief=GROOVE)
menu_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 3))

menu_label = Label(menu_frame, text="Menu", 
                    font=("Segoe UI", 14, "bold"), bg=primary_color, fg=text_color, pady=5)
menu_label.pack(side=TOP, fill="x")

menu_category_frame = Frame(menu_frame, bg=bg_color, pady=5)
menu_category_frame.pack(fill="x", padx=5)

combo_lable = Label(menu_category_frame, text="Select Type", 
                    font=("Segoe UI", 9, "bold"), bg=bg_color, fg=text_color)
combo_lable.grid(row=0, column=0, padx=2)

menuCategory = StringVar()
combo_menu = ttk.Combobox(menu_category_frame, values=menu_category,
                            textvariable=menuCategory, width=12, font=("Segoe UI", 9))
combo_menu.grid(row=0, column=1, padx=2)

show_button = ttk.Button(menu_category_frame, text="Show", width=8,
                        command=show_button_operation)
show_button.grid(row=0, column=2, padx=2)

show_all_button = ttk.Button(menu_category_frame, text="Show All",
                        width=8, command=load_menu)
show_all_button.grid(row=0, column=3, padx=2)

############################# Menu Tabel ##########################################
menu_tabel_frame = Frame(menu_frame)
menu_tabel_frame.pack(fill=BOTH,expand=1)

scrollbar_menu_x = Scrollbar(menu_tabel_frame,orient=HORIZONTAL)
scrollbar_menu_y = Scrollbar(menu_tabel_frame,orient=VERTICAL)

style = ttk.Style()
style.configure("Treeview.Heading",font=("arial",13, "bold"))
style.configure("Treeview",font=("arial",12),rowheight=25)

menu_tabel = ttk.Treeview(menu_tabel_frame,style = "Treeview",
            columns =("name","price","category"),xscrollcommand=scrollbar_menu_x.set,
            yscrollcommand=scrollbar_menu_y.set)

menu_tabel.heading("name",text="Name")
menu_tabel.heading("price",text="Price")
menu_tabel["displaycolumns"]=("name", "price")
menu_tabel["show"] = "headings"
menu_tabel.column("price",width=50,anchor='center')

scrollbar_menu_x.pack(side=BOTTOM,fill=X)
scrollbar_menu_y.pack(side=RIGHT,fill=Y)

scrollbar_menu_x.configure(command=menu_tabel.xview)
scrollbar_menu_y.configure(command=menu_tabel.yview)

menu_tabel.pack(fill=BOTH,expand=1)


#menu_tabel.insert('',END,values=["Masala Dosa","50"])
load_menu()
menu_tabel.bind("<ButtonRelease-1>",load_item_from_menu)

###########################################################################################

#===============Item Frame=============
item_frame = Frame(content_frame, bd=2, bg=bg_color, relief=GROOVE)
item_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 3), pady=(3, 0))

item_title_label = Label(item_frame, text="Item", 
                    font=("Segoe UI", 14, "bold"), bg=primary_color, fg=text_color)
item_title_label.pack(side=TOP, fill="x", pady=5)

item_frame2 = Frame(item_frame, bg=bg_color)
item_frame2.pack(fill=X, padx=5, pady=5)

item_name_label = Label(item_frame2, text="Name", 
                    font=("Segoe UI", 10, "bold"),bg = bg_color, fg=text_color)
item_name_label.grid(row=0,column=0)

itemCategory = StringVar()
itemCategory.set("")

itemName = StringVar()
itemName.set("")
item_name = Entry(item_frame2, font=("Segoe UI", 10), textvariable=itemName, state=DISABLED, width=25)
item_name.grid(row=0,column=1,padx=10)

item_rate_label = Label(item_frame2, text="Rate", 
                    font=("Segoe UI", 10, "bold"), bg=bg_color, fg=text_color)
item_rate_label.grid(row=0,column=2,padx=40)

itemRate = StringVar()
itemRate.set("")
item_rate = Entry(item_frame2, font=("Segoe UI", 10), textvariable=itemRate, state=DISABLED, width=10)
item_rate.grid(row=0,column=3,padx=10)

item_quantity_label = Label(item_frame2, text="Quantity", 
                    font=("Segoe UI", 10, "bold"), bg=bg_color, fg=text_color)
item_quantity_label.grid(row=1,column=0,padx=30,pady=15)

itemQuantity = StringVar()
itemQuantity.set("")
item_quantity = Entry(item_frame2, font=("Segoe UI", 10), textvariable=itemQuantity, width=10)
item_quantity.grid(row=1,column=1)

item_frame3 = Frame(item_frame, bg=bg_color)
item_frame3.pack(fill=X)

add_button = ttk.Button(item_frame3, text="Add Item"
                        ,command=add_button_operation)
add_button.grid(row=0,column=0,padx=40,pady=30)

remove_button = ttk.Button(item_frame3, text="Remove Item"
                        ,command=remove_button_operation)
remove_button.grid(row=0,column=1,padx=40,pady=30)

update_button = ttk.Button(item_frame3, text="Update Quantity"
                        ,command=update_button_operation)
update_button.grid(row=0,column=2,padx=40,pady=30)

clear_button = ttk.Button(item_frame3, text="Clear",
                        width=8,command=clear_button_operation)
clear_button.grid(row=0,column=3,padx=40,pady=30)

#==============Order Frame=====================
order_frame = Frame(content_frame, bd=2, bg=bg_color, relief=GROOVE)
order_frame.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(3, 0))

order_title_label = Label(order_frame, text="Your Order", 
                    font=("Segoe UI", 14, "bold"), bg=primary_color, fg=text_color)
order_title_label.pack(side=TOP, fill="x", pady=5)

############################## Order Tabel ###################################
order_tabel_frame = Frame(order_frame)
order_tabel_frame.place(x=0,y=40,height=260,width=680)

scrollbar_order_x = Scrollbar(order_tabel_frame,orient=HORIZONTAL)
scrollbar_order_y = Scrollbar(order_tabel_frame,orient=VERTICAL)

order_tabel = ttk.Treeview(order_tabel_frame,
            columns =("name","rate","quantity","price","category"),xscrollcommand=scrollbar_order_x.set,
            yscrollcommand=scrollbar_order_y.set)

order_tabel.heading("name",text="Name")
order_tabel.heading("rate",text="Rate")
order_tabel.heading("quantity",text="Quantity")
order_tabel.heading("price",text="Price")
order_tabel["displaycolumns"]=("name", "rate","quantity","price")
order_tabel["show"] = "headings"
order_tabel.column("rate",width=100,anchor='center', stretch=NO)
order_tabel.column("quantity",width=100,anchor='center', stretch=NO)
order_tabel.column("price",width=100,anchor='center', stretch=NO)

order_tabel.bind("<ButtonRelease-1>",load_item_from_order)

scrollbar_order_x.pack(side=BOTTOM,fill=X)
scrollbar_order_y.pack(side=RIGHT,fill=Y)

scrollbar_order_x.configure(command=order_tabel.xview)
scrollbar_order_y.configure(command=order_tabel.yview)

order_tabel.pack(fill=BOTH,expand=1)

# order_tabel.insert('',END,text="HEllo",values=["Masala Dosa","50","2","100"])
###########################################################################################

total_price_label = Label(order_frame, text="Total Price", 
                    font=("Segoe UI", 10, "bold"),bg = bg_color, fg=text_color)
total_price_label.pack(side=LEFT,anchor=SW,padx=20,pady=10)

totalPrice = StringVar()
totalPrice.set("")
total_price_entry = Entry(order_frame, font=("Segoe UI", 10), textvariable=totalPrice, state=DISABLED, 
                            width=10)
total_price_entry.pack(side=LEFT,anchor=SW,padx=0,pady=10)

bill_button = ttk.Button(order_frame, text="Bill",width=8,
                        command=bill_button_operation)
bill_button.pack(side=LEFT,anchor=SW,padx=80,pady=10)

cancel_button = ttk.Button(order_frame, text="Cancel Order",command=cancel_button_operation)
cancel_button.pack(side=LEFT,anchor=SW,padx=20,pady=10)

# Configure the order frame to be responsive
order_frame.grid_rowconfigure(0, weight=1)
order_frame.grid_columnconfigure(0, weight=1)

# Style the Treeview
style = ttk.Style()
style.configure("Treeview", 
    font=("Segoe UI", 9),
    rowheight=25,
    background=bg_color,  # Peach Cream background
    fieldbackground=bg_color,  # Peach Cream background
    foreground=text_color  # Rich Charcoal text
)
style.configure("Treeview.Heading", 
    font=("Segoe UI", 10, "bold"),
    background=primary_color,  # Coral Red
    foreground=text_color  # Rich Charcoal text
)
style.map("Treeview", 
    background=[("selected", accent_color)],
    foreground=[("selected", text_color)]
)

# Update labels with enhanced visibility
customer_name_label.configure(**label_style)
customer_contact_label.configure(**label_style)
combo_lable.configure(**label_style)
item_name_label.configure(**label_style)
item_rate_label.configure(**label_style)
item_quantity_label.configure(**label_style)
total_price_label.configure(**label_style)

# Update frames to use new color scheme
customer_frame.configure(bg=bg_color)
customer_content.configure(bg=bg_color)
menu_frame.configure(bg=bg_color)
menu_category_frame.configure(bg=bg_color)
item_frame.configure(bg=bg_color)
item_frame2.configure(bg=bg_color)
order_frame.configure(bg=bg_color)

# Make the window resizable
root.resizable(True, True)

# Bind the window resize event to adjust layout
def on_resize(event):
    # Update the layout when window is resized
    root.update_idletasks()

root.bind('<Configure>', on_resize)

# Add a button to view the customers table
view_customers_button = ttk.Button(order_frame, text="View Customers", command=view_customers_table)
view_customers_button.pack(side=LEFT, anchor=SW, padx=20, pady=10)

root.mainloop()