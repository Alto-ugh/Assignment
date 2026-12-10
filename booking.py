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