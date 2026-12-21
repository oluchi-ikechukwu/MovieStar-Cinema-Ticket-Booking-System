
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
from datetime import datetime
from PIL import Image, ImageTk

from reportlab.lib import colors
from reportlab.lib.pagesizes import A5
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib.units import mm
from xml.sax.saxutils import escape

# ==========================================
# MOVIESTAR - CINEMA TICKET BOOKING SYSTEM
# ==========================================

# Movie database (temporary)
movies = {
    "Black Panther": 5000,
    "Avengers: Endgame": 6000,
    "The Lion King": 4000,
    "Spider-Man": 5500,
    "Frozen": 3500
}
movie_details = {
    "Black Panther": {
        "genre": "Action / Adventure",
        "description": "A young king must protect Wakanda and defend his people."
    },
    "Avengers: Endgame": {
        "genre": "Action / Sci-Fi",
        "description": "The Avengers unite for one final battle to restore the universe."
    },
    "The Lion King": {
        "genre": "Animation / Adventure",
        "description": "A young lion discovers his destiny as the future king."
    },
    "Spider-Man": {
        "genre": "Action / Sci-Fi",
        "description": "A young superhero balances everyday life with saving the city."
    },
    "Frozen": {
        "genre": "Animation / Musical",
        "description": "Two sisters discover the power of love in a frozen kingdom."
    }
}
poster_files = {
    "Black Panther": "black_panther.jpg",
    "Avengers: Endgame": "avengers.jpg",
    "The Lion King": "lion_king.jpg",
    "Spider-Man": "spiderman.jpg",
    "Frozen": "frozen.jpg"
}

# Store seats selected by the customer
selected_seats = []
selected_screening = None

#==============================================
#MOVIESTAR DATABASE
#==============================================

def create_database():
    connection = sqlite3.connect("moviestar.db")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings(
            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            movie TEXT NOT NULL,
            showtime TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            total_price INTEGER NOT NULL,
            booking_date TEXT NOT NULL
        )
    """)
    # ==========================================
    # ADD SCREENING DATE TO EXISTING BOOKINGS
    # ==========================================

    cursor.execute("PRAGMA table_info(bookings)")

    columns = [column[1] for column in cursor.fetchall()]

    if "screening_date" not in columns:
        cursor.execute("""
                       ALTER TABLE bookings
                           ADD COLUMN screening_date TEXT NOT NULL DEFAULT ''
                       """)

    # ==========================================
    # CREATE SEAT RESERVATIONS TABLE
    # ==========================================

    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS seat_reservations
                   (
                       reservation_id
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       booking_id
                       INTEGER
                       NOT
                       NULL,
                       movie
                       TEXT
                       NOT
                       NULL,
                       screening_date
                       TEXT
                       NOT
                       NULL,
                       showtime
                       TEXT
                       NOT
                       NULL,
                       seat_number
                       TEXT
                       NOT
                       NULL,

                       UNIQUE
                   (
                       movie,
                       screening_date,
                       showtime,
                       seat_number
                   )
                       )
                   """)
    connection.commit()
    connection.close()

create_database()


# Colour palette
BG = "#101010"
CARD = "#242424"
GOLD = "#FFD76A"
WHITE = "#FFFFFF"
GREY = "#D0D0D0"
RED = "#FF4568"
DARK = "#181818"

# Create application window
window = tk.Tk()
window.title("MovieStar | Cinema Ticket Booking")
window.geometry("1100x800")
window.configure(bg=BG)
window.resizable(True, True)
# Create a scrollable application area
canvas = tk.Canvas(
    window,
    bg=BG,
    highlightthickness=0
)

scrollbar = ttk.Scrollbar(
    window,
    orient="vertical",
    command=canvas.yview
)

page = tk.Frame(canvas, bg=BG)

page.bind(
    "<Configure>",
    lambda event: canvas.configure(
        scrollregion=canvas.bbox("all")
    )
)

page_window = canvas.create_window(
    (0, 0),
    window=page,
    anchor="nw"
)
# Make the page expand with the application window
canvas.bind(
    "<Configure>",
    lambda event: canvas.itemconfigure(
        page_window,
        width=event.width
    )
)

canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")


# Enable mouse-wheel scrolling
def scroll_page(event):
    canvas.yview_scroll(
        int(-1 * (event.delta / 120)),
        "units"
    )


canvas.bind_all("<MouseWheel>", scroll_page)

window.state("zoomed")

window.minsize(900, 650)

# Configure styles
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Movie.TCombobox",
    fieldbackground="#303030",
    background="#303030",
    foreground=WHITE,
    arrowcolor=GOLD,
    padding=9
)

style.map(
    "Movie.TCombobox",
    fieldbackground=[
        ("readonly", "#303030"),
        ("disabled", "#303030")
    ],
    foreground=[
        ("readonly", WHITE),
        ("disabled", GREY)
    ],
    selectbackground=[("readonly", "#303030")],
    selectforeground=[("readonly", WHITE)]
)
# ==========================================
# LANDING AND BOOKING PAGES
# ==========================================

landing_page = tk.Frame(page, bg=BG)
landing_page.pack(fill="both", expand=True)

booking_page = tk.Frame(page, bg=BG)

# ==========================================
# MOVIESTAR LANDING PAGE
# ==========================================

# Landing page header
landing_header = tk.Frame(
    landing_page,
    bg=BG
)
landing_header.pack(fill="x", padx=50, pady=25)

tk.Label(
    landing_header,
    text="MOVIESTAR",
    font=("Arial", 26, "bold"),
    bg=BG,
    fg=GOLD
).pack(side="left")

tk.Label(
    landing_header,
    text="YOUR CINEMA EXPERIENCE, REDEFINED",
    font=("Arial", 9, "bold"),
    bg=BG,
    fg=GREY
).pack(side="right", pady=12)

tk.Frame(
    landing_page,
    bg="#444444",
    height=1
).pack(fill="x", padx=50)

# Welcome section
hero = tk.Frame(
    landing_page,
    bg="#202020",
    padx=45,
    pady=40
)
hero.pack(fill="x", padx=50, pady=30)

tk.Label(
    hero,
    text="WELCOME TO MOVIESTAR",
    font=("Arial", 10, "bold"),
    bg="#202020",
    fg=GOLD
).pack(anchor="w")

tk.Label(
    hero,
    text="Your Movie Experience\nStarts Here.",
    font=("Arial", 32, "bold"),
    bg="#202020",
    fg=WHITE,
    justify="left"
).pack(anchor="w", pady=(12, 8))

tk.Label(
    hero,
    text="Discover great movies. Choose your seats.\nMake unforgettable memories.",
    font=("Arial", 12),
    bg="#202020",
    fg=GREY,
    justify="left"
).pack(anchor="w", pady=(0, 22))

def show_booking_page():
    landing_page.pack_forget()
    booking_page.pack(fill="both", expand=True)


def show_landing_page():
    booking_page.pack_forget()
    landing_page.pack(fill="both", expand=True)


tk.Button(
    hero,
    text="BOOK YOUR TICKET  →",
    font=("Arial", 11, "bold"),
    bg=GOLD,
    fg="#101010",
    activebackground="#E8BD50",
    activeforeground="#101010",
    relief="flat",
    cursor="hand2",
    padx=25,
    pady=13,
    command=show_booking_page
).pack(anchor="w")

# Featured movies section
featured_section = tk.Frame(
    landing_page,
    bg=BG
)
featured_section.pack(fill="x", padx=50, pady=15)

tk.Label(
    featured_section,
    text="NOW SHOWING",
    font=("Arial", 18, "bold"),
    bg=BG,
    fg=WHITE
).pack(anchor="w")

tk.Label(
    featured_section,
    text="Explore movies available for booking.",
    font=("Arial", 10),
    bg=BG,
    fg=GREY
).pack(anchor="w", pady=(5, 15))

# ==========================================
# FEATURED MOVIE POSTERS
# ==========================================

poster_frame = tk.Frame(
    landing_page,
    bg=BG
)
poster_frame.pack(fill="x", padx=50, pady=10)

# Store poster references to prevent images disappearing
landing_posters = []

for movie_name, poster_file in poster_files.items():

    movie_card = tk.Frame(
        poster_frame,
        bg="#242424",
        padx=10,
        pady=10
    )

    movie_card.pack(
        side="left",
        fill="both",
        expand=True,
        padx=8
    )

    try:
        poster_image = Image.open(
            f"images/{poster_file}"
        )

        poster_image = poster_image.resize(
            (150, 210)
        )

        poster_photo = ImageTk.PhotoImage(
            poster_image
        )

        landing_posters.append(poster_photo)

        poster_label = tk.Label(
            movie_card,
            image=poster_photo,
            bg="#242424"
        )
        poster_label.pack()

    except Exception as e:
        print(f"Could not load {poster_file}: {e}")

        tk.Label(
            movie_card,
            text="Poster unavailable",
            bg="#242424",
            fg=GREY,
            width=18,
            height=12
        ).pack()

    tk.Label(
        movie_card,
        text=movie_name,
        font=("Arial", 9, "bold"),
        bg="#242424",
        fg=WHITE,
        wraplength=140
    ).pack(pady=(10, 0))

tk.Button(
        landing_page,
        text="MY BOOKINGS",
        font=("Arial", 10, "bold"),
        bg="#303030",
        fg=WHITE,
        activebackground="#444444",
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        padx=25,
        pady=12,
        command=lambda: view_bookings()
    ).pack(pady=25)

# Main booking content
content = tk.Frame(booking_page, bg=BG)
content.pack(fill="both", expand=True, padx=45, pady=15)

# LEFT: BOOKING FORM
booking_card = tk.Frame(
    content,
    bg=CARD,
    padx=28,
    pady=25
)
booking_card.pack(side="left", fill="both", expand=True, padx=(0, 15))

tk.Label(
    booking_card,
    text="BOOK YOUR TICKET",
    font=("Arial", 16, "bold"),
    bg=CARD,
    fg=GOLD
).pack(anchor="w", pady=(0, 5))

tk.Label(
    booking_card,
    text="Enter your details below to get started.",
    font=("Arial", 9),
    bg=CARD,
    fg=GREY
).pack(anchor="w", pady=(0, 20))


# Reusable label function
def create_label(parent, text):
    tk.Label(
        parent,
        text=text,
        font=("Arial", 10, "bold"),
        bg=CARD,
        fg=WHITE
    ).pack(anchor="w", pady=(12, 6))


# Customer name
create_label(booking_card, "CUSTOMER NAME")

name_entry = tk.Entry(
    booking_card,
    font=("Arial", 11),
    bg="#303030",
    fg=WHITE,
    insertbackground=WHITE,
    relief="flat",
    width=35,
    highlightthickness=1,
    highlightbackground="#555555",
    highlightcolor=GOLD
)
name_entry.pack(fill="x", ipady=9)

# Movie selection
create_label(booking_card, "SELECT YOUR MOVIE")

movie_box = ttk.Combobox(
    booking_card,
    values=list(movies.keys()),
    font=("Arial", 10),
    state="readonly",
    style="Movie.TCombobox"
)
movie_box.pack(fill="x")
movie_box.set("Choose a movie")

# Showtime
create_label(booking_card, "SELECT SHOWTIME")

time_box = ttk.Combobox(
    booking_card,
    values=["10:00 AM", "1:00 PM", "4:00 PM", "7:00 PM"],
    font=("Arial", 10),
    state="readonly",
    style="Movie.TCombobox"
)
time_box.pack(fill="x")
time_box.set("Choose a showtime")
# Screening date
create_label(booking_card, "SCREENING DATE")

screening_date_entry = tk.Entry(
    booking_card,
    font=("Arial", 10),
    bg="#303030",
    fg=WHITE,
    insertbackground=WHITE,
    relief="flat",
    highlightthickness=1,
    highlightbackground="#555555",
    highlightcolor=GOLD
)

screening_date_entry.pack(fill="x", ipady=9)

# Default date: today
screening_date_entry.insert(
    0,
    datetime.now().strftime("%Y-%m-%d")
)

# Ticket quantity
create_label(booking_card, "NUMBER OF TICKETS")

ticket_box = tk.Spinbox(
    booking_card,
    from_=1,
    to=10,
    font=("Arial", 11),
    bg="#303030",
    fg=WHITE,
    buttonbackground="#444444",
    insertbackground=WHITE,
    relief="flat",
    width=10,
    highlightthickness=1,
    highlightbackground="#555555",
    highlightcolor=GOLD
)

ticket_box.pack(anchor="w", ipady=7)


# RIGHT: PRICE SUMMARY
summary_card = tk.Frame(
    content,
    bg=DARK,
    padx=25,
    pady=30,
    width=280
)
summary_card.pack(side="right", fill="y")
summary_card.pack_propagate(False)

tk.Label(
    summary_card,
    text="YOUR MOVIE NIGHT",
    font=("Arial", 15, "bold"),
    bg=DARK,
    fg=GOLD
).pack(anchor="w")

tk.Label(
    summary_card,
    text="Your booking summary",
    font=("Arial", 9),
    bg=DARK,
    fg=GREY
).pack(anchor="w", pady=(5, 30))

tk.Label(
    summary_card,
    text="SELECTED MOVIE",
    font=("Arial", 9, "bold"),
    bg=DARK,
    fg=GREY
).pack(anchor="w")

movie_summary = tk.Label(
    summary_card,
    text="Not selected",
    font=("Arial", 12, "bold"),
    bg=DARK,
    fg=WHITE,
    wraplength=220
)
movie_summary.pack(anchor="w", pady=(5, 20))

tk.Label(
    summary_card,
    text="TICKET PRICE",
    font=("Arial", 9, "bold"),
    bg=DARK,
    fg=GREY
).pack(anchor="w")

unit_price = tk.Label(
    summary_card,
    text="₦0",
    font=("Arial", 12, "bold"),
    bg=DARK,
    fg=WHITE
)
unit_price.pack(anchor="w", pady=(5, 20))

tk.Label(
    summary_card,
    text="TOTAL AMOUNT",
    font=("Arial", 9, "bold"),
    bg=DARK,
    fg=GREY
).pack(anchor="w")

total_label = tk.Label(
    summary_card,
    text="₦0",
    font=("Arial", 25, "bold"),
    bg=DARK,
    fg=GOLD
)
total_label.pack(anchor="w", pady=10)

tk.Frame(
    summary_card,
    bg="#39445A",
    height=1
).pack(fill="x", pady=20)


# ==========================================
# CALCULATE PRICE FUNCTION
# ==========================================

def calculate_price():

    movie = movie_box.get()

    if movie not in movies:
        messagebox.showerror(
            "MovieStar",
            "Please select a movie."
        )
        return

    try:
        quantity = int(ticket_box.get())

        if quantity < 1 or quantity > 10:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "MovieStar",
            "Please select between 1 and 10 tickets."
        )
        return

    price = movies[movie]
    total = price * quantity

    movie_summary.config(text=movie)
    unit_price.config(text=f"₦{price:,}")
    total_label.config(text=f"₦{total:,}")


def download_eticket_pdf(customer, booking_id, movie, screening_date,
                         showtime, seats, quantity, total):

    booking_reference = f"MS{booking_id:04d}"

    # Ask the customer where to save the PDF
    file_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        initialfile=f"MovieStar_Ticket_{booking_reference}.pdf",
        filetypes=[("PDF Files", "*.pdf")],
        title="Save MovieStar E-Ticket"
    )

    # Stop if the customer cancels
    if not file_path:
        return

    try:
        # Create PDF document
        pdf = SimpleDocTemplate(
            file_path,
            pagesize=A5,
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm
        )

        styles = getSampleStyleSheet()

        brand_style = ParagraphStyle(
            "Brand",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=23,
            textColor=colors.HexColor("#C99B2E"),
            alignment=TA_CENTER,
            spaceAfter=3
        )

        subtitle_style = ParagraphStyle(
            "Subtitle",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9,
            textColor=colors.HexColor("#555555"),
            alignment=TA_CENTER,
            spaceAfter=15
        )

        heading_style = ParagraphStyle(
            "Heading",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=11,
            textColor=colors.HexColor("#27864B"),
            alignment=TA_CENTER,
            spaceAfter=8
        )

        reference_style = ParagraphStyle(
            "Reference",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=20,
            textColor=colors.HexColor("#222222"),
            alignment=TA_CENTER,
            spaceAfter=15
        )

        label_style = ParagraphStyle(
            "Label",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            textColor=colors.HexColor("#777777")
        )

        value_style = ParagraphStyle(
            "Value",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=10,
            textColor=colors.HexColor("#222222")
        )

        story = []

        # Branding
        story.append(Paragraph("MOVIESTAR", brand_style))
        story.append(Paragraph("CINEMA E-TICKET", subtitle_style))

        story.append(
            Paragraph("✓ BOOKING CONFIRMED", heading_style)
        )

        story.append(
            Paragraph(
                f"Thank you for booking with us, {escape(str(customer))}!",
                styles["Normal"]
            )
        )

        story.append(Spacer(1, 12))

        story.append(
            Paragraph("BOOKING REFERENCE", label_style)
        )

        story.append(
            Paragraph(booking_reference, reference_style)
        )

        # Booking details in two columns
        details = [
            [
                Paragraph("CUSTOMER", label_style),
                Paragraph(escape(str(customer)), value_style)
            ],
            [
                Paragraph("MOVIE", label_style),
                Paragraph(escape(str(movie)), value_style)
            ],
            [
                Paragraph("SCREENING DATE", label_style),
                Paragraph(escape(str(screening_date)), value_style)
            ],
            [
                Paragraph("SHOWTIME", label_style),
                Paragraph(escape(str(showtime)), value_style)
            ],
            [
                Paragraph("RESERVED SEATS", label_style),
                Paragraph(escape(", ".join(seats)), value_style)
            ],
            [
                Paragraph("NUMBER OF TICKETS", label_style),
                Paragraph(str(quantity), value_style)
            ]
        ]

        details_table = Table(
            details,
            colWidths=[46 * mm, 70 * mm],
            rowHeights=[13 * mm] * 6
        )

        details_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1),
             colors.HexColor("#F2F2F2")),
            ("GRID", (0, 0), (-1, -1), 0.5,
             colors.HexColor("#DDDDDD")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
        ]))

        story.append(details_table)
        story.append(Spacer(1, 15))

        # Total amount
        total_table = Table(
            [[
                Paragraph("TOTAL AMOUNT", label_style),
                Paragraph(
                    f"₦{total:,}",
                    ParagraphStyle(
                        "Total",
                        parent=value_style,
                        fontSize=16,
                        textColor=colors.HexColor("#C99B2E"),
                        alignment=2
                    )
                )
            ]],
            colWidths=[58 * mm, 58 * mm]
        )

        total_table.setStyle(TableStyle([
            ("LINEABOVE", (0, 0), (-1, 0), 1,
             colors.HexColor("#C99B2E")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 10)
        ]))

        story.append(total_table)
        story.append(Spacer(1, 20))

        # Footer
        story.append(
            Paragraph(
                "PLEASE PRESENT THIS TICKET AT THE CINEMA",
                ParagraphStyle(
                    "Footer",
                    parent=styles["Normal"],
                    fontName="Helvetica-Bold",
                    fontSize=8,
                    alignment=TA_CENTER,
                    textColor=colors.HexColor("#666666")
                )
            )
        )

        pdf.build(story)

        messagebox.showinfo(
            "Download Successful",
            f"Your MovieStar e-ticket has been saved successfully!\n\n"
            f"File: {file_path}"
        )

    except Exception as e:
        messagebox.showerror(
            "PDF Error",
            f"Could not generate the PDF ticket.\n\n{e}"
        )

# ==========================================
# MOVIESTAR E-TICKET WINDOW
# ==========================================


def show_eticket(customer, booking_id, movie, screening_date,
                 showtime, seats, quantity, total):

    ticket_window = tk.Toplevel(window)
    ticket_window.title("MovieStar | Your E-Ticket")
    ticket_window.configure(bg=BG)
    ticket_window.resizable(True, True)
    ticket_window.transient(window)

    # SCROLLABLE TICKET AREA

    ticket_canvas = tk.Canvas(
        ticket_window,
        bg=BG,
        highlightthickness=0
    )
    ticket_canvas.pack(
        side="left",
        fill="both",
        expand=True
    )

    # Vertical scrollbar
    ticket_scrollbar = ttk.Scrollbar(
        ticket_window,
        orient="vertical",
        command=ticket_canvas.yview
    )
    ticket_scrollbar.pack(side="right", fill="y")

    ticket_canvas.configure(
        yscrollcommand=ticket_scrollbar.set
    )

    # Frame containing all ticket content
    ticket = tk.Frame(
        ticket_canvas,
        bg="#242424",
        padx=25,
        pady=15
    )

    ticket_window_id = ticket_canvas.create_window(
        (0, 0),
        window=ticket,
        anchor="nw"
    )

    # Update scrollable area when content changes
    def update_ticket_scroll(event):
        ticket_canvas.configure(
            scrollregion=ticket_canvas.bbox("all")
        )

    ticket.bind("<Configure>", update_ticket_scroll)

    # Make ticket content fit the available width
    def resize_ticket(event):
        ticket_canvas.itemconfigure(
            ticket_window_id,
            width=event.width
        )

    ticket_canvas.bind("<Configure>", resize_ticket)
    ticket_window.geometry("620x650")
    ticket_window.minsize(400, 400)
    ticket_window.resizable(True, True)

    # Mouse-wheel scrolling
    def scroll_ticket(event):
        ticket_canvas.yview_scroll(
            int(-1 * (event.delta / 120)),
            "units"
        )

    ticket_canvas.bind_all("<MouseWheel>", scroll_ticket)

    def close_ticket():
        ticket_canvas.unbind_all("<MouseWheel>")
        ticket_window.destroy()


    # MOVIESTAR BRANDING
    tk.Label(
        ticket,
        text="MOVIESTAR",
        font=("Arial", 23, "bold"),
        bg="#242424",
        fg=GOLD
    ).pack(pady=(0, 2))

    tk.Label(
        ticket,
        text="CINEMA E-TICKET",
        font=("Arial", 9, "bold"),
        bg="#242424",
        fg=GREY
    ).pack()

    # BOOKING CONFIRMATION
    tk.Label(
        ticket,
        text="✓ BOOKING CONFIRMED",
        font=("Arial", 11, "bold"),
        bg="#242424",
        fg="#65D68A"
    ).pack(pady=(15, 3))

    tk.Label(
        ticket,
        text="Your movie ticket is ready!",
        font=("Arial", 15, "bold"),
        bg="#242424",
        fg=WHITE
    ).pack()

    tk.Label(
        ticket,
        text=f"Thank you for booking with us, {customer}.",
        font=("Arial", 9),
        bg="#242424",
        fg=GREY
    ).pack(pady=(3, 12))

    # BOOKING REFERENCE
    tk.Label(
        ticket,
        text="BOOKING REFERENCE",
        font=("Arial", 9, "bold"),
        bg="#242424",
        fg=GOLD
    ).pack()

    tk.Label(
        ticket,
        text=f"MS{booking_id:04d}",
        font=("Arial", 20, "bold"),
        bg="#242424",
        fg=WHITE
    ).pack(pady=(2, 10))

    # DIVIDER
    tk.Frame(
        ticket,
        bg="#555555",
        height=1
    ).pack(fill="x", pady=8)

    # TWO-COLUMN BOOKING DETAILS
    details_frame = tk.Frame(
        ticket,
        bg="#242424"
    )
    details_frame.pack(fill="x", pady=5)

    details_frame.grid_columnconfigure(0, weight=1)
    details_frame.grid_columnconfigure(1, weight=1)

    def ticket_detail(label, value, row, column):

        detail = tk.Frame(
            details_frame,
            bg="#303030",
            padx=12,
            pady=9
        )

        detail.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=5,
            pady=5
        )

        tk.Label(
            detail,
            text=label,
            font=("Arial", 8, "bold"),
            bg="#303030",
            fg=GOLD
        ).pack(anchor="w")

        tk.Label(
            detail,
            text=value,
            font=("Arial", 10, "bold"),
            bg="#303030",
            fg=WHITE,
            wraplength=230,
            justify="left"
        ).pack(anchor="w", pady=(3, 0))

    # LEFT COLUMN
    ticket_detail("CUSTOMER", customer, 0, 0)
    ticket_detail("SCREENING DATE", screening_date, 1, 0)
    ticket_detail("RESERVED SEATS", ", ".join(seats), 2, 0)

    # RIGHT COLUMN
    ticket_detail("MOVIE", movie, 0, 1)
    ticket_detail("SHOWTIME", showtime, 1, 1)
    ticket_detail("NUMBER OF TICKETS", str(quantity), 2, 1)

    # TOTAL AMOUNT
    tk.Frame(
        ticket,
        bg="#555555",
        height=1
    ).pack(fill="x", pady=10)

    total_frame = tk.Frame(
        ticket,
        bg="#242424"
    )
    total_frame.pack(fill="x", pady=3)

    tk.Label(
        total_frame,
        text="TOTAL AMOUNT",
        font=("Arial", 11, "bold"),
        bg="#242424",
        fg=GREY
    ).pack(side="left")

    tk.Label(
        total_frame,
        text=f"₦{total:,}",
        font=("Arial", 20, "bold"),
        bg="#242424",
        fg=GOLD
    ).pack(side="right")

    # FOOTER
    tk.Label(
        ticket,
        text="PLEASE PRESENT THIS TICKET AT THE CINEMA",
        font=("Arial", 8, "bold"),
        bg="#242424",
        fg=GREY
    ).pack(pady=(10, 8))


    # DOWNLOAD PDF BUTTON
    tk.Button(
        ticket,
        text="DOWNLOAD PDF",
        font=("Arial", 10, "bold"),
        bg=RED,
        fg=WHITE,
        activebackground="#D93655",
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        padx=30,
        pady=8,
        command=lambda: download_eticket_pdf(
            customer,
            booking_id,
            movie,
            screening_date,
            showtime,
            seats,
            quantity,
            total
        )
    ).pack(pady=(5, 8))


    # CLOSE BUTTON
    tk.Button(
        ticket,
        text="CLOSE TICKET",
        font=("Arial", 10, "bold"),
        bg=GOLD,
        fg="#101010",
        activebackground="#E8BD50",
        relief="flat",
        cursor="hand2",
        padx=30,
        pady=8,
        command=close_ticket
    ).pack()

    # Automatically fit the window to its contents
    ticket_window.update_idletasks()

    ticket_window.geometry(
        f"{ticket.winfo_reqwidth() + 24}x"
        f"{ticket.winfo_reqheight() + 24}"
    )


# ==========================================
# BOOK TICKET FUNCTION
# ==========================================


def book_ticket():

    global selected_seats, selected_screening

    customer = name_entry.get().strip()
    movie = movie_box.get()
    showtime = time_box.get()
    screening_date = screening_date_entry.get().strip()

    # Validate customer name
    if not customer:
        messagebox.showerror("MovieStar", "Please enter your name.")
        return

    # Validate screening date
    try:
        datetime.strptime(screening_date, "%Y-%m-%d")
    except ValueError:
        messagebox.showerror(
            "MovieStar",
            "Please enter a valid screening date in YYYY-MM-DD format."
        )
        return

    # Validate movie
    if movie not in movies:
        messagebox.showerror("MovieStar", "Please select a movie.")
        return

    # Validate showtime
    if showtime not in ["10:00 AM", "1:00 PM", "4:00 PM", "7:00 PM"]:
        messagebox.showerror("MovieStar", "Please select a showtime.")
        return

    # Validate ticket quantity
    try:
        quantity = int(ticket_box.get())
        if quantity < 1 or quantity > 10:
            raise ValueError
    except ValueError:
        messagebox.showerror(
            "MovieStar",
            "Please select between 1 and 10 tickets."
        )
        return

    # Validate seat selection
    current_screening = (movie, screening_date, showtime)

    if selected_screening != current_screening:
        messagebox.showwarning(
            "MovieStar",
            "Please select seats for your chosen movie, date and showtime."
        )
        return

    if len(selected_seats) != quantity:
        messagebox.showwarning(
            "MovieStar",
            f"Please select exactly {quantity} seats before booking."
        )
        return

    # Calculate total
    total = movies[movie] * quantity

    booking_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    connection = None

    try:
        connection = sqlite3.connect("moviestar.db")
        cursor = connection.cursor()

        # Save booking
        cursor.execute("""
            INSERT INTO bookings (
                customer_name,
                movie,
                showtime,
                quantity,
                total_price,
                booking_date,
                screening_date
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            customer,
            movie,
            showtime,
            quantity,
            total,
            booking_date,
            screening_date
        ))

        booking_id = cursor.lastrowid

        # Reserve selected seats
        for seat in selected_seats:
            cursor.execute("""
                INSERT INTO seat_reservations (
                    booking_id,
                    movie,
                    screening_date,
                    showtime,
                    seat_number
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                booking_id,
                movie,
                screening_date,
                showtime,
                seat
            ))

        connection.commit()

    except sqlite3.IntegrityError:
        if connection:
            connection.rollback()

        messagebox.showerror(
            "Seat Unavailable",
            "One or more selected seats have already been booked. "
            "Please select different seats."
        )
        return

    except sqlite3.Error as error:
        if connection:
            connection.rollback()

        messagebox.showerror(
            "Database Error",
            f"Could not save booking: {error}"
        )
        return

    finally:
        if connection:
            connection.close()

    # Display MovieStar e-ticket
    show_eticket(
        customer,
        booking_id,
        movie,
        screening_date,
        showtime,
        selected_seats.copy(),
        quantity,
        total
    )

    # Clear previous seat selections
    selected_seats.clear()
    selected_screening = None

    calculate_price()


# ==========================================
# MY BOOKINGS PAGE
# ==========================================

def view_bookings():

    # Create a new window
    bookings_window = tk.Toplevel(window)

    bookings_window.title("MovieStar | My Bookings")
    bookings_window.geometry("1050x500")
    bookings_window.configure(bg=BG)

    # Page heading
    tk.Label(
        bookings_window,
        text="MY BOOKINGS",
        font=("Arial", 23, "bold"),
        bg=BG,
        fg=GOLD
    ).pack(pady=(25, 5))

    tk.Label(
        bookings_window,
        text="View all your cinema reservations",
        font=("Arial", 11),
        bg=BG,
        fg=GREY
    ).pack(pady=(0, 20))

    # Create table container
    table_frame = tk.Frame(
        bookings_window,
        bg=CARD,
        padx=15,
        pady=15
    )

    table_frame.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=10
    )

    # Define table columns
    columns = (
        "ID",
        "Customer",
        "Movie",
        "Showtime",
        "Tickets",
        "Total",
        "Date",
        "Screening Date",
        "Seats"
    )

    # Create Treeview table
    booking_table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    # Configure column headings
    headings = {
        "ID": "BOOKING ID",
        "Customer": "CUSTOMER",
        "Movie": "MOVIE",
        "Showtime": "SHOWTIME",
        "Tickets": "TICKETS",
        "Total": "TOTAL AMOUNT",
        "Date": "BOOKING DATE",
        "Screening Date": "SCREENING DATE",
        "Seats": "RESERVED SEATS"
    }

    for column in columns:

        booking_table.heading(
            column,
            text=headings[column]
        )

        column_widths = {
            "ID": 75,
            "Customer": 120,
            "Movie": 145,
            "Showtime": 95,
            "Tickets": 65,
            "Total": 105,
            "Date": 140,
            "Screening Date": 120,
            "Seats": 120
        }

        booking_table.column(
            column,
            width=column_widths[column],
            anchor="center"
        )

    # Add vertical scrollbar
    table_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=booking_table.yview
    )

    booking_table.configure(
        yscrollcommand=table_scrollbar.set
    )

    booking_table.pack(
        side="left",
        fill="both",
        expand=True
    )

    table_scrollbar.pack(
        side="right",
        fill="y"
    )

    # Read bookings from SQLite
    connection = sqlite3.connect("moviestar.db")

    cursor = connection.cursor()

    cursor.execute("""
                   SELECT b.booking_id,
                          b.customer_name,
                          b.movie,
                          b.showtime,
                          b.quantity,
                          b.total_price,
                          b.booking_date,
                          b.screening_date,
                          COALESCE(GROUP_CONCAT(sr.seat_number, ', '), 'N/A')
                   FROM bookings b
                            LEFT JOIN seat_reservations sr
                                      ON b.booking_id = sr.booking_id
                   GROUP BY b.booking_id
                   ORDER BY b.booking_id DESC
                   """)

    records = cursor.fetchall()

    connection.close()

    # Display saved records
    for record in records:

        booking_id = f"MS{record[0]:04d}"

        booking_table.insert(
            "",
            "end",
            values=(
                booking_id,
                record[1],
                record[2],
                record[3],
                record[4],
                f"₦{record[5]:,}",
                record[6],
                record[7],
                record[8]
            )
        )

    # ==========================================
    # CANCEL SELECTED BOOKING
    # ==========================================

    def cancel_selected_booking():

        selected_item = booking_table.selection()

        if not selected_item:
            messagebox.showwarning(
                "MovieStar",
                "Please select a booking you want to cancel.",
                parent=bookings_window
            )
            return

        # Get selected booking information
        booking_details = booking_table.item(
            selected_item[0],
            "values"
        )

        booking_reference = booking_details[0]

        # Convert MS0001 to database ID 1
        booking_id = int(booking_reference[2:])

        # Ask for confirmation
        confirm = messagebox.askyesno(
            "Cancel Booking",
            f"Are you sure you want to cancel booking "
            f"{booking_reference}?",
            parent=bookings_window
        )

        if not confirm:
            return

        # Delete booking from database
        try:
            connection = sqlite3.connect("moviestar.db")
            cursor = connection.cursor()

            # Release the seats associated with this booking
            cursor.execute(
                "DELETE FROM seat_reservations WHERE booking_id = ?",
                (booking_id,)
            )

            # Delete the booking
            cursor.execute(
                "DELETE FROM bookings WHERE booking_id = ?",
                (booking_id,)
            )
            connection.commit()
            connection.close()

            # Remove booking from displayed table
            booking_table.delete(selected_item[0])

            messagebox.showinfo(
                "MovieStar",
                f"Booking {booking_reference} "
                "has been cancelled successfully!",
                parent=bookings_window
            )

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error),
                parent=bookings_window
            )

    # Display message if there are no bookings
    if not records:

        tk.Label(
            table_frame,
            text="No bookings found yet.",
            font=("Arial", 12),
            bg=CARD,
            fg=GREY
        ).place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )


    # Cancel booking button

    cancel_button = tk.Button(
        bookings_window,
        text="CANCEL SELECTED BOOKING",
        font=("Arial", 10, "bold"),
        bg=RED,
        fg=WHITE,
        activebackground="#C83C50",
        relief="flat",
        cursor="hand2",
        command=cancel_selected_booking
    )

    cancel_button.pack(pady=8, ipadx=20, ipady=9)

    # Close window button
    tk.Button(
        bookings_window,
        text="CLOSE",
        font=("Arial", 10, "bold"),
        bg=RED,
        fg=WHITE,
        activebackground="#C83C50",
        relief="flat",
        cursor="hand2",
        command=bookings_window.destroy
    ).pack(pady=15, ipadx=30, ipady=8)



def open_movie_gallery():

    gallery = tk.Toplevel()
    gallery.title("MovieStar - Movie Gallery")
    gallery.geometry("1000x700+50+30")
    gallery.minsize(750, 500)
    gallery.state("zoomed")
    gallery.configure(bg=BG)

    # ==========================================
    # GALLERY HEADER
    # ==========================================

    header = tk.Frame(gallery, bg=BG)
    header.pack(fill="x", pady=(25, 15))

    tk.Label(
        header,
        text="MOVIESTAR",
        font=("Arial", 13, "bold"),
        bg=BG,
        fg=GOLD
    ).pack()

    tk.Label(
        header,
        text="EXPLORE OUR MOVIES",
        font=("Arial", 25, "bold"),
        bg=BG,
        fg=WHITE
    ).pack(pady=5)

    tk.Label(
        header,
        text="Discover your next favourite movie",
        font=("Arial", 11),
        bg=BG,
        fg=GREY
    ).pack()

    # ==========================================
    # SCROLLABLE MOVIE AREA
    # ==========================================

    content_frame = tk.Frame(gallery, bg=BG)
    content_frame.pack(
        side="top",
        fill="both",
        expand=True,
        padx=25,
        pady=5
    )
    movie_canvas = tk.Canvas(
        content_frame,
        bg=BG,
        highlightthickness=0
    )

    scrollbar = ttk.Scrollbar(
        content_frame,
        orient="vertical",
        command=movie_canvas.yview
    )

    movie_canvas.configure(
        yscrollcommand=scrollbar.set
    )

    scrollbar.pack(side="right", fill="y")
    movie_canvas.pack(side="left", fill="both", expand=True)

    cards_frame = tk.Frame(
        movie_canvas,
        bg=BG
    )

    canvas_window = movie_canvas.create_window(
        (0, 0),
        window=cards_frame,
        anchor="nw"
    )

    def update_scroll_region(event=None):
        movie_canvas.configure(
            scrollregion=movie_canvas.bbox("all")
        )

    def resize_cards_frame(event):
        movie_canvas.itemconfigure(
            canvas_window,
            width=event.width
        )

    cards_frame.bind(
        "<Configure>",
        update_scroll_region
    )

    movie_canvas.bind(
        "<Configure>",
        resize_cards_frame
    )

    movie_canvas.configure(yscrollincrement=20)

    # ==========================================
    # MOVIE CARDS
    # ==========================================
    # Keep poster images available while gallery is open
    gallery.poster_images = []
    # ==========================================
    # SELECT MOVIE FROM GALLERY
    # ==========================================

    def select_movie(movie_name):
        movie_box.set(movie_name)
        gallery.destroy()

    def make_selectable(widget, movie_name):
        widget.bind(
            "<Button-1>",
            lambda event, name=movie_name: select_movie(name)
        )

        for child in widget.winfo_children():
            make_selectable(child, movie_name)

    for index, (movie_name, price) in enumerate(movies.items()):

        row = index // 3
        column = index % 3

        details = movie_details[movie_name]

        card = tk.Frame(
            cards_frame,
            bg=CARD,
            padx=10,
            pady=12,
            bd=0,
            highlightthickness=0
        )

        card.grid(
            row=row,
            column=column,
            padx=7,
            pady=8,
            sticky="nsew"
        )


        # ==========================================
        # MOVIE POSTER IMAGE
        # ==========================================

        image_path = "images/" + poster_files[movie_name]

        try:
            poster = Image.open(image_path)

            poster = poster.resize(
                (230, 345),
                Image.Resampling.LANCZOS
            )

            poster_photo = ImageTk.PhotoImage(poster)

            gallery.poster_images.append(poster_photo)

            poster_label = tk.Label(
                card,
                image=poster_photo,
                bg=CARD
            )

            poster_label.pack(pady=(0, 12))

        except Exception as error:
            tk.Label(
                card,
                text="POSTER UNAVAILABLE",
                font=("Arial", 10, "bold"),
                bg=CARD,
                fg=RED,
                width=20,
                height=10
            ).pack(pady=10)

            print(f"Could not load {movie_name}: {error}")


        # Movie title
        tk.Label(
            card,
            text=movie_name.upper(),
            font=("Arial", 16, "bold"),
            bg=CARD,
            fg=GOLD,
            wraplength=350
        ).pack(anchor="w", pady=(0, 10))

        # Movie genre
        tk.Label(
            card,
            text=details["genre"].upper(),
            font=("Arial", 9, "bold"),
            bg=CARD,
            fg="#83CFFF"
        ).pack(anchor="w", pady=4)

        # Movie description
        tk.Label(
            card,
            text=details["description"],
            font=("Arial", 11),
            bg=CARD,
            fg=WHITE,
            wraplength=350,
            justify="left"
        ).pack(anchor="w", pady=12)

        # Ticket price
        tk.Label(
            card,
            text=f"₦{price:,}",
            font=("Arial", 17, "bold"),
            bg=CARD,
            fg=GOLD
        ).pack(anchor="w", pady=(5, 0))

        tk.Label(
            card,
            text="PER TICKET",
            font=("Arial", 8, "bold"),
            bg=CARD,
            fg=GREY
        ).pack(anchor="w")

        # Make the entire movie card clickable
        make_selectable(card, movie_name)

    cards_frame.grid_columnconfigure(0, weight=1)
    cards_frame.grid_columnconfigure(1, weight=1)
    cards_frame.grid_columnconfigure(2, weight=1)

    # ==========================================
    # FOOTER
    # ==========================================

    footer = tk.Frame(gallery, bg=BG)
    footer.pack(side="bottom", fill="x", pady=8)

    tk.Button(
        footer,
        text="CLOSE GALLERY",
        font=("Arial", 10, "bold"),
        bg=RED,
        fg=WHITE,
        activebackground="#D92E50",
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        command=gallery.destroy
    ).pack(ipadx=30, ipady=10)

def open_seat_selection():

    global selected_seats, selected_screening

    # Get current booking details
    movie = movie_box.get()
    showtime = time_box.get()
    screening_date = screening_date_entry.get().strip()

    # Validate selections
    if movie not in movies:
        messagebox.showwarning("MovieStar", "Please select a movie first.")
        return

    if showtime not in ["10:00 AM", "1:00 PM", "4:00 PM", "7:00 PM"]:
        messagebox.showwarning("MovieStar", "Please select a showtime.")
        return

    try:
        datetime.strptime(screening_date, "%Y-%m-%d")
    except ValueError:
        messagebox.showwarning("MovieStar", "Please enter a valid screening date.")
        return

    try:
        quantity = int(ticket_box.get())

        if quantity < 1 or quantity > 10:
            raise ValueError

    except ValueError:
        messagebox.showwarning("MovieStar", "Please select between 1 and 10 tickets.")
        return

    # Identify this particular screening
    current_screening = (movie, screening_date, showtime)

    # Clear old selections if the screening has changed
    if selected_screening != current_screening:
        selected_seats = []
        selected_screening = current_screening

    # Retrieve seats already reserved for this screening
    try:
        connection = sqlite3.connect("moviestar.db")
        cursor = connection.cursor()

        cursor.execute("""
            SELECT seat_number
            FROM seat_reservations
            WHERE movie = ?
            AND screening_date = ?
            AND showtime = ?
        """, current_screening)

        booked_seats = [record[0] for record in cursor.fetchall()]
        connection.close()

    except sqlite3.Error as error:
        messagebox.showerror("Database Error", str(error))
        return

    # Create seating window
    seat_window = tk.Toplevel()
    seat_window.title("MovieStar - Select Your Seats")
    seat_window.geometry("850x650")
    seat_window.configure(bg=BG)
    seat_window.minsize(650, 550)

    # Heading
    tk.Label(
        seat_window,
        text="CHOOSE YOUR SEATS",
        font=("Arial", 23, "bold"),
        bg=BG,
        fg=GOLD
    ).pack(pady=(20, 5))

    tk.Label(
        seat_window,
        text=f"{movie}  |  {screening_date}  |  {showtime}",
        font=("Arial", 10),
        bg=BG,
        fg=GREY
    ).pack(pady=5)

    # Screen indicator
    screen_frame = tk.Frame(seat_window, bg=BG)
    screen_frame.pack(fill="x", padx=100, pady=20)

    tk.Label(
        screen_frame,
        text="SCREEN",
        font=("Arial", 11, "bold"),
        bg="#29344B",
        fg=WHITE,
        pady=10
    ).pack(fill="x")

    # Seat legend
    legend = tk.Frame(seat_window, bg=BG)
    legend.pack(pady=10)

    for label, colour in [
        ("Available", "#287B58"),
        ("Selected", GOLD),
        ("Booked", RED)
    ]:
        item = tk.Frame(legend, bg=BG)
        item.pack(side="left", padx=12)

        tk.Label(
            item,
            text="  ",
            bg=colour,
            width=2
        ).pack(side="left", padx=4)

        tk.Label(
            item,
            text=label,
            bg=BG,
            fg=WHITE,
            font=("Arial", 9)
        ).pack(side="left")

    # Seating area
    seating_frame = tk.Frame(seat_window, bg=BG)
    seating_frame.pack(pady=15)

    status_label = tk.Label(
        seat_window,
        text="",
        font=("Arial", 11, "bold"),
        bg=BG,
        fg=GOLD
    )
    status_label.pack(pady=10)

    seat_buttons = {}

    def update_seat_display():

        for seat_number, button in seat_buttons.items():

            if seat_number in booked_seats:
                button.config(
                    bg=RED,
                    fg=WHITE,
                    state="disabled"
                )

            elif seat_number in selected_seats:
                button.config(
                    bg=GOLD,
                    fg=BG,
                    state="normal"
                )

            else:
                button.config(
                    bg="#287B58",
                    fg=WHITE,
                    state="normal"
                )

        status_label.config(
            text=f"Selected: {len(selected_seats)} of {quantity} seats"
            f"     |     {', '.join(selected_seats) if selected_seats else 'None'}"
        )

    def toggle_seat(seat_number):

        if seat_number in selected_seats:
            selected_seats.remove(seat_number)

        else:
            if len(selected_seats) >= quantity:
                messagebox.showwarning(
                    "MovieStar",
                    f"You can only select {quantity} seats."
                )
                return

            selected_seats.append(seat_number)

        update_seat_display()

    # Create five rows of eight seats
    for row_index, row_name in enumerate(["A", "B", "C", "D", "E"]):

        tk.Label(
            seating_frame,
            text=row_name,
            font=("Arial", 11, "bold"),
            bg=BG,
            fg=GOLD,
            width=2
        ).grid(row=row_index, column=0, padx=5)

        for seat_number in range(1, 9):

            seat = f"{row_name}{seat_number}"

            button = tk.Button(
                seating_frame,
                text=str(seat_number),
                font=("Arial", 9, "bold"),
                width=4,
                height=2,
                relief="flat",
                cursor="hand2",
                command=lambda s=seat: toggle_seat(s)
            )

            button.grid(
                row=row_index,
                column=seat_number,
                padx=4,
                pady=5
            )

            seat_buttons[seat] = button

    update_seat_display()

    # Confirm selected seats
    def confirm_seats():

        if len(selected_seats) != quantity:
            messagebox.showwarning(
                "MovieStar",
                f"Please select exactly {quantity} seats."
            )
            return

        messagebox.showinfo(
            "MovieStar",
            "Seats selected successfully!\n\n"
            + ", ".join(selected_seats)
        )

        seat_window.destroy()

    tk.Button(
        seat_window,
        text="CONFIRM SEAT SELECTION",
        font=("Arial", 10, "bold"),
        bg=GOLD,
        fg=BG,
        activebackground="#D9AD52",
        relief="flat",
        cursor="hand2",
        command=confirm_seats
    ).pack(pady=15, ipadx=25, ipady=10)

# ==========================================
# BUTTONS
# ==========================================

button_frame = tk.Frame(booking_card, bg=CARD)
button_frame.pack(fill="x", pady=(25, 5))

calculate_button = tk.Button(
    button_frame,
    text="CALCULATE PRICE",
    font=("Arial", 9, "bold"),
    bg=GOLD,
    fg="#101525",
    activebackground="#E2B85D",
    relief="flat",
    cursor="hand2",
    command=calculate_price
)
calculate_button.pack(fill="x", ipady=10, pady=5)

seat_button = tk.Button(
    button_frame,
    text="SELECT SEATS",
    font=("Arial", 10, "bold"),
    bg=GOLD,
    fg=BG,
    activebackground="#E8BD55",
    relief="flat",
    cursor="hand2",
    command=lambda: open_seat_selection()
)
seat_button.pack(fill="x", ipady=12, pady=5)

book_button = tk.Button(
    button_frame,
    text="CONFIRM BOOKING",
    font=("Arial", 10, "bold"),
    bg=RED,
    fg=WHITE,
    activebackground="#C83C50",
    relief="flat",
    cursor="hand2",
    command=book_ticket
)
book_button.pack(fill="x", ipady=12, pady=5)

my_bookings_button = tk.Button(
    summary_card,
    text="MY BOOKINGS",
    font=("Arial", 10, "bold"),
    bg=GOLD,
    fg="#101525",
    activebackground="#E2B85D",
    relief="flat",
    cursor="hand2",
    command=view_bookings
)

my_bookings_button.pack(fill="x", ipady=10, pady=10)
# Browse Movies button

gallery_button = tk.Button(
    summary_card,
    text="BROWSE MOVIES",
    font=("Arial", 10, "bold"),
    bg=GOLD,
    fg=BG,
    activebackground="#D9AD52",
    relief="flat",
    cursor="hand2",
    command=open_movie_gallery
)

gallery_button.pack(pady=8, ipadx=20, ipady=9)

# ==========================================
# FOOTER
# ==========================================

footer = tk.Label(
    page,
    text="MOVIESTAR  |  YOUR MOVIE. YOUR MOMENT.",
    font=("Arial", 8, "bold"),
    bg=BG,
    fg=GREY
)
footer.pack(pady=12)

# Run application
window.mainloop()
