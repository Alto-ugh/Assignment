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