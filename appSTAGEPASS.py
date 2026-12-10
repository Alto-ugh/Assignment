import csv
from datetime import date
import tkinter as tk
from tkinter import ttk
from pathlib import Path

SHOW_REG = "show_reg.csv"
BOOKING_LOG = "booking_log.csv"
STAFF_ACCOUNTS = {"admin": "staff123"}

#HANDLE ERRORS
def checkint(text):
    cleaned = str(text).strip()
    if not cleaned:
        return None
    try:
        inputted = int(cleaned)
        return inputted
    except (ValueError, TypeError):
        print("Only numbers may be entered.")
        return None


def checkfloat(text):
    cleaned = str(text).strip()
    if not cleaned:
        return None
    try:
        inputted = float(cleaned)
        return inputted
    except (ValueError, TypeError):
        print("Only numbers may be entered.")
        return None


def checkstr(text):
    try:
        inputted = str(text).strip()
        return inputted
    except (ValueError, TypeError):
        print("Only letters may be entered.")
        return None


def checkdate(text):
    cleaned = str(text).strip()
    if len(cleaned) != 8 or cleaned[2] != "-" or cleaned[5] != "-":
        return None

    parts = cleaned.split("-")
    if len(parts) != 3 or not all(part.isdigit() and len(part) == 2 for part in parts):
        return None

    day = int(parts[0])
    month = int(parts[1])
    year = int(parts[2])

    if month < 1 or month > 12 or day < 1 or day > 31:
        return None

    try:
        return date(2000 + year, month, day)
    except ValueError:
        return None

#LOAD AND SAVE FILES
def readcsv(file_path):
    path = Path(file_path)
    if not path.exists():
        return list()
    with path.open("r", newline="", encoding="utf-8") as file:
        return [row for row in csv.DictReader(file) if row and any(row.values())]


def writecsv(file_path, fieldnames, rows):
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

#MODELS AND FUNCTIONS
class show:
    def __init__(self, showid="", showname="", showdate="", showtime="", tickprice=0.0, tickamt=0):
        self.showid = str(showid).strip().upper()
        self.showname = str(showname).strip()
        self.showdate = str(showdate).strip()
        self.showtime = str(showtime).strip()
        self.tickprice = float(tickprice)
        self.tickamt = int(tickamt)
        self.shows = {}
        self.load_shows()

    def todict(self):
        return {
            self.showid: {
                "Show Name": self.showname,
                "Show Date": self.showdate,
                "Show Time": self.showtime,
                "Ticket Price": self.tickprice,
                "Ticket Amount": self.tickamt,
            }
        }

    @classmethod
    def fromdict(cls, data):
        showid, info = next(iter(data.items()))
        return cls(
            showid=showid,
            showname=info["Show Name"],
            showdate=info["Show Date"],
            showtime=info["Show Time"],
            tickprice=info["Ticket Price"],
            tickamt=info["Ticket Amount"],
        )

    def is_valid_dd_mm_yy(self, date_str):
        return checkdate(date_str) is not None

    def register_show(self, showid, showname, showdate, showtime, tickprice, tickamt):
        self.load_shows()

        sid = str(showid).strip()
        sname = str(showname).strip()
        sdate = str(showdate).strip()
        stime = str(showtime).strip()

        if not sid or not sname or not sdate or not stime:
            return False, "Error: All show registration fields must be filled in!", None

        if not (len(sid) == 5 and sid.isdigit()):
            return False, "Error: Show ID must consist of 5 numbers only!", None

        if sid in self.shows:
            return False, f"Error: Show ID '{sid}' already exists!", None

        if any(
            str(info.get("Show Name", "")).strip().lower() == sname.lower()
            for info in self.shows.values()
        ):
            return False, f"Error: A show with the name '{sname}' already exists!", None

        try:
            tprice = float(tickprice)
            tamt = int(tickamt)
        except (ValueError, TypeError):
            return False, "Error: Price and ticket quantity must be valid numbers!", None

        if tprice < 0:
            return False, "Error: Price cannot be negative!", None

        if tamt <= 0:
            return False, "Error: Ticket quantity must be at least 1!(cannot register with 0 tickets)", None

        self.showid = sid
        self.showname = sname
        self.showdate = sdate
        self.showtime = stime
        self.tickprice = tprice
        self.tickamt = tamt

        self.shows[self.showid] = {
            "Show Name": self.showname,
            "Show Date": self.showdate,
            "Show Time": self.showtime,
            "Ticket Price": self.tickprice,
            "Ticket Amount": self.tickamt,
        }
        self.save()
        return True, f"Show {self.showid} registered.", self.shows[self.showid]

    def remove_show(self, showid):
        self.load_shows()
        sid = str(showid).strip()

        if not sid:
            return False, "Error: Please enter a Show ID to remove.", None

        if sid not in self.shows:
            return False, f"Error: Show ID '{sid}' not found.", None

        removed_info = self.shows.pop(sid)
        self.save()
        return True, f"Show {sid} removed.", {"Show ID": sid, **removed_info}

    def load_shows(self):
        try:
            self.shows = {}
            for row in readcsv(SHOW_REG):
                sid = str(row.get("Show ID", "")).strip().upper()
                if not sid:
                    continue
                self.shows[sid] = {
                    "Show Name": row.get("Show Name", ""),
                    "Show Date": row.get("Show Date", ""),
                    "Show Time": row.get("Show Time", ""),
                    "Ticket Price": float(row.get("Ticket Price", 0.0)),
                    "Ticket Amount": int(row.get("Ticket Amount", 0)),
                }
        except (csv.Error, TypeError, ValueError):
            print(f"Error, cannot read {SHOW_REG}.")

    def save(self):
        try:
            fieldnames = [
                "Show ID",
                "Show Name",
                "Show Date",
                "Show Time",
                "Ticket Price",
                "Ticket Amount",
            ]
            rows = list()
            for sid, info in self.shows.items():
                rows.append(
                    {
                        "Show ID": sid,
                        "Show Name": info["Show Name"],
                        "Show Date": info["Show Date"],
                        "Show Time": info["Show Time"],
                        "Ticket Price": f"{float(info['Ticket Price']):.2f}",
                        "Ticket Amount": int(info["Ticket Amount"]),
                    }
                )
            writecsv(SHOW_REG, fieldnames, rows)
        except (csv.Error, TypeError, ValueError):
            print(f"Error, cannot write {SHOW_REG}.")


class booking(show):
    def __init__(
        self,
        showid="",
        showname="",
        showdate="",
        showtime="",
        tickprice=0.0,
        tickamt=0,
    ):
        super().__init__(showid, showname, showdate, showtime, tickprice, tickamt)
        self.session = ""
        self.bookings = {}
        self.load()

    def load(self):
        try:
            self.bookings = {}
            for row in readcsv(BOOKING_LOG):
                booking_id = str(row.get("Booking ID", "")).strip().upper()
                if not booking_id:
                    continue
                calc_flag = str(row.get("Calculated", "")).strip().lower() in ("true", "yes", "1")
                self.bookings[booking_id] = {
                    "showID": str(row.get("Show ID", "")).strip().upper(),
                    "tickSold": int(row.get("Tickets Booked", 0)),
                    "status": row.get("Status", "Confirmed"),
                    "totalAmount": float(row.get("Total Amount", 0.0)),
                    "calculated": calc_flag,
                }
        except (csv.Error, TypeError, ValueError):
            print(f"Error, cannot read {BOOKING_LOG}.")

    def save_bookings(self):
        try:
            fieldnames = [
                "Booking ID",
                "Show ID",
                "Tickets Booked",
                "Status",
                "Total Amount",
                "Calculated",
            ]
            rows = list()
            for bid, b_info in self.bookings.items():
                rows.append(
                    {
                        "Booking ID": bid,
                        "Show ID": b_info["showID"],
                        "Tickets Booked": b_info["tickSold"],
                        "Status": b_info["status"],
                        "Total Amount": f"{float(b_info['totalAmount']):.2f}",
                        "Calculated": "Yes" if b_info.get("calculated") else "No",
                    }
                )
            writecsv(BOOKING_LOG, fieldnames, rows)
        except (csv.Error, TypeError, ValueError):
            print(f"Error, cannot write {BOOKING_LOG}.")

    def availshow(self):
        self.load_shows()
        listings = list()
        for sid, info in self.shows.items():
            available = int(info["Ticket Amount"])
            listings.append(
                {
                    "showid": sid,
                    "showname": info["Show Name"],
                    "showdate": info["Show Date"],
                    "showtime": info["Show Time"],
                    "tickprice": float(info["Ticket Price"]),
                    "tickamt": available,
                    "sold_out": available <= 0,
                }
            )
        return listings

    def is_booking_calculated(self, booking_id):
        self.load()
        bid = str(booking_id).strip().upper()
        if bid not in self.bookings:
            return False
        return bool(self.bookings[bid].get("calculated", False))

    def active_bookings(self):
        self.load_shows()
        self.load()
        active = list()
        for bid, b_info in self.bookings.items():
            if b_info.get("status") == "Confirmed":
                sid = b_info["showID"]
                show_name = self.shows[sid]["Show Name"] if sid in self.shows else sid
                active.append(
                    {
                        "booking_id": bid,
                        "showid": sid,
                        "showname": show_name,
                        "tickets": int(b_info["tickSold"]),
                        "total_amount": float(b_info["totalAmount"]),
                        "calculated": bool(b_info.get("calculated", False)),
                    }
                )
        return active

    def create_booking(self, selected_id, qty):
        self.load_shows()
        self.load()
        selected_id = str(selected_id).strip().upper()
        if selected_id not in self.shows:
            return False, "Invalid Show ID!", None

        show_record = self.shows[selected_id]
        show_name = show_record["Show Name"]
        available = int(show_record["Ticket Amount"])

        if available <= 0:
            return False, "Sorry, this show is sold out!", None
        if qty <= 0:
            return False, "Error: Ticket quantity must be at least 1.", None
        if qty > available:
            return False, f"Error: Not enough tickets! Only {available} left.", None

        booking_number = 1001 + len(self.bookings)
        booking_id = f"BK{booking_number}"
        while booking_id in self.bookings:
            booking_number += 1
            booking_id = f"BK{booking_number}"

        show_record["Ticket Amount"] = available - qty
        total_amount = float(show_record["Ticket Price"]) * qty

        self.session = booking_id
        self.bookings[booking_id] = {
            "showID": selected_id,
            "tickSold": qty,
            "status": "Confirmed",
            "totalAmount": total_amount,
            "calculated": False,
        }

        self.save()
        self.save_bookings()

        receipt = {
            "Booking ID": booking_id,
            "Show ID": selected_id,
            "Show Name": show_name,
            "Show Date": show_record["Show Date"],
            "Show Time": show_record["Show Time"],
            "Tickets Booked": qty,
            "Remaining Tickets": show_record["Ticket Amount"],
            "Ticket Price": float(show_record["Ticket Price"]),
            "Total Amount": total_amount,
            "Status": "Confirmed",
        }
        return True, "Booking successfully confirmed!", receipt


class cancellation(booking):
    def __init__(self):
        super().__init__()
        self.enterid = ""

    def cancel_booking(self, enterid):
        self.load_shows()
        self.load()
        self.enterid = str(enterid).strip().upper()

        if not (
            len(self.enterid) == 6
            and self.enterid.startswith("BK")
            and self.enterid[2:].isdigit()
        ):
            return (
                False,
                "Invalid Input: Booking ID is only in the form of string: BK followed by 4 numbers only.",
                None,
            )

        self.session = self.enterid

        if self.session not in self.bookings:
            return False, "Invalid Booking ID!", None

        b_info = self.bookings[self.session]
        if b_info.get("status") == "Cancelled":
            return False, "This booking is already cancelled.", None

        showID = b_info["showID"]
        tickSold = int(b_info["tickSold"])
        showName = self.shows[showID]["Show Name"] if showID in self.shows else showID

        if showID in self.shows:
            self.shows[showID]["Ticket Amount"] = (
                int(self.shows[showID]["Ticket Amount"]) + tickSold
            )

        b_info["status"] = "Cancelled"
        b_info["totalAmount"] = 0.0

        self.save()
        self.save_bookings()

        details = {
            "Booking ID": self.session,
            "Show Name": showName,
            "Cancelled Tickets": tickSold,
            "Available Tickets": self.shows[showID]["Ticket Amount"]
            if showID in self.shows
            else 0,
            "Status": "Cancelled",
        }
        return True, "Booking successfully cancelled!", details


class payment_calculator(cancellation):
    def __init__(self):
        super().__init__()
        self.bookID = ""
        self.tickAmt = 0
        self.tickSold = 0
        self.totalAmount = 0.0

    def calculate_payment(self, bookID, selected_showid, quantity):
        self.load_shows()
        self.load()
        self.bookID = str(bookID).strip().upper()
        sid = str(selected_showid).strip().upper()

        if not self.bookID:
            return False, "Error: Please enter a Booking ID.", None

        if self.bookID not in self.bookings:
            return False, f"Error: Booking ID '{self.bookID}' does not exist.", None

        b_info = self.bookings[self.bookID]
        if b_info.get("status") == "Cancelled":
            return False, f"Error: Booking ID '{self.bookID}' has been cancelled.", None

        if self.is_booking_calculated(self.bookID):
            return False, f"Error: Booking ID '{self.bookID}' has already been calculated.", None

        if sid not in self.shows:
            return False, "Invalid Show ID! Please try again.", None

        if sid != b_info["showID"]:
            return (
                False,
                f"Error: Show ID '{sid}' does not match Booking '{self.bookID}' ({b_info['showID']}).",
                None,
            )

        if quantity is None or quantity <= 0:
            return False, "Invalid ticket quantity! Please try again.", None

        booked_qty = int(b_info["tickSold"])
        if quantity != booked_qty:
            return (
                False,
                f"Error: Ticket quantity must match booked quantity ({booked_qty}) for '{self.bookID}'.",
                None,
            )

        info = self.shows[sid]
        self.showid = sid
        self.showname = info["Show Name"]
        self.showdate = info["Show Date"]
        self.showtime = info["Show Time"]
        self.tickprice = float(info["Ticket Price"])

        self.tickAmt = booked_qty
        self.tickSold = booked_qty
        self.totalAmount = self.tickprice * booked_qty

        self.bookings[self.bookID]["calculated"] = True
        self.save_bookings()

        receipt = {
            "Booking ID": self.bookID,
            "Show ID": self.showid,
            "Show Name": self.showname,
            "Show Date": self.showdate,
            "Show Time": self.showtime,
            "Ticket Quantity": self.tickAmt,
            "Ticket Sold": self.tickSold,
            "Ticket Price": self.tickprice,
            "Total Amount": self.totalAmount,
        }
        return True, "Payment calculated.", receipt

    def get_receipt(self, bookID):
        self.load_shows()
        self.load()
        bid = str(bookID).strip().upper()
        if bid not in self.bookings:
            return None

        b_info = self.bookings[bid]
        if not b_info.get("calculated", False):
            return None
        sid = b_info["showID"]
        qty = int(b_info["tickSold"])
        total_amount = float(b_info["totalAmount"])

        if sid in self.shows:
            info = self.shows[sid]
            show_name = info["Show Name"]
            show_date = info["Show Date"]
            show_time = info["Show Time"]
            tick_price = float(info["Ticket Price"])
        else:
            show_name = sid
            show_date = "N/A"
            show_time = "N/A"
            tick_price = (total_amount / qty) if qty > 0 else 0.0

        return {
            "Booking ID": bid,
            "Show ID": sid,
            "Show Name": show_name,
            "Show Date": show_date,
            "Show Time": show_time,
            "Ticket Quantity": qty,
            "Ticket Sold": qty,
            "Ticket Price": tick_price,
            "Total Amount": total_amount,
        }


class sales_summary(payment_calculator):
    def __init__(self):
        super().__init__()
        self.bookTotal = 0
        self.bookCon = 0
        self.revTotal = 0.0

    def generate_summary(self):
        self.load_shows()
        self.load()
        self.bookCon = sum(
            1
            for b in self.bookings.values()
            if b.get("status") == "Confirmed" and b.get("calculated", False)
        )
        self.bookTotal = self.bookCon
        self.revTotal = 0.0
        total_tickets_sold = 0
        per_show = list()

        for sid, info in self.shows.items():
            showname = info["Show Name"]
            tickamt = int(info["Ticket Amount"])
            tickprice = float(info["Ticket Price"])

            tickSold = 0
            for b_info in self.bookings.values():
                if (
                    b_info["showID"] == sid
                    and b_info.get("status") == "Confirmed"
                    and b_info.get("calculated", False)
                ):
                    tickSold += int(b_info["tickSold"])

            if tickSold == 0:
                continue

            show_rev = tickSold * tickprice
            total_tickets_sold += tickSold
            self.revTotal += show_rev

            per_show.append(
                {
                    "showid": sid,
                    "showname": showname,
                    "tickSold": tickSold,
                    "tickamt": tickamt,
                    "show_rev": show_rev,
                }
            )

        return {
            "bookTotal": self.bookTotal,
            "bookCon": self.bookCon,
            "total_tickets_sold": total_tickets_sold,
            "revTotal": self.revTotal,
            "per_show": per_show,
        }

#VIEW(GUI)
class StaffLoginView:
    def __init__(self, root, on_success):
        self.frame = tk.Frame(root, bg="#0F172A")
        self.frame.pack(fill="both", expand=True)

        card = tk.Frame(self.frame, bg="#FFFFFF", padx=36, pady=32)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="STAGEPASS STAFF PORTAL", font=("Segoe UI", 14, "bold"), fg="#0F172A", bg="#FFFFFF").pack(pady=(0, 4))
        tk.Label(card, text="Authorized Staff Sign In", font=("Segoe UI", 9), fg="#64748B", bg="#FFFFFF").pack(pady=(0, 18))

        tk.Label(card, text="Username", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF", anchor="w").pack(fill="x")
        self.user_entry = tk.Entry(card, font=("Segoe UI", 10), bg="#F8FAFC", width=28, relief="solid", bd=1)
        self.user_entry.pack(pady=(2, 12), ipady=4)
        self.user_entry.focus_set()

        tk.Label(card, text="Password", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF", anchor="w").pack(fill="x")
        self.pass_entry = tk.Entry(card, font=("Segoe UI", 10), bg="#F8FAFC", width=28, show="*", relief="solid", bd=1)
        self.pass_entry.pack(pady=(2, 10), ipady=4)

        self.err_lbl = tk.Label(card, text="", font=("Segoe UI", 9, "bold"), fg="#DC2626", bg="#FFFFFF")
        self.err_lbl.pack(pady=(0, 8))

        def login():
            u = self.user_entry.get().strip().lower()
            p = self.pass_entry.get().strip()
            if STAFF_ACCOUNTS.get(u) == p:
                self.frame.destroy()
                on_success(u)
            else:
                self.err_lbl.config(text="Invalid username or password")

        tk.Button(card, text="Sign In", font=("Segoe UI", 10, "bold"), bg="#2563EB", fg="#FFFFFF", relief="flat", pady=6, cursor="hand2", command=login).pack(fill="x")
        tk.Label(card, text="Default: admin (staff123)", font=("Segoe UI", 8), fg="#94A3B8", bg="#FFFFFF").pack(pady=(12, 0))
        self.pass_entry.bind("<Return>", lambda e: login())


class TicketBookingView:
    def __init__(self, root, staff_name="Staff", on_logout=None):
        self.root = root
        self.root.title("Stage Show Ticket Booking Assistant")
        self.root.geometry("1060x720")
        self.root.configure(bg="#F1F5F9")
        self.status_var = tk.StringVar(value="")
        self._booked_rows = []
        self.on_booked_select = None

        self.wrap = tk.Frame(root, bg="#F1F5F9")
        self.wrap.pack(fill="both", expand=True)

        hdr = tk.Frame(self.wrap, bg="#0F172A", height=50, padx=16)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="STAGE SHOW TICKET BOOKING ASSISTANT", font=("Segoe UI", 12, "bold"), fg="#FFFFFF", bg="#0F172A").pack(side="left", pady=12)
        tk.Button(hdr, text="Logout", font=("Segoe UI", 9, "bold"), bg="#EF4444", fg="#FFFFFF", relief="flat", padx=10, cursor="hand2", command=lambda: (self.wrap.destroy(), on_logout())).pack(side="right", pady=11)
        tk.Label(hdr, text=f"Staff: {staff_name.capitalize()}", font=("Segoe UI", 9, "bold"), fg="#34D399", bg="#0F172A").pack(side="right", padx=14)

        body = tk.Frame(self.wrap, bg="#F1F5F9", padx=14, pady=10)
        body.pack(fill="both", expand=True)
        left = tk.Frame(body, bg="#F1F5F9")
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))

        def entry(p, w):
            return tk.Entry(p, width=w, font=("Segoe UI", 10), bg="#F8FAFC", relief="solid", bd=1)

        def btn(p, t, c):
            return tk.Button(p, text=t, font=("Segoe UI", 9, "bold"), bg=c, fg="#FFFFFF", relief="flat", padx=10, pady=4, cursor="hand2")

        f1 = tk.LabelFrame(left, text=" Show Registration ", font=("Segoe UI", 9, "bold"), bg="#FFFFFF", padx=10, pady=8)
        f1.pack(fill="x", pady=(0, 6))
        self.reg_showid = entry(f1, 10)
        self.reg_showname = entry(f1, 18)
        date_frame = tk.Frame(f1, bg="#FFFFFF")
        self.reg_day = ttk.Combobox(
            date_frame, values=[f"{d:02d}" for d in range(1, 32)], width=3, state="readonly"
        )
        self.reg_month = ttk.Combobox(
            date_frame, values=[f"{m:02d}" for m in range(1, 13)], width=3, state="readonly"
        )
        self.reg_year = ttk.Combobox(
            date_frame, values=[f"{y:02d}" for y in range(25, 36)], width=3, state="readonly"
        )
        self.reg_day.set("01")
        self.reg_month.set("01")
        self.reg_year.set("26")
        self.reg_day.pack(side="left", padx=(0, 2))
        self.reg_month.pack(side="left", padx=(0, 2))
        self.reg_year.pack(side="left")
        self.reg_showdate = date_frame
        self.reg_showtime = entry(f1, 11)
        self.reg_tickprice = entry(f1, 9)
        self.reg_tickamt = entry(f1, 8)
        reg_items = (
            ("ID (5-digit)", self.reg_showid),
            ("Title", self.reg_showname),
            ("Date (DD-MM-YY)", self.reg_showdate),
            ("Time", self.reg_showtime),
            ("Price (RM)", self.reg_tickprice),
            ("Tickets", self.reg_tickamt),
        )
        for i, (lbl, w) in enumerate(reg_items):
            r, c = divmod(i, 3)
            tk.Label(f1, text=lbl, font=("Segoe UI", 8, "bold"), fg="#64748B", bg="#FFFFFF").grid(row=r * 2, column=c, sticky="w", padx=6)
            w.grid(row=r * 2 + 1, column=c, sticky="w", padx=6, pady=(0, 4))
        self.btn_register = btn(f1, "+ Register", "#2563EB")
        self.btn_register.grid(row=1, column=3, padx=8)
        self.btn_remove_show = btn(f1, "Remove", "#EF4444")
        self.btn_remove_show.grid(row=3, column=3, padx=8)

        self.status_lbl = tk.Label(
            left,
            textvariable=self.status_var,
            font=("Segoe UI", 9, "bold"),
            bg="#E2E8F0",
            fg="#DC2626",
            anchor="w",
            padx=10,
            pady=4,
        )
        self.status_lbl.pack(fill="x", pady=(0, 6))

        f2 = tk.LabelFrame(left, text=" Show List ", font=("Segoe UI", 9, "bold"), bg="#FFFFFF", padx=10, pady=6)
        f2.pack(fill="both", expand=True, pady=(0, 6))
        show_list_wrap = tk.Frame(f2, bg="#FFFFFF")
        show_list_wrap.pack(fill="both", expand=True, pady=(0, 6))
        show_scroll = tk.Scrollbar(show_list_wrap, orient="vertical")
        self.show_listbox = tk.Listbox(
            show_list_wrap,
            height=4,
            font=("Consolas", 10),
            bg="#F8FAFC",
            selectbackground="#DBEAFE",
            selectforeground="#1E40AF",
            relief="solid",
            bd=1,
            yscrollcommand=show_scroll.set,
        )
        show_scroll.config(command=self.show_listbox.yview)
        show_scroll.pack(side="right", fill="y")
        self.show_listbox.pack(side="left", fill="both", expand=True)
        self.show_listbox.bind("<<ListboxSelect>>", self._fill_id)
        row2 = tk.Frame(f2, bg="#FFFFFF")
        row2.pack(fill="x")
        tk.Label(row2, text="Show ID:", font=("Segoe UI", 9, "bold"), bg="#FFFFFF").pack(side="left")
        self.book_showid = entry(row2, 11)
        self.book_showid.pack(side="left", padx=(4, 12))
        tk.Label(row2, text="Qty:", font=("Segoe UI", 9, "bold"), bg="#FFFFFF").pack(side="left")
        self.book_qty = entry(row2, 8)
        self.book_qty.pack(side="left", padx=(4, 12))
        self.btn_book = btn(row2, "Confirm Booking", "#10B981")
        self.btn_book.pack(side="left")

        f_booked = tk.LabelFrame(left, text=" Booked Session ", font=("Segoe UI", 9, "bold"), bg="#FFFFFF", padx=10, pady=6)
        f_booked.pack(fill="both", expand=True, pady=(0, 6))
        booked_wrap = tk.Frame(f_booked, bg="#FFFFFF")
        booked_wrap.pack(fill="both", expand=True)
        booked_scroll = tk.Scrollbar(booked_wrap, orient="vertical")
        self.booked_text = tk.Text(
            booked_wrap,
            height=4,
            font=("Consolas", 10),
            bg="#F8FAFC",
            fg="#0F172A",
            relief="solid",
            bd=1,
            wrap="none",
            cursor="hand2",
            state="disabled",
            yscrollcommand=booked_scroll.set,
        )
        self.booked_text.tag_configure("calculated", foreground="#DC2626", font=("Consolas", 10, "bold"))
        self.booked_text.tag_configure("selected_row", background="#DBEAFE")
        booked_scroll.config(command=self.booked_text.yview)
        booked_scroll.pack(side="right", fill="y")
        self.booked_text.pack(side="left", fill="both", expand=True)
        self.booked_text.bind("<Button-1>", self._on_booked_click)

        f3 = tk.LabelFrame(left, text=" Booking Cancellation ", font=("Segoe UI", 9, "bold"), bg="#FFFFFF", padx=10, pady=8)
        f3.pack(fill="x", pady=(0, 6))
        tk.Label(f3, text="Booking ID:", font=("Segoe UI", 9, "bold"), bg="#FFFFFF").pack(side="left")
        self.cancel_id = entry(f3, 14)
        self.cancel_id.pack(side="left", padx=(6, 12))
        self.btn_cancel = btn(f3, "Cancel Booking", "#EF4444")
        self.btn_cancel.pack(side="left")

        f4 = tk.LabelFrame(left, text=" Payment Calculator ", font=("Segoe UI", 9, "bold"), bg="#FFFFFF", padx=10, pady=8)
        f4.pack(fill="x", pady=(0, 6))
        tk.Label(f4, text="Booking ID:", font=("Segoe UI", 9, "bold"), bg="#FFFFFF").pack(side="left")
        self.calc_bookid = entry(f4, 10)
        self.calc_bookid.pack(side="left", padx=(4, 8))
        tk.Label(f4, text="Show ID:", font=("Segoe UI", 9, "bold"), bg="#FFFFFF").pack(side="left")
        self.calc_showid = entry(f4, 9)
        self.calc_showid.pack(side="left", padx=(4, 8))
        tk.Label(f4, text="Qty:", font=("Segoe UI", 9, "bold"), bg="#FFFFFF").pack(side="left")
        self.calc_qty = entry(f4, 6)
        self.calc_qty.pack(side="left", padx=(4, 10))
        self.btn_calc = btn(f4, "Calculate", "#2563EB")
        self.btn_calc.pack(side="left")

        self.btn_summary = btn(left, "Sales Summary", "#0F172A")
        self.btn_summary.pack(fill="x")

        right = tk.LabelFrame(body, text=" Receipt & Summary Output ", font=("Segoe UI", 9, "bold"), bg="#FFFFFF", width=350, padx=10, pady=8)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        self.output_text = tk.Text(right, font=("Consolas", 10), bg="#0F172A", fg="#F8FAFC", relief="flat", padx=10, pady=10)
        self.output_text.pack(fill="both", expand=True)

    def _fill_id(self, _):
        if self.show_listbox.curselection():
            sid = self.show_listbox.get(self.show_listbox.curselection()[0]).split("|")[0].strip()
            for box in (self.book_showid, self.reg_showid):
                box.delete(0, tk.END)
                box.insert(0, sid)

    def _on_booked_click(self, event):
        idx_str = self.booked_text.index(f"@{event.x},{event.y}")
        line_num = int(idx_str.split(".")[0]) - 1
        if 0 <= line_num < len(self._booked_rows):
            b = self._booked_rows[line_num]
            self.booked_text.config(state="normal")
            self.booked_text.tag_remove("selected_row", "1.0", tk.END)
            self.booked_text.tag_add("selected_row", f"{line_num + 1}.0", f"{line_num + 1}.end+1c")
            self.booked_text.config(state="disabled")

            self.cancel_id.delete(0, tk.END)
            self.cancel_id.insert(0, b["booking_id"])
            self.calc_bookid.delete(0, tk.END)
            self.calc_bookid.insert(0, b["booking_id"])
            self.calc_showid.delete(0, tk.END)
            self.calc_showid.insert(0, b["showid"])
            self.calc_qty.delete(0, tk.END)
            self.calc_qty.insert(0, str(b["tickets"]))

            if self.on_booked_select:
                self.on_booked_select(b)
        return "break"

    def refresh_shows(self, listings):
        self.show_listbox.delete(0, tk.END)
        for x in listings:
            st = "SOLD OUT" if x["sold_out"] else f"Avail: {x['tickamt']}"
            self.show_listbox.insert(tk.END, f"{x['showid']} | {x['showname']} | {x['showdate']} ({x['showtime']}) | RM{x['tickprice']:.2f} | {st}")

    def refresh_bookings(self, active_list):
        self._booked_rows = list(active_list)
        self.booked_text.config(state="normal")
        self.booked_text.delete("1.0", tk.END)
        for i, b in enumerate(active_list):
            if i > 0:
                self.booked_text.insert(tk.END, "\n")
            line = f"{b['booking_id']} | {b['showid']} ({b['showname']}) | Qty: {b['tickets']} | RM{b['total_amount']:.2f}"
            self.booked_text.insert(tk.END, line)
            if b.get("calculated"):
                self.booked_text.insert(tk.END, "  Calculated", "calculated")
        self.booked_text.config(state="disabled")

    def write_output(self, text):
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, text)

    def get_reg_showdate(self):
        return f"{self.reg_day.get()}-{self.reg_month.get()}-{self.reg_year.get()}"

    def set_status(self, msg, is_error=True):
        self.status_lbl.config(fg="#DC2626" if is_error else "#0F172A")
        self.status_var.set(msg)

#CONTROLLER
class TicketBookingController:
    def __init__(self, models, view):
        self.show_model = models["show"]
        self.booking_model = models["booking"]
        self.cancellation_model = models["cancellation"]
        self.payment_model = models["payment_calculator"]
        self.sales_model = models["sales_summary"]
        self.view = view

        self.view.root.report_callback_exception = self.handle_callback_exception
        self.view.btn_register.config(command=self.handle_register_show)
        self.view.btn_remove_show.config(command=self.handle_remove_show)
        self.view.btn_book.config(command=self.handle_create_booking)
        self.view.btn_cancel.config(command=self.handle_cancel_booking)
        self.view.btn_calc.config(command=self.handle_calculate_payment)
        self.view.btn_summary.config(command=self.handle_sales_summary)
        self.view.on_booked_select = self.handle_select_booking

        self.refresh_all()

    def handle_callback_exception(self, exc, val, tb):
        self.view.set_status(f"Error: {val}")

    def refresh_all(self):
        listings = self.booking_model.availshow()
        self.view.refresh_shows(listings)
        active = self.booking_model.active_bookings()
        self.view.refresh_bookings(active)

    def handle_register_show(self):
        try:
            showid = checkstr(self.view.reg_showid.get())
            showname = checkstr(self.view.reg_showname.get())
            showdate = checkstr(self.view.get_reg_showdate())
            showtime = checkstr(self.view.reg_showtime.get())
            raw_price = self.view.reg_tickprice.get().strip()
            raw_amt = self.view.reg_tickamt.get().strip()

            if not showid or not showname or not showdate or not showtime or not raw_price or not raw_amt:
                self.view.set_status("Error: Please fill in all show registration fields.")
                return

            if checkdate(showdate) is None:
                self.view.set_status("Error: Invalid date/month. Date must be a valid calendar date in DD-MM-YY format (e.g. 01-04-26).")
                return

            tickprice = checkfloat(raw_price)
            if tickprice is None:
                self.view.set_status("Error: Ticket price must be a valid number.")
                return

            tickamt = checkint(raw_amt)
            if tickamt is None:
                self.view.set_status("Error: Ticket quantity must be a valid whole number.")
                return

            if tickprice < 0:
                self.view.set_status("Error: Ticket price cannot be negative.")
                return

            if tickamt <= 0:
                self.view.set_status("Error: Ticket quantity must be at least 1 (cannot register with 0 tickets).")
                return

            ok, msg, record = self.show_model.register_show(
                showid, showname, showdate, showtime, tickprice, tickamt
            )
            if not ok or not record:
                self.view.set_status(msg)
                return

            self.view.set_status("")
            self.refresh_all()
        except (ValueError, TypeError) as err:
            self.view.set_status(f"Error: Invalid input ({err}).")

    def handle_remove_show(self):
        target_id = self.view.reg_showid.get().strip()
        if not target_id and self.view.show_listbox.curselection():
            idx = self.view.show_listbox.curselection()[0]
            listings = self.booking_model.availshow()
            target_id = listings[idx]["showid"]

        ok, msg, _ = self.show_model.remove_show(target_id)
        self.refresh_all()
        self.view.set_status("" if ok else msg)

    def handle_create_booking(self):
        selected_id = self.view.book_showid.get().strip()
        if not selected_id and self.view.show_listbox.curselection():
            idx = self.view.show_listbox.curselection()[0]
            listings = self.booking_model.availshow()
            selected_id = listings[idx]["showid"]

        qty = checkint(self.view.book_qty.get())
        if qty is None:
            self.view.set_status("Error: Please enter a valid integer quantity.")
            return

        ok, msg, receipt = self.booking_model.create_booking(selected_id, qty)
        self.refresh_all()

        if ok and receipt:
            self.view.set_status("")
            self.view.calc_bookid.delete(0, tk.END)
            self.view.calc_bookid.insert(0, receipt["Booking ID"])
            self.view.calc_showid.delete(0, tk.END)
            self.view.calc_showid.insert(0, receipt["Show ID"])
            self.view.calc_qty.delete(0, tk.END)
            self.view.calc_qty.insert(0, str(receipt["Tickets Booked"]))
        else:
            self.view.set_status(msg)

    def handle_cancel_booking(self):
        enterid = self.view.cancel_id.get().strip().upper()
        ok, msg, _ = self.cancellation_model.cancel_booking(enterid)
        self.refresh_all()
        self.view.set_status(msg, is_error=not ok)

    def handle_calculate_payment(self):
        bookID = self.view.calc_bookid.get().strip().upper()
        selected_showid = self.view.calc_showid.get().strip().upper()
        quantity = checkint(self.view.calc_qty.get())
        if quantity is None:
            self.view.set_status("Invalid input! Please enter a valid number.")
            return

        ok, msg, receipt = self.payment_model.calculate_payment(
            bookID, selected_showid, quantity
        )
        if ok and receipt:
            self.view.set_status("")
            self.refresh_all()
            self.view.write_output(self.format_receipt(receipt))
        else:
            self.view.set_status(msg)

    def format_receipt(self, receipt):
        return (
            "======================================\n"
            "             BOOKING RECEIPT\n"
            "======================================\n"
            f"Booking ID       : {receipt['Booking ID']}\n"
            f"Show ID          : {receipt['Show ID']}\n"
            f"Show Name        : {receipt['Show Name']}\n"
            f"Show Date        : {receipt['Show Date']}\n"
            f"Show Time        : {receipt['Show Time']}\n"
            f"Ticket Quantity  : {receipt['Ticket Quantity']}\n"
            f"Ticket Sold      : {receipt['Ticket Sold']}\n"
            f"Ticket Price     : RM {receipt['Ticket Price']:.2f}\n"
            "--------------------------------------\n"
            f"Total Amount     : RM {receipt['Total Amount']:.2f}\n"
            "--------------------------------------"
        )

    def handle_select_booking(self, booking_row):
        if not booking_row.get("calculated", False):
            self.view.set_status(
                f"Booking '{booking_row['booking_id']}' has not been calculated yet."
            )
            return
        receipt = self.payment_model.get_receipt(booking_row["booking_id"])
        if receipt:
            self.view.set_status("")
            self.view.write_output(self.format_receipt(receipt))

    def handle_sales_summary(self):
        summary = self.sales_model.generate_summary()
        lines = ["===== BOOKING & SALES SUMMARY REPORT ====="]
        if not summary["per_show"]:
            lines.append("No active bookings.")
            lines.append("-" * 45)
        for item in summary["per_show"]:
            lines.append(f"Show ID {item['showid']} : {item['showname']}")
            lines.append(f"  Tickets Sold      : {item['tickSold']}")
            lines.append(f"  Remaining Tickets : {item['tickamt']}")
            lines.append(f"  Show Revenue      : RM{item['show_rev']:.2f}")
            lines.append("-" * 43)

        lines.append(f"Total Bookings        : {summary['bookTotal']}")
        lines.append(f"Confirmed Bookings    : {summary['bookCon']}")
        lines.append(f"Total Tickets Sold    : {summary['total_tickets_sold']}")
        lines.append(f"Total Revenue         : RM{summary['revTotal']:.2f}")
        lines.append("=" * 43)

        self.view.set_status("")
        self.view.write_output("\n".join(lines))


def run_app(root):
    root.title("Staff Login - STAGEPASS Stage Show Ticket Booking System")
    root.geometry("760x480")

    def start_main(user):
        models = {
            "show": show(),
            "booking": booking(),
            "cancellation": cancellation(),
            "payment_calculator": payment_calculator(),
            "sales_summary": sales_summary(),
        }
        TicketBookingController(
            models, TicketBookingView(root, staff_name=user, on_logout=lambda: run_app(root))
        )

    StaffLoginView(root, on_success=start_main)


if __name__ == "__main__":
    root = tk.Tk()
    run_app(root)
    root.mainloop()