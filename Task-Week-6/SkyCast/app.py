import tkinter as tk
from concurrent.futures import Future, ThreadPoolExecutor
from tkinter import ttk

from weather_service import WeatherError, WeatherReport, fetch_weather

BACKGROUND = "#0f172a"
CARD = "#1e293b"
ACCENT = "#38bdf8"
ACCENT_HOVER = "#7dd3fc"
TEXT = "#f8fafc"
MUTED = "#94a3b8"
ERROR = "#f87171"
FONT = "Segoe UI"


class SkyCastApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SkyCast")
        self.geometry("760x560")
        self.minsize(620, 540)
        self.configure(bg=BACKGROUND, padx=28, pady=24)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)
        self.executor = ThreadPoolExecutor(max_workers=1)

        self._configure_styles()
        self._build_header()
        self._build_search_bar()
        self._build_status()
        self._build_results()

    def _configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Search.TEntry", fieldbackground=CARD, foreground=TEXT,
            insertcolor=TEXT, bordercolor=CARD, lightcolor=CARD,
            darkcolor=CARD, padding=10,
        )
        style.map("Search.TEntry", bordercolor=[("focus", ACCENT)])
        style.configure(
            "Accent.TButton", background=ACCENT, foreground=BACKGROUND,
            font=(FONT, 11, "bold"), borderwidth=0, padding=(24, 10),
        )
        style.map(
            "Accent.TButton",
            background=[("disabled", MUTED), ("active", ACCENT_HOVER)],
        )

    def _build_header(self):
        header = tk.Frame(self, bg=BACKGROUND)
        header.grid(row=0, column=0, sticky="w")
        self._label(header, "SkyCast", 24, bold=True).pack(anchor="w")
        self._label(header, "Live weather for any city", 11, MUTED).pack(anchor="w")

    def _build_search_bar(self):
        bar = tk.Frame(self, bg=BACKGROUND)
        bar.grid(row=1, column=0, sticky="ew", pady=(18, 0))
        bar.columnconfigure(0, weight=1)

        self.city_entry = ttk.Entry(bar, style="Search.TEntry", font=(FONT, 12))
        self.city_entry.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        self.city_entry.bind("<Return>", lambda _: self.search())
        self.city_entry.focus()

        self.search_button = ttk.Button(
            bar, text="Search", style="Accent.TButton", command=self.search
        )
        self.search_button.grid(row=0, column=1, sticky="ns")

    def _build_status(self):
        self.status = self._label(self, "Enter a city name and press Search.", 10, MUTED)
        self.status.grid(row=2, column=0, sticky="w", pady=10)

    def _build_results(self):
        self.results = tk.Frame(self, bg=BACKGROUND)
        self.results.grid(row=3, column=0, sticky="nsew")
        self.results.columnconfigure(0, weight=1)
        self.results.rowconfigure(0, weight=1)

    def search(self):
        if self.search_button.instate(["disabled"]):
            return

        self.search_button.state(["disabled"])
        self._set_status("Fetching weather...")
        future = self.executor.submit(fetch_weather, self.city_entry.get())
        self._check_result(future)

    def _check_result(self, future: Future):
        if not future.done():
            self.after(100, self._check_result, future)
            return

        self.search_button.state(["!disabled"])
        try:
            report = future.result()
        except WeatherError as error:
            self._clear_results()
            self._set_status(str(error), ERROR)
        else:
            self._show_report(report)
            self._set_status("Updated successfully.")

    def _show_report(self, report: WeatherReport):
        self._clear_results()
        self._build_current_card(report)
        self._build_forecast_cards(report)

    def _build_current_card(self, report: WeatherReport):
        card = tk.Frame(self.results, bg=CARD, padx=24, pady=20)
        card.grid(row=0, column=0, sticky="nsew")
        card.columnconfigure(0, weight=1)

        self._label(card, report.location, 16, bold=True).grid(row=0, column=0, sticky="w")
        self._label(card, report.condition, 12, MUTED).grid(row=1, column=0, sticky="w")
        self._label(card, f"{report.temperature:.0f}°C", 44, ACCENT, bold=True).grid(
            row=0, column=1, rowspan=2, sticky="e"
        )

        details = (
            f"Feels like {report.feels_like:.0f}°C     "
            f"Humidity {report.humidity}%     "
            f"Wind {report.wind_speed:.0f} km/h"
        )
        self._label(card, details, 11).grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(16, 0)
        )

    def _build_forecast_cards(self, report: WeatherReport):
        row = tk.Frame(self.results, bg=BACKGROUND)
        row.grid(row=1, column=0, sticky="ew", pady=(14, 0))

        for column, day in enumerate(report.forecast):
            row.columnconfigure(column, weight=1, uniform="day")
            card = tk.Frame(row, bg=CARD, padx=8, pady=14)
            card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 8, 0))

            self._label(card, f"{day.day:%a %d}", 11, bold=True).pack()
            condition = self._label(card, day.condition, 9, MUTED)
            condition.configure(wraplength=100, height=2)
            condition.pack(pady=4)
            self._label(card, f"{day.high:.0f}° / {day.low:.0f}°", 12, ACCENT).pack()

    def _clear_results(self):
        for widget in self.results.winfo_children():
            widget.destroy()

    def _set_status(self, message: str, color: str = MUTED):
        self.status.configure(text=message, fg=color)

    def _label(self, parent, text, size, color=TEXT, bold=False) -> tk.Label:
        weight = "bold" if bold else "normal"
        return tk.Label(
            parent, text=text, bg=parent["bg"], fg=color, font=(FONT, size, weight)
        )

    def destroy(self):
        self.executor.shutdown(wait=False, cancel_futures=True)
        super().destroy()


if __name__ == "__main__":
    SkyCastApp().mainloop()
