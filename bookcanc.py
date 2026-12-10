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