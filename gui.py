import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import webbrowser
import os

from scraper import run_scraper
from report_generator import generate_report
from config import CSV_FILE


class ThreatIntelGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Threat Intelligence Dashboard")
        self.root.geometry("1400x800")
        self.root.configure(bg="#0d1117")

        self.current_df = pd.DataFrame()

        self.create_widgets()
        self.load_data()

    def create_widgets(self):

        # ==========================
        # TITLE
        # ==========================

        title = tk.Label(
            self.root,
            text="Threat Intelligence Dashboard",
            font=("Arial", 22, "bold"),
            bg="#0d1117",
            fg="#00ff88"
        )
        title.pack(pady=15)

        # ==========================
        # BUTTON FRAME
        # ==========================

        button_frame = tk.Frame(
            self.root,
            bg="#0d1117"
        )
        button_frame.pack(pady=10)

        tk.Button(
            button_frame,
            text="Run Scraper",
            width=18,
            command=self.run_scraper_gui
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            button_frame,
            text="Generate Report",
            width=18,
            command=self.generate_report_gui
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            button_frame,
            text="Export Results",
            width=18,
            command=self.export_results
        ).grid(row=0, column=2, padx=5)

        tk.Button(
            button_frame,
            text="Refresh",
            width=18,
            command=self.load_data
        ).grid(row=0, column=3, padx=5)

        # ==========================
        # SEARCH FRAME
        # ==========================

        search_frame = tk.Frame(
            self.root,
            bg="#0d1117"
        )
        search_frame.pack(pady=10)

        tk.Label(
            search_frame,
            text="Search:",
            bg="#0d1117",
            fg="#00ff88"
        ).grid(row=0, column=0, padx=5)

        self.search_entry = tk.Entry(
            search_frame,
            width=40
        )
        self.search_entry.grid(row=0, column=1, padx=5)

        tk.Button(
            search_frame,
            text="Search",
            command=self.search_articles
        ).grid(row=0, column=2, padx=5)

        tk.Label(
            search_frame,
            text="Source:",
            bg="#0d1117",
            fg="#00ff88"
        ).grid(row=0, column=3, padx=10)

        self.source_var = tk.StringVar()

        self.source_dropdown = ttk.Combobox(
            search_frame,
            textvariable=self.source_var,
            state="readonly",
            width=25
        )

        self.source_dropdown["values"] = (
            "All Sources",
            "The Hacker News",
            "SecurityWeek"
        )

        self.source_dropdown.current(0)

        self.source_dropdown.grid(
            row=0,
            column=4,
            padx=5
        )

        self.source_dropdown.bind(
            "<<ComboboxSelected>>",
            self.filter_source
        )

        # ==========================
        # STATS
        # ==========================

        self.stats_label = tk.Label(
            self.root,
            text="Loading statistics...",
            bg="#0d1117",
            fg="#00ff88",
            font=("Consolas", 12)
        )
        self.stats_label.pack(pady=10)

        # ==========================
        # TABLE
        # ==========================

        table_frame = tk.Frame(
            self.root,
            bg="#0d1117"
        )
        table_frame.pack(
            fill=tk.BOTH,
            expand=True,
            padx=10,
            pady=10
        )

        columns = (
            "Title",
            "Source",
            "Date",
            "Collected",
            "Link"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        self.tree.heading("Title", text="Title")
        self.tree.heading("Source", text="Source")
        self.tree.heading("Date", text="Date")
        self.tree.heading("Collected", text="Collected")
        self.tree.heading("Link", text="Link")

        self.tree.column("Title", width=500)
        self.tree.column("Source", width=150)
        self.tree.column("Date", width=150)
        self.tree.column("Collected", width=180)
        self.tree.column("Link", width=350)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(
            side=tk.LEFT,
            fill=tk.BOTH,
            expand=True
        )

        scrollbar.pack(
            side=tk.RIGHT,
            fill=tk.Y
        )

        self.tree.bind(
            "<Double-1>",
            self.open_article
        )

    # ==========================
    # LOAD DATA
    # ==========================

    def load_data(self):

        try:

            if not os.path.exists(CSV_FILE):
                return

            df = pd.read_csv(CSV_FILE)

            self.current_df = df.copy()

            self.populate_table(df)

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

    # ==========================
    # POPULATE TABLE
    # ==========================

    def populate_table(self, df):

        self.tree.delete(
            *self.tree.get_children()
        )

        for _, row in df.iterrows():

            self.tree.insert(
                "",
                tk.END,
                values=(
                    row["Title"],
                    row["Source"],
                    row["Date"],
                    row["Collected"],
                    row["Link"]
                )
            )

        self.update_stats(df)

    # ==========================
    # UPDATE STATS
    # ==========================

    def update_stats(self, df):

        total_articles = len(df)

        total_sources = df["Source"].nunique()

        latest_update = "N/A"

        if total_articles > 0:
            latest_update = df["Collected"].iloc[0]

        self.stats_label.config(
            text=(
                f"Total Articles : {total_articles}\n"
                f"Sources         : {total_sources}\n"
                f"Last Update     : {latest_update}"
            )
        )

    # ==========================
    # SEARCH
    # ==========================

    def search_articles(self):

        keyword = self.search_entry.get().strip()

        if not os.path.exists(CSV_FILE):
            return

        df = pd.read_csv(CSV_FILE)

        if keyword:

            df = df[
                df["Title"].str.contains(
                    keyword,
                    case=False,
                    na=False
                )
            ]

        self.current_df = df

        self.populate_table(df)

    # ==========================
    # FILTER
    # ==========================

    def filter_source(self, event=None):

        source = self.source_var.get()

        if not os.path.exists(CSV_FILE):
            return

        df = pd.read_csv(CSV_FILE)

        if source != "All Sources":

            df = df[
                df["Source"] == source
            ]

        self.current_df = df

        self.populate_table(df)

    # ==========================
    # EXPORT
    # ==========================

    def export_results(self):

        try:

            export_file = (
                "reports/exported_results.csv"
            )

            self.current_df.to_csv(
                export_file,
                index=False
            )

            messagebox.showinfo(
                "Success",
                f"Exported to\n{export_file}"
            )

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

    # ==========================
    # OPEN ARTICLE
    # ==========================

    def open_article(self, event):

        selected = self.tree.selection()

        if not selected:
            return

        values = self.tree.item(
            selected[0]
        )["values"]

        if len(values) >= 5:

            link = values[4]

            if str(link).startswith("http"):
                webbrowser.open(link)

    # ==========================
    # RUN SCRAPER
    # ==========================

    def run_scraper_gui(self):

        run_scraper()

        self.load_data()

        messagebox.showinfo(
            "Success",
            "Threat Intelligence Updated"
        )

    # ==========================
    # GENERATE REPORT
    # ==========================

    def generate_report_gui(self):

        generate_report()

        messagebox.showinfo(
            "Success",
            "Threat Report Generated"
        )


if __name__ == "__main__":

    root = tk.Tk()

    app = ThreatIntelGUI(root)

    root.mainloop()