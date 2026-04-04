"""
Investment Advisor System - Graphical User Interface

Provides a Tkinter-based GUI to interact with the Investment Advisor System,
display results in an output panel, and show errors in a dedicated error panel.
"""
import os
import sys
import threading
import traceback
import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext
from pathlib import Path
from datetime import datetime

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from main import InvestmentAdvisor


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

class _OutputCapture:
    """Redirect writes to a callable (used to hijack stdout / stderr)."""

    def __init__(self, log_func):
        self._log = log_func

    def write(self, text):
        self._log(text)

    def flush(self):
        pass


# ---------------------------------------------------------------------------
# Main GUI class
# ---------------------------------------------------------------------------

class InvestmentAdvisorGUI:
    """Graphical User Interface for the Investment Advisor System."""

    # Catppuccin Mocha color palette
    BG = "#1e1e2e"
    SURFACE = "#181825"
    OVERLAY = "#313244"
    TEXT = "#cdd6f4"
    SUBTEXT = "#a6adc8"
    BLUE = "#89b4fa"
    GREEN = "#a6e3a1"
    RED = "#f38ba8"
    YELLOW = "#f9e2af"
    CRUST = "#11111b"

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Investment Advisor System")
        self.root.geometry("1150x780")
        self.root.minsize(900, 620)
        self.root.configure(bg=self.BG)

        self._advisor: InvestmentAdvisor | None = None
        self._advisor_error: str | None = None

        # PDF path lists for multi-file tabs
        self.compare_pdf_paths: list[str] = []
        self.full_analysis_pdf_paths: list[str] = []

        # Lock that prevents two operations from running at the same time.
        # Serialising operations also avoids the sys.stdout/stderr race
        # condition that would occur if multiple threads redirected those
        # globals simultaneously.
        self._op_lock = threading.Lock()

        self._configure_styles()
        self._build_ui()

        # Initialise the advisor in a background thread so the window opens
        # immediately and displays a ready message once done.
        threading.Thread(target=self._init_advisor, daemon=True).start()

    # ------------------------------------------------------------------
    # Styles
    # ------------------------------------------------------------------

    def _configure_styles(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TFrame", background=self.BG)
        style.configure("TLabel", background=self.BG, foreground=self.TEXT)
        style.configure("TNotebook", background=self.BG, tabmargins=[2, 5, 2, 0])
        style.configure(
            "TNotebook.Tab",
            background=self.OVERLAY,
            foreground=self.TEXT,
            padding=[12, 5],
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.BLUE)],
            foreground=[("selected", self.BG)],
        )
        style.configure("TPanedwindow", background=self.BG)
        style.configure("Sash", sashrelief="flat", sashpad=4)

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        """Build the top-level layout."""
        # ── Title bar ──────────────────────────────────────────────────
        title_frame = tk.Frame(self.root, bg=self.BG)
        title_frame.pack(fill="x", padx=12, pady=(10, 4))

        tk.Label(
            title_frame,
            text="💼  Investment Advisor System",
            font=("Helvetica", 17, "bold"),
            bg=self.BG,
            fg=self.BLUE,
        ).pack(side="left")

        # ── Main paned window ──────────────────────────────────────────
        paned = ttk.PanedWindow(self.root, orient="horizontal")
        paned.pack(fill="both", expand=True, padx=12, pady=(4, 0))

        left = tk.Frame(paned, bg=self.BG, width=400)
        left.pack_propagate(False)
        paned.add(left, weight=38)

        right = tk.Frame(paned, bg=self.BG)
        paned.add(right, weight=62)

        self._build_controls(left)
        self._build_output(right)

    # ── Control panel ──────────────────────────────────────────────────

    def _build_controls(self, parent: tk.Frame) -> None:
        """Build the left control panel with tabbed commands."""
        nb = ttk.Notebook(parent)
        nb.pack(fill="both", expand=True)

        self._tab_process_pdf(nb)
        self._tab_compare_funds(nb)
        self._tab_portfolio(nb)
        self._tab_market(nb)
        self._tab_full_analysis(nb)

    # Helper factories for consistent widget styling inside tabs

    def _tab_frame(self, nb: ttk.Notebook) -> tk.Frame:
        f = tk.Frame(nb, bg=self.SURFACE, padx=14, pady=14)
        return f

    def _lbl(self, parent: tk.Frame, text: str, font=None) -> tk.Label:
        return tk.Label(
            parent,
            text=text,
            bg=self.SURFACE,
            fg=self.TEXT,
            font=font or ("Helvetica", 10),
            justify="left",
            anchor="w",
        )

    def _btn(self, parent: tk.Frame, text: str, command, color: str | None = None) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color or self.BLUE,
            fg=self.BG,
            activebackground=self.SUBTEXT,
            activeforeground=self.BG,
            relief="flat",
            cursor="hand2",
            font=("Helvetica", 10, "bold"),
            pady=6,
            padx=12,
        )

    def _entry(self, parent: tk.Frame, textvariable=None) -> tk.Entry:
        return tk.Entry(
            parent,
            textvariable=textvariable,
            bg=self.OVERLAY,
            fg=self.TEXT,
            insertbackground=self.TEXT,
            relief="flat",
            font=("Helvetica", 9),
        )

    def _listbox_with_scrollbar(self, parent: tk.Frame, height: int = 6):
        container = tk.Frame(parent, bg=self.OVERLAY)
        sb = tk.Scrollbar(container)
        sb.pack(side="right", fill="y")
        lb = tk.Listbox(
            container,
            yscrollcommand=sb.set,
            bg=self.OVERLAY,
            fg=self.TEXT,
            selectbackground=self.BLUE,
            selectforeground=self.BG,
            relief="flat",
            font=("Helvetica", 9),
            height=height,
            activestyle="none",
        )
        lb.pack(fill="both", expand=True, padx=2, pady=2)
        sb.config(command=lb.yview)
        return container, lb

    # ── Tabs ───────────────────────────────────────────────────────────

    def _tab_process_pdf(self, nb: ttk.Notebook) -> None:
        f = self._tab_frame(nb)
        nb.add(f, text="📄 Process PDF")

        self._lbl(f, "Process APV Fund PDF", font=("Helvetica", 12, "bold")).pack(
            anchor="w", pady=(0, 6)
        )
        self._lbl(
            f,
            "Select a PDF to extract fund data\nand generate an analysis report.",
        ).pack(anchor="w", pady=(0, 14))

        self._lbl(f, "PDF File:").pack(anchor="w")

        row = tk.Frame(f, bg=self.SURFACE)
        row.pack(fill="x", pady=(4, 0))

        self.pdf_path_var = tk.StringVar()
        self._entry(row, self.pdf_path_var).pack(
            side="left", fill="x", expand=True, ipady=5, padx=(0, 6)
        )
        self._btn(row, "Browse…", self._browse_single_pdf, self.GREEN).pack(side="right")

        self._btn(f, "▶  Process PDF", self._run_process_pdf).pack(
            fill="x", pady=(16, 0)
        )

    def _tab_compare_funds(self, nb: ttk.Notebook) -> None:
        f = self._tab_frame(nb)
        nb.add(f, text="📊 Compare Funds")

        self._lbl(f, "Compare APV Funds", font=("Helvetica", 12, "bold")).pack(
            anchor="w", pady=(0, 6)
        )
        self._lbl(f, "Add multiple PDFs to compare funds\nside-by-side.").pack(
            anchor="w", pady=(0, 10)
        )

        self._lbl(f, "PDF Files:").pack(anchor="w")
        container, self.compare_lb = self._listbox_with_scrollbar(f, height=6)
        container.pack(fill="both", expand=True, pady=(4, 8))

        row = tk.Frame(f, bg=self.SURFACE)
        row.pack(fill="x", pady=(0, 10))
        self._btn(row, "+ Add PDF", self._add_compare_pdf, self.GREEN).pack(
            side="left", padx=(0, 6)
        )
        self._btn(row, "✕ Remove", self._remove_compare_pdf, self.RED).pack(side="left")

        self._btn(f, "▶  Compare Funds", self._run_compare_funds).pack(fill="x")

    def _tab_portfolio(self, nb: ttk.Notebook) -> None:
        f = self._tab_frame(nb)
        nb.add(f, text="💰 Portfolio")

        self._lbl(f, "Portfolio Recommendations", font=("Helvetica", 12, "bold")).pack(
            anchor="w", pady=(0, 6)
        )
        self._lbl(
            f,
            "Generate personalised portfolio recommendations\nbased on your profile in config/config.yaml.",
        ).pack(anchor="w", pady=(0, 14))

        self._lbl(f, "Custom Assets (optional, space-separated):").pack(anchor="w")
        self._lbl(f, "e.g.  AAPL MSFT BTC ETH", font=("Helvetica", 8)).pack(
            anchor="w", pady=(0, 4)
        )

        self.assets_var = tk.StringVar()
        self._entry(f, self.assets_var).pack(fill="x", ipady=5, pady=(0, 16))

        self._btn(f, "▶  Generate Recommendations", self._run_portfolio).pack(fill="x")

    def _tab_market(self, nb: ttk.Notebook) -> None:
        f = self._tab_frame(nb)
        nb.add(f, text="📈 Market")

        self._lbl(f, "Market Overview", font=("Helvetica", 12, "bold")).pack(
            anchor="w", pady=(0, 6)
        )
        self._lbl(
            f,
            "Fetch current prices and daily changes\nfor major indices: S&P 500, NASDAQ,\nDow Jones, and VIX.",
        ).pack(anchor="w", pady=(0, 20))

        self._btn(f, "▶  Get Market Overview", self._run_market).pack(fill="x")

    def _tab_full_analysis(self, nb: ttk.Notebook) -> None:
        f = self._tab_frame(nb)
        nb.add(f, text="🔍 Full Analysis")

        self._lbl(f, "Full Analysis", font=("Helvetica", 12, "bold")).pack(
            anchor="w", pady=(0, 6)
        )
        self._lbl(
            f,
            "Run a complete analysis:\n"
            "  • Market overview\n"
            "  • PDF processing (optional)\n"
            "  • Portfolio recommendations",
        ).pack(anchor="w", pady=(0, 12))

        self._lbl(f, "PDF Files (optional):").pack(anchor="w")
        container, self.full_lb = self._listbox_with_scrollbar(f, height=5)
        container.pack(fill="both", expand=True, pady=(4, 8))

        row = tk.Frame(f, bg=self.SURFACE)
        row.pack(fill="x", pady=(0, 10))
        self._btn(row, "+ Add PDF", self._add_full_pdf, self.GREEN).pack(
            side="left", padx=(0, 6)
        )
        self._btn(row, "✕ Remove", self._remove_full_pdf, self.RED).pack(side="left")

        self._btn(f, "▶  Run Full Analysis", self._run_full_analysis).pack(fill="x")

    # ── Output panel ───────────────────────────────────────────────────

    def _build_output(self, parent: tk.Frame) -> None:
        """Build the right output/error panel."""
        header = tk.Frame(parent, bg=self.BG)
        header.pack(fill="x", pady=(0, 5))

        tk.Label(
            header,
            text="Output",
            font=("Helvetica", 12, "bold"),
            bg=self.BG,
            fg=self.TEXT,
        ).pack(side="left")

        self._btn(header, "Clear", self._clear_output, self.OVERLAY).pack(side="right")

        # Notebook with Output and Error tabs
        out_nb = ttk.Notebook(parent)
        out_nb.pack(fill="both", expand=True)
        self._out_nb = out_nb

        # Output tab
        out_tab = tk.Frame(out_nb, bg=self.CRUST)
        out_nb.add(out_tab, text="📋 Output")

        self._output_text = scrolledtext.ScrolledText(
            out_tab,
            bg=self.CRUST,
            fg=self.TEXT,
            insertbackground=self.TEXT,
            relief="flat",
            font=("Courier", 10),
            state="disabled",
            wrap="word",
        )
        self._output_text.pack(fill="both", expand=True, padx=2, pady=2)

        # Color tags used when writing to the output widget
        self._output_text.tag_configure("success", foreground=self.GREEN)
        self._output_text.tag_configure("error", foreground=self.RED)
        self._output_text.tag_configure(
            "header", foreground=self.BLUE, font=("Courier", 10, "bold")
        )
        self._output_text.tag_configure("highlight", foreground=self.YELLOW)

        # Error tab – keep a reference so we can select it by widget, not index
        self._err_tab = tk.Frame(out_nb, bg=self.CRUST)
        out_nb.add(self._err_tab, text="⚠  Errors")

        self._error_text = scrolledtext.ScrolledText(
            self._err_tab,
            bg=self.CRUST,
            fg=self.RED,
            insertbackground=self.TEXT,
            relief="flat",
            font=("Courier", 10),
            state="disabled",
            wrap="word",
        )
        self._error_text.pack(fill="both", expand=True, padx=2, pady=2)

        # Status bar
        self._status_var = tk.StringVar(value="Initialising…")
        tk.Label(
            parent,
            textvariable=self._status_var,
            bg=self.OVERLAY,
            fg=self.SUBTEXT,
            anchor="w",
            font=("Helvetica", 9),
            padx=10,
            pady=4,
        ).pack(fill="x", pady=(6, 0))

    # ------------------------------------------------------------------
    # Thread-safe logging helpers
    # ------------------------------------------------------------------

    def _log_output(self, text: str, tag: str | None = None) -> None:
        """Append *text* to the output panel (thread-safe)."""

        def _write():
            self._output_text.configure(state="normal")
            if tag:
                self._output_text.insert("end", text, tag)
            else:
                self._output_text.insert("end", text)
            self._output_text.see("end")
            self._output_text.configure(state="disabled")

        self.root.after(0, _write)

    def _log_error(self, text: str) -> None:
        """Append *text* to the error panel and switch to that tab (thread-safe)."""

        def _write():
            self._out_nb.select(self._err_tab)  # select by widget ref, not index
            self._error_text.configure(state="normal")
            ts = datetime.now().strftime("%H:%M:%S")
            self._error_text.insert("end", f"[{ts}]  {text}")
            self._error_text.see("end")
            self._error_text.configure(state="disabled")

        self.root.after(0, _write)

    def _set_status(self, text: str) -> None:
        self.root.after(0, lambda: self._status_var.set(text))

    # ------------------------------------------------------------------
    # Advisor initialisation
    # ------------------------------------------------------------------

    def _init_advisor(self) -> None:
        """Initialise InvestmentAdvisor in a background thread."""
        try:
            config_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "config", "config.yaml"
            )
            self._advisor = InvestmentAdvisor(config_path)
            self._log_output(
                "✓  Investment Advisor System initialised successfully.\n", "success"
            )
            self._set_status("Ready")
        except Exception as exc:
            self._advisor_error = str(exc)
            self._log_error(f"Failed to initialise advisor: {exc}\n")
            self._log_error(traceback.format_exc() + "\n")
            self._set_status("Initialisation failed — see Errors tab")

    # ------------------------------------------------------------------
    # Background execution helper
    # ------------------------------------------------------------------

    def _run_in_thread(self, func, *args) -> None:
        """Execute *func* in a daemon thread, capturing stdout / stderr.

        The operation lock ensures that at most one operation runs at a time,
        which also avoids any race condition on the global sys.stdout/stderr
        redirects that multiple concurrent threads would otherwise cause.
        """

        def wrapper():
            if not self._op_lock.acquire(blocking=False):
                self._log_output(
                    "⏳  Another operation is already running. Please wait.\n",
                    "highlight",
                )
                return

            old_stdout, old_stderr = sys.stdout, sys.stderr
            sys.stdout = _OutputCapture(self._log_output)
            sys.stderr = _OutputCapture(self._log_error)
            try:
                func(*args)
            except Exception as exc:
                self._log_error(f"Error: {exc}\n")
                self._log_error(traceback.format_exc() + "\n")
            finally:
                sys.stdout = old_stdout
                sys.stderr = old_stderr
                self._op_lock.release()
                self._set_status("Ready")

        threading.Thread(target=wrapper, daemon=True).start()

    def _guard(self) -> bool:
        """Return True if the advisor is ready, otherwise log a message."""
        if self._advisor is None:
            if self._advisor_error:
                self._log_error(
                    f"Advisor is not available: {self._advisor_error}\n"
                )
            else:
                self._log_output(
                    "⏳  System is still initialising, please wait…\n", "highlight"
                )
            return False
        return True

    # ------------------------------------------------------------------
    # Clear
    # ------------------------------------------------------------------

    def _clear_output(self) -> None:
        for widget in (self._output_text, self._error_text):
            widget.configure(state="normal")
            widget.delete("1.0", "end")
            widget.configure(state="disabled")

    # ------------------------------------------------------------------
    # File-browser callbacks
    # ------------------------------------------------------------------

    def _browse_single_pdf(self) -> None:
        path = filedialog.askopenfilename(
            title="Select PDF file",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        )
        if path:
            self.pdf_path_var.set(path)

    def _add_compare_pdf(self) -> None:
        paths = filedialog.askopenfilenames(
            title="Select PDF files",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        )
        for path in paths:
            if path not in self.compare_pdf_paths:
                self.compare_pdf_paths.append(path)
                self.compare_lb.insert("end", os.path.basename(path))

    def _remove_compare_pdf(self) -> None:
        sel = self.compare_lb.curselection()
        if sel:
            idx = sel[0]
            self.compare_lb.delete(idx)
            self.compare_pdf_paths.pop(idx)

    def _add_full_pdf(self) -> None:
        paths = filedialog.askopenfilenames(
            title="Select PDF files",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        )
        for path in paths:
            if path not in self.full_analysis_pdf_paths:
                self.full_analysis_pdf_paths.append(path)
                self.full_lb.insert("end", os.path.basename(path))

    def _remove_full_pdf(self) -> None:
        sel = self.full_lb.curselection()
        if sel:
            idx = sel[0]
            self.full_lb.delete(idx)
            self.full_analysis_pdf_paths.pop(idx)

    # ------------------------------------------------------------------
    # Action callbacks
    # ------------------------------------------------------------------

    def _run_process_pdf(self) -> None:
        if not self._guard():
            return
        pdf_path = self.pdf_path_var.get().strip()
        if not pdf_path:
            self._log_error("Please select a PDF file first.\n")
            return
        if not os.path.exists(pdf_path):
            self._log_error(f"File not found: {pdf_path}\n")
            return
        self._set_status("Processing PDF…")
        self._log_output(
            f"\n{'─'*50}\n📄  Processing: {os.path.basename(pdf_path)}\n{'─'*50}\n",
            "header",
        )
        self._run_in_thread(self._advisor.process_pdf, pdf_path)

    def _run_compare_funds(self) -> None:
        if not self._guard():
            return
        if not self.compare_pdf_paths:
            self._log_error("Please add at least one PDF file.\n")
            return
        self._set_status("Comparing funds…")
        self._log_output(
            f"\n{'─'*50}\n📊  Comparing {len(self.compare_pdf_paths)} fund(s)\n{'─'*50}\n",
            "header",
        )
        self._run_in_thread(self._advisor.compare_funds, self.compare_pdf_paths)

    def _run_portfolio(self) -> None:
        if not self._guard():
            return
        self._set_status("Generating portfolio recommendations…")
        self._log_output(
            f"\n{'─'*50}\n💰  Portfolio Recommendations\n{'─'*50}\n", "header"
        )
        raw = self.assets_var.get().strip()
        custom_assets = raw.split() if raw else None
        self._run_in_thread(
            self._advisor.generate_portfolio_recommendations, custom_assets
        )

    def _run_market(self) -> None:
        if not self._guard():
            return
        self._set_status("Fetching market data…")
        self._log_output(
            f"\n{'─'*50}\n📈  Market Overview\n{'─'*50}\n", "header"
        )
        self._run_in_thread(self._advisor.get_market_overview)

    def _run_full_analysis(self) -> None:
        if not self._guard():
            return
        self._set_status("Running full analysis…")
        self._log_output(
            f"\n{'─'*50}\n🔍  Full Analysis\n{'─'*50}\n", "header"
        )
        pdfs = self.full_analysis_pdf_paths if self.full_analysis_pdf_paths else None
        self._run_in_thread(self._advisor.run_full_analysis, pdfs)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """Launch the Investment Advisor GUI."""
    root = tk.Tk()
    InvestmentAdvisorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
