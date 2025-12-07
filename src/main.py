import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import os

try:
    from validaciones import validar_nif_nie, validar_naf, calcular_salarios, validar_ccc 
    from db_manager import setup_db, insert_empleado, get_empleado, update_baja, get_all_empleados, get_estadisticas
except ImportError as e:
    messagebox.showerror("Error de Importación", f"No se pudo cargar un módulo local: {e}. Asegúrate de que 'validaciones.py' y 'db_manager.py' existen y no tienen errores.")

def clear_fields(campos):
    """Limpia los valores de las variables de control de los campos."""
    for var in campos.values():
        if isinstance(var, tk.StringVar) or isinstance(var, tk.DoubleVar) or isinstance(var, tk.IntVar):
            var.set('')
        elif isinstance(var, ttk.Combobox):
            var.set('')

class ManagerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Manager Z - Hugo Hernandez")
        self.iconbitmap("logo.ico")
        self.geometry("1200x850")
        
        setup_db()

        style = ttk.Style()
        style.theme_use('darkly')
        
        container = tk.Frame(self)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (PantallaPrincipal, PantallaAltas, PantallaBuscar, PantallaFichero, PantallaInforme):
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("PantallaPrincipal")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()

class PantallaPrincipal(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent, background='#F0F0F0') 
        self.controller = controller

        IMAGEN_NOMBRE = "logo.png"
        tk.Label(self, text="Manager Z", font=('Arial', 32, 'bold'), background='#F0F0F0').pack(pady=40)

       
        self.logo_img = None
        imagen_path = IMAGEN_NOMBRE

        if not os.path.exists(imagen_path):
            base, _ = os.path.splitext(imagen_path)
            png_path = base + '.png'
            if os.path.exists(png_path):
                imagen_path = png_path

        if os.path.exists(imagen_path):
            try:
                try:
                    from PIL import Image, ImageTk
                except Exception:
                    Image = None

                if Image:
                    img = Image.open(imagen_path)
                    TARGET_WIDTH = 200
                    w, h = img.size
                    if w > TARGET_WIDTH:
                        new_h = int(h * (TARGET_WIDTH / w))
                        img = img.resize((TARGET_WIDTH, new_h), Image.LANCZOS)
                    self.logo_img = ImageTk.PhotoImage(img)
                else:
                  
                    self.logo_img = tk.PhotoImage(file=imagen_path)
                    try:
                        import math
                        TARGET_WIDTH = 200  
                        w = self.logo_img.width()
                        if w > TARGET_WIDTH:
                            
                            factor = max(1, math.ceil(w / TARGET_WIDTH))
                          
                            self.logo_img = self.logo_img.subsample(factor, factor)
                    except Exception:
                        
                        pass

                tk.Label(self, image=self.logo_img, background='#F0F0F0').pack(pady=30)
            except tk.TclError:
                
                tk.Label(self, text=f"[Imagen no compatible: {os.path.basename(imagen_path)}]", 
                         fg="#0000FF", font=('Arial', 12), background='#DDDDFF', relief='groove', width=30).pack(pady=30)
        else:
            tk.Label(self, text=f"[Imagen: {IMAGEN_NOMBRE}]", 
                     fg="#0000FF", font=('Arial', 12), background='#DDDDFF', relief='groove', width=30).pack(pady=30)
            
     
        

        button_frame = tk.Frame(self, background='#F0F0F0')
        button_frame.pack(pady=50)

        btn_altas = ttk.Button(button_frame, text="ALTAS", width=25,
                               command=lambda: controller.show_frame("PantallaAltas"))
        btn_altas.grid(row=0, column=0, padx=30, pady=20)

        btn_buscar = ttk.Button(button_frame, text="BUSCAR", width=25,
                                command=lambda: controller.show_frame("PantallaBuscar"))
        btn_buscar.grid(row=0, column=1, padx=30, pady=20)

        btn_fichero = ttk.Button(button_frame, text="FICHERO", width=25,
                                 command=lambda: controller.show_frame("PantallaFichero"))
        btn_fichero.grid(row=1, column=0, padx=30, pady=20)
        
        btn_informe = ttk.Button(button_frame, text="INFORME", width=25,
                                 command=lambda: controller.show_frame("PantallaInforme"))
        btn_informe.grid(row=1, column=1, padx=30, pady=20)

class PantallaAltas(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent, background='#F0F0F0')
        self.controller = controller
        
        self.campos = {
            'apellidos_nombre': tk.StringVar(), 'nif': tk.StringVar(), 'naf': tk.StringVar(), 
            'genero': tk.StringVar(), 'fecha_nacimiento': tk.StringVar(), 'fecha_inicio': tk.StringVar(), 
            'direccion': tk.StringVar(), 'telefono': tk.StringVar(), 'email': tk.StringVar(), 
            'departamento': tk.StringVar(), 'puesto': tk.StringVar(), 
            'salario_mensual': tk.DoubleVar(), 'numero_pagas': tk.IntVar(), 'ccc': tk.StringVar()
        }
        self.mensaje_val_var = tk.StringVar()
        
        tk.Label(self, text="ALTAS DE EMPLEADOS", font=('Arial', 24, 'bold'), background='#F0F0F0').pack(pady=20)
        
        form_frame = tk.Frame(self, background='#F0F0F0')
        form_frame.pack(pady=10, padx=50, anchor='center')
        
        labels = [
            ("APELLIDOS Y NOMBRE", 'apellidos_nombre'), ("NIF", 'nif'), ("NAF (SS)", 'naf'), 
            ("GÉNERO (H/M)", 'genero'), ("FECHA NACIMIENTO (DD/MM/AAAA)", 'fecha_nacimiento'), 
            ("FECHA INICIO (DD/MM/AAAA)", 'fecha_inicio'), ("DIRECCIÓN", 'direccion'), 
            ("TELÉFONO", 'telefono'), ("EMAIL", 'email'), ("DEPARTAMENTO", 'departamento'), 
            ("PUESTO", 'puesto'), ("SALARIO MENSUAL", 'salario_mensual'), 
            ("PAGAS EXTRA (Ej: 14)", 'numero_pagas'), ("CCC", 'ccc')
        ]
        
        for i, (label_text, var_name) in enumerate(labels):
            tk.Label(form_frame, text=label_text, background='#F0F0F0', font=('Arial', 10)).grid(row=i, column=0, padx=10, pady=5, sticky='w')
            
            if var_name == 'genero':
                ttk.Combobox(form_frame, textvariable=self.campos[var_name], values=['Hombre', 'Mujer', 'Otro'], state="readonly", width=30).grid(row=i, column=1, padx=10, pady=5)
            else:
                ttk.Entry(form_frame, textvariable=self.campos[var_name], width=35).grid(row=i, column=1, padx=10, pady=5)

        ttk.Button(self, text="INSERTAR", command=self.insertar_empleado, width=20).pack(pady=25)
        
        tk.Label(self, text="MENSAJES VALIDACIÓN", font=('Arial', 12, 'bold'), fg="red", background='#F0F0F0').pack()
        tk.Label(self, textvariable=self.mensaje_val_var, fg="red", background='#F0F0F0', wraplength=700).pack()
        
        ttk.Button(self, text="Volver al Principal", command=self.volver_principal).pack(pady=10)

    def volver_principal(self):
        self.mensaje_val_var.set("")
        clear_fields(self.campos)
        self.controller.show_frame("PantallaPrincipal")

    def validar_datos(self):
        """Realiza todas las validaciones necesarias antes de la inserción."""
        
        nif = self.campos['nif'].get()
        if not nif:
            return False, "NIF no puede estar vacío."
        valido, mensaje = validar_nif_nie(nif)
        if not valido:
            return False, f"NIF: {mensaje}"
            
        naf = self.campos['naf'].get()
        if not naf:
            return False, "NAF no puede estar vacío."
        valido, mensaje = validar_naf(naf)
        if not valido:
            return False, f"NAF: {mensaje}"

        ccc = self.campos['ccc'].get()
        if ccc:
            valido, iban, mensaje = validar_ccc(ccc)
            if not valido:
                return False, f"CCC: {mensaje}"
        
        if not self.campos['apellidos_nombre'].get() or not self.campos['fecha_inicio'].get() or not self.campos['salario_mensual'].get():
            return False, "Apellidos y Nombre, Fecha de Inicio y Salario Mensual son obligatorios."
            
        return True, ""

    def insertar_empleado(self):
        valido, mensaje_error = self.validar_datos()
        self.mensaje_val_var.set("")
        
        if not valido:
            self.mensaje_val_var.set(f"No se inserta el registro hasta no corregir las anomalías:\n{mensaje_error}")
            return
            
        try:
            datos_tupla = (
                self.campos['apellidos_nombre'].get(), self.campos['nif'].get(), self.campos['naf'].get(), 
                self.campos['genero'].get(), self.campos['fecha_nacimiento'].get(), self.campos['fecha_inicio'].get(), 
                self.campos['direccion'].get(), self.campos['telefono'].get(), self.campos['email'].get(), 
                self.campos['departamento'].get(), self.campos['puesto'].get(), 
                self.campos['salario_mensual'].get(), self.campos['numero_pagas'].get(), self.campos['ccc'].get()
            )
            
            exito, mensaje = insert_empleado(datos_tupla)
            
            if exito:
                self.mensaje_val_var.set(f"Éxito: {mensaje}")
                messagebox.showinfo("Inserción Exitosa", f"Empleado insertado con éxito.\n{mensaje}")
                clear_fields(self.campos)
            else:
                self.mensaje_val_var.set(f"Error en la inserción:\n{mensaje}")
                messagebox.showerror("Error de Inserción", f"Error en la base de datos: {mensaje}")

        except Exception as e:
            self.mensaje_val_var.set(f"Error interno: {e}")
            messagebox.showerror("Error Inesperado", f"Ocurrió un error inesperado: {e}")

class PantallaBuscar(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent, background='#F0F0F0')
        self.controller = controller

        tk.Label(self, text="BÚSQUEDA Y BAJA DE EMPLEADOS", font=('Arial', 24, 'bold'), background='#F0F0F0').pack(pady=20)
        
        self.codigo_empleado_var = tk.StringVar()
        self.fecha_baja_var = tk.StringVar()
        self.salario_anual_var = tk.StringVar()
        self.prorrata_pagas_var = tk.StringVar()
        self.mensaje_val_var = tk.StringVar()

        top_frame = tk.Frame(self, background='#F0F0F0')
        top_frame.pack(pady=10)
        
        tk.Label(top_frame, text="CÓDIGO EMPLEADO", background='#F0F0F0').grid(row=0, column=0, padx=10)
        ttk.Entry(top_frame, textvariable=self.codigo_empleado_var, width=15).grid(row=0, column=1, padx=10)
        
        tk.Label(top_frame, text="FECHA BAJA", background='#F0F0F0').grid(row=0, column=2, padx=10)
        ttk.Entry(top_frame, textvariable=self.fecha_baja_var, width=15).grid(row=0, column=3, padx=10)
        
        ttk.Button(top_frame, text="CARGA EMPLEADO", command=self.cargar_empleado).grid(row=1, column=0, columnspan=2, pady=20)
        ttk.Button(top_frame, text="INSERTAR FECHA BAJA", command=self.insertar_baja).grid(row=1, column=2, columnspan=2, pady=20)

        data_frame = tk.Frame(self, background='#F0F0F0')
        data_frame.pack(pady=10)

        self.datos_cargados = {
            'apellidos_nombre': tk.StringVar(), 'nif': tk.StringVar(), 'naf': tk.StringVar(), 
            'fecha_inicio': tk.StringVar(), 'salario_mensual': tk.DoubleVar(), 'numero_pagas': tk.IntVar()
        }
        
        data_labels = [
            ("APELLIDOS Y NOMBRE", 'apellidos_nombre'), ("NIF", 'nif'), ("NÚMERO DE AFILIACIÓN SS", 'naf'),
            ("FECHA INICIO", 'fecha_inicio'), ("SALARIO BRUTO MES", 'salario_mensual'), ("NÚMERO PAGAS", 'numero_pagas')
        ]
        
        for i, (text, var_name) in enumerate(data_labels):
            tk.Label(data_frame, text=text, background='#F0F0F0').grid(row=i, column=0, padx=5, pady=5, sticky='w')
            tk.Label(data_frame, textvariable=self.datos_cargados[var_name], relief="groove", width=30, bg="lightblue").grid(row=i, column=1, padx=5, pady=5, sticky='w')


        calc_frame = tk.Frame(self, background='#F0F0F0')
        calc_frame.pack(pady=20)

        tk.Label(calc_frame, text="SALARIO ANUAL", background='#F0F0F0').grid(row=0, column=0, padx=5, pady=5, sticky='w')
        tk.Label(calc_frame, textvariable=self.salario_anual_var, relief="groove", width=20, bg="#FFCC99").grid(row=0, column=1, padx=5, pady=5, sticky='w') # Fondo Naranja claro

        tk.Label(calc_frame, text="PRORRATA PAGAS", background='#F0F0F0').grid(row=1, column=0, padx=5, pady=5, sticky='w')
        tk.Label(calc_frame, textvariable=self.prorrata_pagas_var, relief="groove", width=20, bg="#FFCC99").grid(row=1, column=1, padx=5, pady=5, sticky='w') # Fondo Naranja claro

        tk.Label(self, textvariable=self.mensaje_val_var, fg="red", background='#F0F0F0', wraplength=700).pack(pady=10)
        
        ttk.Button(self, text="Volver al Principal", command=self.volver_principal).pack(pady=10)

    def volver_principal(self):
        self.mensaje_val_var.set("")
        self.codigo_empleado_var.set("")
        self.fecha_baja_var.set("")
        self.salario_anual_var.set("")
        self.prorrata_pagas_var.set("")
        for var in self.datos_cargados.values():
            var.set('')
        self.controller.show_frame("PantallaPrincipal")

    def cargar_empleado(self):
        self.mensaje_val_var.set("")
        codigo = self.codigo_empleado_var.get()
        if not codigo or not codigo.isdigit():
            self.mensaje_val_var.set("Introduce un Código de Empleado válido (solo números).")
            return
            
        empleado = get_empleado(int(codigo))
        
        if empleado:
            self.datos_cargados['apellidos_nombre'].set(empleado.get('apellidos_nombre', ''))
            self.datos_cargados['nif'].set(empleado.get('nif', ''))
            self.datos_cargados['naf'].set(empleado.get('naf', ''))
            self.datos_cargados['fecha_inicio'].set(empleado.get('fecha_inicio', ''))
            self.fecha_baja_var.set(empleado.get('fecha_baja', '')) # Mostrar fecha de baja actual
            
            salario = empleado.get('salario_mensual', 0.0)
            pagas = empleado.get('numero_pagas', 0)
            self.datos_cargados['salario_mensual'].set(salario)
            self.datos_cargados['numero_pagas'].set(pagas)

            salario_anual, prorrata = calcular_salarios(salario, pagas)
            if salario_anual is not None:
                self.salario_anual_var.set(f"{salario_anual:,.2f} €")
                self.prorrata_pagas_var.set(f"{prorrata:,.2f} €")
                self.mensaje_val_var.set(f"Empleado {codigo} cargado con éxito.")
            else:
                self.salario_anual_var.set("Error")
                self.prorrata_pagas_var.set("Error")
                self.mensaje_val_var.set("Error en el cálculo salarial.")
                
        else:
            self.mensaje_val_var.set(f"Código de Empleado {codigo} no encontrado.")

    def insertar_baja(self):
        self.mensaje_val_var.set("")
        codigo = self.codigo_empleado_var.get()
        fecha_baja = self.fecha_baja_var.get()
        
        if not codigo or not codigo.isdigit():
            self.mensaje_val_var.set("Introduce un Código de Empleado válido (solo números).")
            return
        
        if not fecha_baja or len(fecha_baja) != 10 or fecha_baja[2] != '/' or fecha_baja[5] != '/':
            self.mensaje_val_var.set("Formato de fecha de baja incorrecto. Usa DD/MM/AAAA.")
            return

        exito, mensaje = update_baja(int(codigo), fecha_baja)
        
        if exito:
            self.mensaje_val_var.set(f"Éxito: {mensaje}")
            messagebox.showinfo("Baja Registrada", mensaje)
            self.cargar_empleado() # Recargar para confirmar la visualización
        else:
            self.mensaje_val_var.set(f"Error al registrar baja: {mensaje}")
            messagebox.showerror("Error de Baja", mensaje)
class PantallaFichero(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent, background='#F0F0F0')
        self.controller = controller
        
        tk.Label(self, text="GENERACIÓN DE FICHERO DE EMPLEADOS", font=('Arial', 24, 'bold'), background='#F0F0F0').pack(pady=20)
        
        ttk.Button(self, text="GENERAR FICHERO", command=self.generar_fichero).pack(pady=20)
        
        self.text_area = tk.Text(self, wrap="word", width=80, height=25)
        self.text_area.pack(pady=10)
        
        ttk.Button(self, text="Volver al Principal", command=lambda: controller.show_frame("PantallaPrincipal")).pack(pady=10)

    def generar_fichero(self):
        empleados_activos = get_all_empleados()
        
        self.text_area.delete('1.0', tk.END)
        self.text_area.insert(tk.END, "--- FICHERO DE EMPLEADOS EN ALTA ---\n\n")
        
        if not empleados_activos:
            self.text_area.insert(tk.END, "No hay empleados activos en la base de datos.")
            return

        for emp in empleados_activos:
            salario_anual, prorrata = calcular_salarios(emp.get('salario_mensual', 0.0), emp.get('numero_pagas', 0))
            
            output = f"CÓDIGO: {emp['codigo_empleado']}\n"
            output += f"APELLIDOS Y NOMBRE: {emp['apellidos_nombre']}\n"
            output += f"NIF: {emp['nif']}\n"
            output += f"NAF: {emp['naf']}\n"
            output += f"F. ALTA: {emp['fecha_inicio']}\n"
            output += f"F. BAJA: {emp['fecha_baja'] or 'EN ALTA'}\n"
            output += f"CCC: {emp['ccc']}\n"
            output += "\nCONCEPTOS SALARIALES:\n"
            output += f"  SALARIO MENSUAL: {emp['salario_mensual']:,.2f} €\n"
            output += f"  NÚMERO PAGAS: {emp['numero_pagas']}\n"
            output += f"  SALARIO ANUAL: {salario_anual:,.2f} €\n"
            output += f"  PRORRATA DE PAGAS: {prorrata:,.2f} €\n"
            output += "-" * 50 + "\n\n"
            
            self.text_area.insert(tk.END, output)

class PantallaInforme(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent, background='#F0F0F0')
        self.controller = controller
        
        tk.Label(self, text="INFORME Y ESTADÍSTICAS DE EMPLEADOS", font=('Arial', 24, 'bold'), background='#F0F0F0').pack(pady=20)
        
        ttk.Button(self, text="CALCULAR ESTADÍSTICAS", command=self.mostrar_informe).pack(pady=20)
        
        self.vars = {
            'total_empleados': tk.StringVar(), 'media_edad_total': tk.StringVar(), 'retribucion_media_total': tk.StringVar(),
            'total_mujeres': tk.StringVar(), 'pct_mujeres': tk.StringVar(), 'media_edad_mujeres': tk.StringVar(), 'retribucion_media_mujeres': tk.StringVar(),
            'total_hombres': tk.StringVar(), 'pct_hombres': tk.StringVar(), 'media_edad_hombres': tk.StringVar(), 'retribucion_media_hombres': tk.StringVar()
        }
        
        report_frame = tk.Frame(self, background='#F0F0F0')
        report_frame.pack(pady=20)
        
        headers = ["", "EMPLEADOS", "MEDIA EDADES", "RETRIBUCIÓN MEDIA"]
        for col, header in enumerate(headers):
            tk.Label(report_frame, text=header, font=('Arial', 10, 'bold'), background='#F0F0F0').grid(row=0, column=col, padx=10, pady=5)

        self.create_report_row(report_frame, 1, "TOTAL", 'total_empleados', 'media_edad_total', 'retribucion_media_total')
        
        self.create_report_row(report_frame, 2, "% MUJERES", 'pct_mujeres', None, None) 
        self.create_report_row(report_frame, 3, "TOTAL MUJERES", 'total_mujeres', 'media_edad_mujeres', 'retribucion_media_mujeres', gender_row=True) 

        self.create_report_row(report_frame, 4, "% HOMBRES", 'pct_hombres', None, None) 
        self.create_report_row(report_frame, 5, "TOTAL HOMBRES", 'total_hombres', 'media_edad_hombres', 'retribucion_media_hombres', gender_row=True)


        ttk.Button(self, text="Volver al Principal", command=lambda: controller.show_frame("PantallaPrincipal")).pack(pady=10)

    def create_report_row(self, parent_frame, row_num, label_text, var1_key, var2_key, var3_key, gender_row=False):
        """Crea una fila en la cuadrícula del informe."""
        
        if not label_text.startswith('%'):
            tk.Label(parent_frame, text=label_text, font=('Arial', 10, 'bold') if not gender_row else ('Arial', 10), background='#F0F0F0').grid(row=row_num, column=0, padx=10, pady=5, sticky='w')

        var1 = self.vars[var1_key]
        bg_color = "#FFFFFF" 
        if label_text.startswith('%'):
             tk.Label(parent_frame, text=label_text, font=('Arial', 10), background='#F0F0F0').grid(row=row_num, column=0, padx=10, pady=5, sticky='w')
        
        tk.Label(parent_frame, textvariable=var1, relief="groove", width=15, bg=bg_color).grid(row=row_num, column=1, padx=10, pady=5)

        if var2_key and var3_key:
            var2 = self.vars[var2_key]
            var3 = self.vars[var3_key]
            
            if gender_row:
                tk.Label(parent_frame, text="Mujeres" if "MUJERES" in label_text else "Hombres", background='#F0F0F0').grid(row=row_num, column=2, padx=10, pady=5)
                tk.Label(parent_frame, text="Mujeres" if "MUJERES" in label_text else "Hombres", background='#F0F0F0').grid(row=row_num, column=3, padx=10, pady=5)
                
            tk.Label(parent_frame, textvariable=var2, relief="groove", width=15, bg=bg_color).grid(row=row_num, column=2, padx=10, pady=5)
            tk.Label(parent_frame, textvariable=var3, relief="groove", width=15, bg=bg_color).grid(row=row_num, column=3, padx=10, pady=5)


    def mostrar_informe(self):
        stats = get_estadisticas()
        
        self.vars['total_empleados'].set(str(stats['total_empleados']))
        self.vars['media_edad_total'].set(f"{stats['media_edad_total']:.2f}")
        self.vars['retribucion_media_total'].set(f"{stats['retribucion_media_total']:,.2f} €")
        
        self.vars['total_mujeres'].set(str(stats['total_mujeres']))
        self.vars['pct_mujeres'].set(f"{stats['pct_mujeres']:.2f} %")
        self.vars['media_edad_mujeres'].set(f"{stats['media_edad_mujeres']:.2f}")
        self.vars['retribucion_media_mujeres'].set(f"{stats['retribucion_media_mujeres']:,.2f} €")
        
        self.vars['total_hombres'].set(str(stats['total_hombres']))
        self.vars['pct_hombres'].set(f"{stats['pct_hombres']:.2f} %")
        self.vars['media_edad_hombres'].set(f"{stats['media_edad_hombres']:.2f}")
        self.vars['retribucion_media_hombres'].set(f"{stats['retribucion_media_hombres']:,.2f} €")
        
        if stats['total_empleados'] > 0:
            messagebox.showinfo("Informe Generado", "Estadísticas calculadas con éxito.")
        else:
            messagebox.showinfo("Informe Generado", "No hay empleados activos para generar estadísticas.")

if __name__ == "__main__":
    app = ManagerApp()
    app.mainloop()