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