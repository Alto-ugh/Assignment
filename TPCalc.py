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