from pathlib import Path
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from validate_data import validate_file
from pdf_tickets import generate_pdf



# ============================================================
# PLANT TICKETS - INTERFAZ GRÁFICA
# ============================================================

APP_TITLE = "Plant Tickets"

DEFAULT_SHEET = "formato"

# Carpeta de salida del usuario.
# La aplicación instalada no debe escribir dentro de Program Files.
DEFAULT_OUTPUT_DIR = (
    Path.home()
    / "Documents"
    / "Plant Tickets"
    / "output"
)


class PlantTicketsApp(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title(APP_TITLE)
        self.geometry("760x620")
        self.minsize(700, 560)

        self.selected_file = tk.StringVar()
        self.sheet_name = tk.StringVar(value=DEFAULT_SHEET)

        # Crear la carpeta de salida del usuario si no existe.
        DEFAULT_OUTPUT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        self.output_dir = tk.StringVar(
            value=str(DEFAULT_OUTPUT_DIR)
        )

        self.records_var = tk.StringVar(value="—")
        self.labels_var = tk.StringVar(value="—")
        self.pages_var = tk.StringVar(value="—")
        self.errors_var = tk.StringVar(value="—")
        self.warnings_var = tk.StringVar(value="—")
        self.status_var = tk.StringVar(
            value="Seleccione un archivo Excel para comenzar."
        )

        self.last_pdf = None
        self.last_report = None
        self.validation_result = None

        self._configure_style()
        self._build_ui()

    # ========================================================
    # ESTILO
    # ========================================================

    def _configure_style(self):

        style = ttk.Style(self)

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Title.TLabel",
            font=("Times New Roman", 20, "bold"),
        )

        style.configure(
            "Subtitle.TLabel",
            font=("Times New Roman", 11),
        )

        style.configure(
            "Section.TLabel",
            font=("Times New Roman", 12, "bold"),
        )

        style.configure(
            "Normal.TLabel",
            font=("Times New Roman", 10),
        )

        style.configure(
            "Action.TButton",
            font=("Times New Roman", 11, "bold"),
            padding=(14, 8),
        )

        style.configure(
            "Normal.TButton",
            font=("Times New Roman", 10),
            padding=(10, 6),
        )

    # ========================================================
    # INTERFAZ
    # ========================================================

    def _build_ui(self):

        outer = ttk.Frame(self, padding=20)
        outer.pack(
            fill="both",
            expand=True,
        )

        # ----------------------------------------------------
        # ENCABEZADO
        # ----------------------------------------------------

        title = ttk.Label(
            outer,
            text="PLANT TICKETS",
            style="Title.TLabel",
        )

        title.pack(
            pady=(0, 2)
        )

        subtitle = ttk.Label(
            outer,
            text="Generador de etiquetas para herbarios",
            style="Subtitle.TLabel",
        )

        subtitle.pack(
            pady=(0, 18)
        )

        # ----------------------------------------------------
        # ARCHIVO
        # ----------------------------------------------------

        file_frame = ttk.LabelFrame(
            outer,
            text="  Archivo de datos  ",
            padding=12,
        )

        file_frame.pack(
            fill="x",
            pady=(0, 12),
        )

        file_entry = ttk.Entry(
            file_frame,
            textvariable=self.selected_file,
            state="readonly",
        )

        file_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 8),
        )

        ttk.Button(
            file_frame,
            text="Seleccionar...",
            command=self.select_file,
            style="Normal.TButton",
        ).grid(
            row=0,
            column=1,
        )

        file_frame.columnconfigure(
            0,
            weight=1,
        )

        # ----------------------------------------------------
        # CONFIGURACIÓN
        # ----------------------------------------------------

        config = ttk.LabelFrame(
            outer,
            text="  Configuración  ",
            padding=12,
        )

        config.pack(
            fill="x",
            pady=(0, 12),
        )

        ttk.Label(
            config,
            text="Hoja:",
            style="Normal.TLabel",
        ).grid(
            row=0,
            column=0,
            sticky="w",
        )

        self.sheet_combo = ttk.Combobox(
            config,
            textvariable=self.sheet_name,
            state="normal",
            width=28,
        )

        self.sheet_combo.grid(
            row=0,
            column=1,
            sticky="w",
            padx=(8, 0),
        )

        ttk.Label(
            config,
            text="Salida:",
            style="Normal.TLabel",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            pady=(10, 0),
        )

        output_entry = ttk.Entry(
            config,
            textvariable=self.output_dir,
            state="readonly",
        )

        output_entry.grid(
            row=1,
            column=1,
            sticky="ew",
            padx=(8, 8),
            pady=(10, 0),
        )

        ttk.Button(
            config,
            text="Cambiar...",
            command=self.select_output_dir,
            style="Normal.TButton",
        ).grid(
            row=1,
            column=2,
            pady=(10, 0),
        )

        config.columnconfigure(
            1,
            weight=1,
        )

        # ----------------------------------------------------
        # VALIDACIÓN
        # ----------------------------------------------------

        ttk.Label(
            outer,
            text="Estado de los datos",
            style="Section.TLabel",
        ).pack(
            anchor="w",
            pady=(2, 6),
        )

        stats = ttk.Frame(outer)
        stats.pack(
            fill="x",
            pady=(0, 12),
        )

        self._stat_box(
            stats,
            "Registros",
            self.records_var,
            0,
        )

        self._stat_box(
            stats,
            "Etiquetas",
            self.labels_var,
            1,
        )

        self._stat_box(
            stats,
            "Hojas A4",
            self.pages_var,
            2,
        )

        self._stat_box(
            stats,
            "Errores",
            self.errors_var,
            3,
        )

        self._stat_box(
            stats,
            "Advertencias",
            self.warnings_var,
            4,
        )

        # ----------------------------------------------------
        # BOTONES
        # ----------------------------------------------------

        buttons = ttk.Frame(outer)
        buttons.pack(
            fill="x",
            pady=(2, 10),
        )

        self.validate_button = ttk.Button(
            buttons,
            text="VALIDAR DATOS",
            command=self.validate,
            style="Action.TButton",
        )

        self.validate_button.pack(
            side="left",
            padx=(0, 8),
        )

        self.generate_button = ttk.Button(
            buttons,
            text="GENERAR ETIQUETAS",
            command=self.generate,
            style="Action.TButton",
            state="disabled",
        )

        self.generate_button.pack(
            side="left",
        )

        # ----------------------------------------------------
        # RESULTADO
        # ----------------------------------------------------

        result_frame = ttk.LabelFrame(
            outer,
            text="  Resultado  ",
            padding=10,
        )

        result_frame.pack(
            fill="both",
            expand=True,
            pady=(0, 10),
        )

        self.log = tk.Text(
            result_frame,
            height=10,
            wrap="word",
            font=("Consolas", 9),
            state="disabled",
        )

        scrollbar = ttk.Scrollbar(
            result_frame,
            orient="vertical",
            command=self.log.yview,
        )

        self.log.configure(
            yscrollcommand=scrollbar.set
        )

        self.log.pack(
            side="left",
            fill="both",
            expand=True,
        )

        scrollbar.pack(
            side="right",
            fill="y",
        )

        # ----------------------------------------------------
        # PIE / ACCIONES
        # ----------------------------------------------------

        bottom = ttk.Frame(outer)
        bottom.pack(
            fill="x",
        )

        ttk.Label(
            bottom,
            textvariable=self.status_var,
            style="Normal.TLabel",
        ).pack(
            side="left",
            fill="x",
            expand=True,
        )

        self.open_pdf_button = ttk.Button(
            bottom,
            text="Abrir PDF",
            command=self.open_pdf,
            state="disabled",
            style="Normal.TButton",
        )

        self.open_pdf_button.pack(
            side="right",
            padx=(8, 0),
        )

        self.open_output_button = ttk.Button(
            bottom,
            text="Abrir carpeta",
            command=self.open_output_folder,
            style="Normal.TButton",
        )

        self.open_output_button.pack(
            side="right",
        )

    # ========================================================
    # CAJA DE ESTADÍSTICAS
    # ========================================================

    def _stat_box(
        self,
        parent,
        title,
        variable,
        column,
    ):

        frame = ttk.Frame(
            parent,
            relief="solid",
            borderwidth=1,
            padding=(8, 6),
        )

        frame.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=3,
        )

        ttk.Label(
            frame,
            text=title,
            style="Normal.TLabel",
        ).pack()

        ttk.Label(
            frame,
            textvariable=variable,
            font=("Times New Roman", 15, "bold"),
        ).pack(
            pady=(2, 0)
        )

        parent.columnconfigure(
            column,
            weight=1,
        )

    # ========================================================
    # LOG
    # ========================================================

    def log_message(self, message=""):

        self.log.configure(
            state="normal"
        )

        self.log.insert(
            "end",
            message + "\n",
        )

        self.log.see(
            "end"
        )

        self.log.configure(
            state="disabled"
        )

    def clear_log(self):

        self.log.configure(
            state="normal"
        )

        self.log.delete(
            "1.0",
            "end",
        )

        self.log.configure(
            state="disabled"
        )

    # ========================================================
    # SELECCIONAR EXCEL
    # ========================================================

    def select_file(self):

        file_path = filedialog.askopenfilename(
            title="Seleccionar base de datos",
            filetypes=[
                (
                    "Archivos Excel",
                    "*.xlsx *.xlsm *.xls",
                ),
                (
                    "Todos los archivos",
                    "*.*",
                ),
            ],
        )

        if not file_path:
            return

        self.selected_file.set(
            file_path
        )

        self.validation_result = None
        self.last_pdf = None
        self.generate_button.configure(
            state="disabled"
        )
        self.open_pdf_button.configure(
            state="disabled"
        )

        self.clear_log()

        self.status_var.set(
            "Archivo seleccionado. "
            "Ejecute la validación."
        )

        self.log_message(
            f"Archivo seleccionado:"
        )

        self.log_message(
            file_path
        )

    # ========================================================
    # CARPETA DE SALIDA
    # ========================================================

    def select_output_dir(self):

        directory = filedialog.askdirectory(
            title="Seleccionar carpeta de salida"
        )

        if directory:
            self.output_dir.set(
                directory
            )

            self.status_var.set(
                "Carpeta de salida actualizada."
            )

    # ========================================================
    # VALIDAR
    # ========================================================

    def validate(self):

        file_path = self.selected_file.get()

        if not file_path:

            messagebox.showwarning(
                "Archivo requerido",
                "Seleccione primero un archivo Excel.",
            )

            return

        sheet = self.sheet_name.get().strip()

        if not sheet:

            messagebox.showwarning(
                "Hoja requerida",
                "Indique el nombre de la hoja.",
            )

            return

        self.clear_log()

        self.status_var.set(
            "Validando datos..."
        )

        self.update_idletasks()

        try:

            result = validate_file(
                file_path=file_path,
                sheet_name=sheet,
                verbose=False,
            )

        except Exception as exc:

            messagebox.showerror(
                "Error de validación",
                str(exc),
            )

            self.status_var.set(
                "Error durante la validación."
            )

            return

        self.validation_result = result

        errors = result["errors"]
        warnings = result["warnings"]
        df = result["data"]

        total = (
            len(df)
            if df is not None
            else 0
        )

        pages = (
            (total + 3) // 4
            if total
            else 0
        )

        self.records_var.set(
            str(total)
        )

        self.labels_var.set(
            str(total)
        )

        self.pages_var.set(
            str(pages)
        )

        self.errors_var.set(
            str(len(errors))
        )

        self.warnings_var.set(
            str(len(warnings))
        )

        self.log_message(
            "=" * 65
        )

        self.log_message(
            "RESULTADO DE VALIDACIÓN"
        )

        self.log_message(
            "=" * 65
        )

        self.log_message(
            f"Registros: {total}"
        )

        self.log_message(
            f"Etiquetas a generar: {total}"
        )

        self.log_message(
            f"Hojas A4: {pages}"
        )

        self.log_message("")

        if errors:

            self.log_message(
                "ERRORES CRÍTICOS:"
            )

            for error in errors:

                self.log_message(
                    f"  ❌ {error}"
                )

        else:

            self.log_message(
                "✅ No hay errores críticos."
            )

        self.log_message("")

        if warnings:

            self.log_message(
                "ADVERTENCIAS:"
            )

            for warning in warnings:

                self.log_message(
                    f"  ⚠ {warning}"
                )

        else:

            self.log_message(
                "✅ No hay advertencias."
            )

        if result["ok"]:

            self.generate_button.configure(
                state="normal"
            )

            self.status_var.set(
                "Validación aprobada. "
                "Puede generar las etiquetas."
            )

            self.log_message("")
            self.log_message(
                "✅ VALIDACIÓN APROBADA"
            )

        else:

            self.generate_button.configure(
                state="disabled"
            )

            self.status_var.set(
                "La validación encontró errores críticos."
            )

            self.log_message("")
            self.log_message(
                "❌ VALIDACIÓN RECHAZADA"
            )

    # ========================================================
    # GENERAR
    # ========================================================

    def generate(self):

        if not self.validation_result:
            return

        if not self.validation_result["ok"]:

            messagebox.showwarning(
                "Validación requerida",
                "La base contiene errores críticos.",
            )

            return

        df = self.validation_result["data"]

        output_dir = Path(
            self.output_dir.get()
        )

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        pdf_file = (
            output_dir
            / "ETIQUETAS_QCA_A4.pdf"
        )

        report_file = (
            output_dir
            / "VALIDACION_QCA.txt"
        )

        self.status_var.set(
            "Generando PDF..."
        )

        self.update_idletasks()

        try:

            generate_pdf(
                df,
                output_file=pdf_file,
            )

            self._write_report(
                report_file,
                pdf_file,
            )

        except Exception as exc:

            messagebox.showerror(
                "Error de generación",
                str(exc),
            )

            self.status_var.set(
                "Error durante la generación."
            )

            return

        self.last_pdf = pdf_file

        self.open_pdf_button.configure(
            state="normal"
        )

        self.status_var.set(
            "PDF generado correctamente."
        )

        self.log_message("")
        self.log_message(
            "=" * 65
        )

        self.log_message(
            "✅ PDF GENERADO CORRECTAMENTE"
        )

        self.log_message(
            f"PDF: {pdf_file}"
        )

        self.log_message(
            f"Informe: {report_file}"
        )

        self.log_message(
            "=" * 65
        )

        messagebox.showinfo(
            "Proceso completado",
            "Las etiquetas fueron generadas correctamente.",
        )

    # ========================================================
    # INFORME
    # ========================================================

    def _write_report(
        self,
        report_file,
        pdf_file,
    ):

        from datetime import datetime

        result = self.validation_result
        df = result["data"]

        total = len(df)

        pages = (
            (total + 3) // 4
        )

        lines = []

        lines.append(
            "=" * 70
        )

        lines.append(
            "PLANT TICKETS - INFORME DE VALIDACIÓN"
        )

        lines.append(
            "=" * 70
        )

        lines.append("")

        lines.append(
            "Fecha de generación: "
            + datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        )

        lines.append(
            f"Archivo fuente: {self.selected_file.get()}"
        )

        lines.append(
            f"Hoja: {self.sheet_name.get()}"
        )

        lines.append("")

        lines.append(
            "RESUMEN"
        )

        lines.append(
            "-" * 70
        )

        lines.append(
            f"Registros: {total}"
        )

        lines.append(
            f"Etiquetas generadas: {total}"
        )

        lines.append(
            "Etiquetas por hoja: 4"
        )

        lines.append(
            f"Hojas A4: {pages}"
        )

        lines.append(
            f"PDF: {pdf_file}"
        )

        lines.append("")

        lines.append(
            "ESTADO: APROBADO"
        )

        lines.append("")

        lines.append(
            "ERRORES CRÍTICOS"
        )

        lines.append(
            "-" * 70
        )

        if result["errors"]:

            for error in result["errors"]:
                lines.append(
                    f"- {error}"
                )

        else:

            lines.append(
                "Ninguno."
            )

        lines.append("")

        lines.append(
            "ADVERTENCIAS"
        )

        lines.append(
            "-" * 70
        )

        if result["warnings"]:

            for warning in result["warnings"]:
                lines.append(
                    f"- {warning}"
                )

        else:

            lines.append(
                "Ninguna."
            )

        lines.append("")

        lines.append(
            "REGLA DE ETIQUETAS"
        )

        lines.append(
            "-" * 70
        )

        lines.append(
            "Cada fila del Excel representa una etiqueta."
        )

        lines.append(
            "Los identificadores repetidos se conservan."
        )

        lines.append(
            "No se generan duplicados artificialmente."
        )

        lines.append("")

        lines.append(
            "=" * 70
        )

        report_file.write_text(
            "\n".join(lines),
            encoding="utf-8",
        )

        self.last_report = report_file

    # ========================================================
    # ABRIR PDF
    # ========================================================

    def open_pdf(self):

        if not self.last_pdf:
            return

        path = Path(
            self.last_pdf
        )

        if not path.exists():

            messagebox.showwarning(
                "PDF no encontrado",
                "El archivo PDF ya no existe.",
            )

            return

        self._open_path(
            path
        )

    # ========================================================
    # ABRIR CARPETA
    # ========================================================

    def open_output_folder(self):

        path = Path(
            self.output_dir.get()
        )

        path.mkdir(
            exist_ok=True
        )

        self._open_path(
            path
        )

    # ========================================================
    # ABRIR CON EL SISTEMA
    # ========================================================

    @staticmethod
    def _open_path(path):

        path = Path(path)

        try:

            if sys.platform.startswith("win"):

                import os

                os.startfile(
                    str(path)
                )

            elif sys.platform == "darwin":

                subprocess.Popen(
                    ["open", str(path)]
                )

            else:

                subprocess.Popen(
                    ["xdg-open", str(path)]
                )

        except Exception as exc:

            messagebox.showerror(
                "No se pudo abrir",
                str(exc),
            )


# ============================================================
# EJECUCIÓN
# ============================================================

if __name__ == "__main__":

    app = PlantTicketsApp()

    app.mainloop()